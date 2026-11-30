"""Carga un archivo GTFS estático y construye un grafo de estaciones y rutas.

El procesamiento usa únicamente bibliotecas estándar de Python. Para reducir
el consumo de memoria, stop_times.txt se procesa mediante SQLite temporal.
"""
from __future__ import annotations

import csv
import io
import sqlite3
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path


def _member_name(zf: zipfile.ZipFile, filename: str) -> str:
    for name in zf.namelist():
        if name.lower().endswith("/" + filename.lower()) or name.lower() == filename.lower():
            return name
    raise FileNotFoundError(f"El archivo GTFS no contiene {filename}.")


def _rows(zf: zipfile.ZipFile, filename: str):
    member = _member_name(zf, filename)
    with zf.open(member) as raw:
        wrapper = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        yield from csv.DictReader(wrapper)


def _seconds(value: str) -> int | None:
    if not value:
        return None
    try:
        hours, minutes, seconds = (int(part) for part in value.split(":"))
        return hours * 3600 + minutes * 60 + seconds
    except (ValueError, TypeError):
        return None


def load_gtfs(path: str | Path) -> dict:
    """Lee stops, routes, trips y stop_times del ZIP estático GTFS."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo GTFS: {path}")

    with zipfile.ZipFile(path) as zf:
        raw_stops = {}
        for row in _rows(zf, "stops.txt"):
            raw_stops[row["stop_id"]] = row

        stop_to_station = {}
        station_names = {}
        station_coordinates = defaultdict(list)
        for stop_id, row in raw_stops.items():
            parent = row.get("parent_station") or stop_id
            if parent not in raw_stops:
                parent = stop_id
            stop_to_station[stop_id] = parent
            parent_row = raw_stops.get(parent, row)
            station_names[parent] = parent_row.get("stop_name") or row.get("stop_name") or parent
            lat = parent_row.get("stop_lat") or row.get("stop_lat")
            lon = parent_row.get("stop_lon") or row.get("stop_lon")
            try:
                if lat and lon:
                    station_coordinates[parent].append((float(lat), float(lon)))
            except ValueError:
                pass

        route_names = {}
        for row in _rows(zf, "routes.txt"):
            route_id = row["route_id"]
            short = row.get("route_short_name", "").strip()
            long_name = row.get("route_long_name", "").strip()
            route_names[route_id] = " - ".join(part for part in (short, long_name) if part) or route_id

        connections = {}
        station_routes = defaultdict(set)
        with tempfile.TemporaryDirectory(prefix="gtfs_rutas_") as temp_dir:
            db_path = Path(temp_dir) / "gtfs.sqlite"
            conn = sqlite3.connect(db_path)
            try:
                conn.execute("CREATE TABLE trips (trip_id TEXT PRIMARY KEY, route_id TEXT NOT NULL)")
                conn.executemany(
                    "INSERT OR REPLACE INTO trips VALUES (?, ?)",
                    ((row["trip_id"], row["route_id"]) for row in _rows(zf, "trips.txt")),
                )
                conn.execute("CREATE TABLE stop_times (trip_id TEXT, stop_sequence INTEGER, stop_id TEXT, arrival_time TEXT, departure_time TEXT)")
                batch = []
                for row in _rows(zf, "stop_times.txt"):
                    try:
                        sequence = int(row["stop_sequence"])
                    except (ValueError, KeyError):
                        continue
                    batch.append((row["trip_id"], sequence, row["stop_id"], row.get("arrival_time", ""), row.get("departure_time", "")))
                    if len(batch) >= 50000:
                        conn.executemany("INSERT INTO stop_times VALUES (?, ?, ?, ?, ?)", batch)
                        batch.clear()
                if batch:
                    conn.executemany("INSERT INTO stop_times VALUES (?, ?, ?, ?, ?)", batch)
                conn.execute("CREATE INDEX idx_stop_times_trip_seq ON stop_times(trip_id, stop_sequence)")
                conn.commit()

                query = """
                    SELECT s.trip_id, t.route_id, s.stop_id, s.arrival_time, s.departure_time
                    FROM stop_times s JOIN trips t ON t.trip_id = s.trip_id
                    ORDER BY s.trip_id, s.stop_sequence
                """
                cursor = conn.execute(query)
                last_trip = None
                last_stop = None
                for trip_id, route_id, stop_id, arrival, departure in cursor:
                    station_id = stop_to_station.get(stop_id, stop_id)
                    current_arrival = _seconds(arrival)
                    if current_arrival is None:
                        current_arrival = _seconds(departure)
                    current_departure = _seconds(departure)
                    if current_departure is None:
                        current_departure = _seconds(arrival)
                    if last_trip == trip_id and last_stop is not None and current_arrival is not None:
                        previous_station, previous_departure = last_stop
                        if previous_station != station_id and previous_departure is not None:
                            duration = current_arrival - previous_departure
                            if duration > 0:
                                key = (previous_station, station_id, route_id)
                                if key not in connections or duration < connections[key]:
                                    connections[key] = duration
                                station_routes[previous_station].add(route_id)
                                station_routes[station_id].add(route_id)
                    last_trip = trip_id
                    last_stop = (station_id, current_departure)
            finally:
                conn.close()

        stations = []
        for station_id, name in station_names.items():
            coords = station_coordinates.get(station_id, [])
            station = {"id": station_id, "name": name, "transfer": len(station_routes[station_id]) > 1}
            if coords:
                station["lat"] = sum(item[0] for item in coords) / len(coords)
                station["lon"] = sum(item[1] for item in coords) / len(coords)
            stations.append(station)

        edges = [
            {
                "from": source,
                "to": target,
                "route_id": route_id,
                "route_name": route_names.get(route_id, route_id),
                "seconds": int(duration),
            }
            for (source, target, route_id), duration in connections.items()
        ]

    return {
        "metadata": {
            "name": f"Red derivada del GTFS: {path.name}",
            "source": "Archivo GTFS estático suministrado por el usuario.",
            "warning": "Prototipo: agrega tiempos mínimos observados por tramo. No consulta cierres, frecuencia, hora de salida ni GTFS Realtime.",
        },
        "closed_stations": [],
        "stations": stations,
        "connections": edges,
    }
