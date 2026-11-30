"""Base de conocimiento y reglas lógicas del planificador de rutas."""
from __future__ import annotations

import json
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class RuleViolation(Exception):
    """Excepción generada cuando una solicitud incumple una regla lógica."""


def normalize_text(value: str) -> str:
    """Normaliza texto para comparar nombres sin distinguir tildes o mayúsculas."""
    value = unicodedata.normalize("NFD", value.strip().casefold())
    return "".join(ch for ch in value if unicodedata.category(ch) != "Mn")


@dataclass(frozen=True)
class Edge:
    target: str
    route_id: str
    route_name: str
    seconds: int


class KnowledgeBase:
    """Representa estaciones, conexiones, cierres y reglas del sistema."""

    def __init__(self, data: dict[str, Any]):
        self.metadata = data.get("metadata", {})
        self.stations: dict[str, dict[str, Any]] = {
            item["id"]: item for item in data.get("stations", [])
        }
        self.closed_stations = set(data.get("closed_stations", []))
        self.graph: dict[str, list[Edge]] = defaultdict(list)
        self.station_routes: dict[str, set[str]] = defaultdict(set)

        for item in data.get("connections", []):
            source, target = item["from"], item["to"]
            if source not in self.stations or target not in self.stations:
                raise ValueError(f"Conexión con estación desconocida: {source} -> {target}")
            seconds = int(item["seconds"])
            if seconds <= 0:
                raise ValueError("La duración de cada conexión debe ser mayor que cero.")
            route_id = str(item["route_id"])
            edge = Edge(target, route_id, str(item.get("route_name", route_id)), seconds)
            self.graph[source].append(edge)
            self.station_routes[source].add(route_id)
            self.station_routes[target].add(route_id)

        # Regla derivada: una estación asociada a más de una ruta es un punto de intercambio.
        for station_id, station in self.stations.items():
            station["transfer"] = bool(station.get("transfer", False) or len(self.station_routes[station_id]) > 1)

    @classmethod
    def from_json(cls, path: str | Path) -> "KnowledgeBase":
        with open(path, "r", encoding="utf-8") as file:
            return cls(json.load(file))

    def resolve_station(self, text: str) -> str:
        """Resuelve el identificador o nombre exacto de una estación."""
        query = normalize_text(text)
        id_matches = [station_id for station_id in self.stations if normalize_text(station_id) == query]
        if len(id_matches) == 1:
            return id_matches[0]

        exact = [
            station_id for station_id, station in self.stations.items()
            if normalize_text(station.get("name", station_id)) == query
        ]
        if len(exact) == 1:
            return exact[0]
        if len(exact) > 1:
            choices = ", ".join(self.stations[item]["name"] for item in exact)
            raise RuleViolation(f"El nombre es ambiguo. Especifica una estación: {choices}")

        suggestions = [
            station.get("name", station_id)
            for station_id, station in self.stations.items()
            if query and query in normalize_text(station.get("name", station_id))
        ]
        if suggestions:
            raise RuleViolation("No se encontró coincidencia exacta. Posibles nombres: " + ", ".join(suggestions[:8]))
        raise RuleViolation(f"La estación '{text}' no está registrada en la base de conocimiento.")

    def validate_request(self, origin: str, destination: str) -> None:
        """Reglas R1 y R2: estaciones existentes y habilitadas."""
        if origin not in self.stations or destination not in self.stations:
            raise RuleViolation("El origen y el destino deben existir en la base de conocimiento.")
        if origin in self.closed_stations:
            raise RuleViolation(f"La estación de origen '{self.stations[origin]['name']}' está cerrada.")
        if destination in self.closed_stations:
            raise RuleViolation(f"La estación de destino '{self.stations[destination]['name']}' está cerrada.")

    def edge_is_allowed(self, current: str, edge: Edge, current_route: str | None) -> bool:
        """Reglas R3 y R4: conexión registrada y transbordo en estación habilitada."""
        if current in self.closed_stations or edge.target in self.closed_stations:
            return False
        if edge.target not in self.stations:
            return False
        if current_route is not None and edge.route_id != current_route:
            # Para cambiar de ruta, la estación actual debe permitir transbordo.
            if not self.stations[current].get("transfer", False):
                return False
        return True

    def station_name(self, station_id: str) -> str:
        return self.stations[station_id].get("name", station_id)
