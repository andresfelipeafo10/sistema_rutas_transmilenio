"""Pruebas unitarias del prototipo. Ejecutar con: python -m unittest discover -s tests -v"""
import json
from pathlib import Path
import sys
import unittest
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sistema_rutas.a_star import find_best_route
from sistema_rutas.gtfs_loader import load_gtfs
from sistema_rutas.knowledge_base import KnowledgeBase, RuleViolation


class RoutePlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads((ROOT / "data" / "demo_network.json").read_text(encoding="utf-8"))
        cls.kb = KnowledgeBase(data)

    def test_route_with_one_transfer(self):
        origin = self.kb.resolve_station("Portal Norte")
        destination = self.kb.resolve_station("CAD")
        result = find_best_route(self.kb, origin, destination, 300)
        self.assertIsNotNone(result)
        self.assertEqual(result.transfer_count, 1)
        self.assertEqual(self.kb.station_name(result.stations[0]), "Portal Norte")
        self.assertEqual(self.kb.station_name(result.stations[-1]), "CAD")
        self.assertEqual(result.total_seconds, result.ride_seconds + 300)

    def test_station_identifier_is_case_insensitive(self):
        self.assertEqual(self.kb.resolve_station("portal_norte"), "PORTAL_NORTE")

    def test_same_origin_and_destination(self):
        station = self.kb.resolve_station("Calle 26")
        result = find_best_route(self.kb, station, station)
        self.assertEqual(result.total_seconds, 0)
        self.assertEqual(len(result.segments), 0)

    def test_unknown_station_rejected(self):
        with self.assertRaises(RuleViolation):
            self.kb.resolve_station("Estación Inventada")

    def test_closed_origin_rejected(self):
        data = json.loads((ROOT / "data" / "demo_network.json").read_text(encoding="utf-8"))
        data["closed_stations"] = ["PORTAL_NORTE"]
        kb = KnowledgeBase(data)
        with self.assertRaises(RuleViolation):
            find_best_route(kb, "PORTAL_NORTE", "CAD")

    def test_no_route_if_target_unreachable(self):
        data = json.loads((ROOT / "data" / "demo_network.json").read_text(encoding="utf-8"))
        data["connections"] = [edge for edge in data["connections"] if edge["from"] != "CALLE_26"]
        kb = KnowledgeBase(data)
        result = find_best_route(kb, "PORTAL_NORTE", "CAD")
        self.assertIsNone(result)

    def test_gtfs_loader_builds_a_route(self):
        tables = {
            "stops.txt": "stop_id,stop_name,stop_lat,stop_lon,parent_station\ns1,Estacion Alpha,4.7000,-74.0000,\ns2,Estacion Beta,4.7100,-74.0100,\ns3,Estacion Gamma,4.7200,-74.0200,\n",
            "routes.txt": "route_id,route_short_name,route_long_name\nr1,10,Servicio de prueba\n",
            "trips.txt": "route_id,service_id,trip_id\nr1,weekday,t1\n",
            "stop_times.txt": "trip_id,arrival_time,departure_time,stop_id,stop_sequence\nt1,08:00:00,08:00:00,s1,1\nt1,08:05:00,08:05:00,s2,2\nt1,08:10:00,08:10:00,s3,3\n",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            zip_path = Path(temp_dir) / "feed.zip"
            with zipfile.ZipFile(zip_path, "w") as archive:
                for name, content in tables.items():
                    archive.writestr(name, content)
            knowledge_data = load_gtfs(zip_path)

        kb = KnowledgeBase(knowledge_data)
        result = find_best_route(kb, kb.resolve_station("Estacion Alpha"), kb.resolve_station("Estacion Gamma"))
        self.assertIsNotNone(result)
        self.assertEqual(result.ride_seconds, 600)
        self.assertEqual(len(result.segments), 2)

    def test_selects_the_route_with_the_lowest_total_cost(self):
        # Red pequeña creada para comprobar que se comparan dos caminos posibles.
        data = {
            "stations": [
                {"id": "A", "name": "Origen"},
                {"id": "B", "name": "Camino lento"},
                {"id": "C", "name": "Camino rápido"},
                {"id": "D", "name": "Destino"},
            ],
            "connections": [
                {"from": "A", "to": "B", "route_id": "R1", "seconds": 120},
                {"from": "B", "to": "D", "route_id": "R1", "seconds": 120},
                {"from": "A", "to": "C", "route_id": "R2", "seconds": 40},
                {"from": "C", "to": "D", "route_id": "R2", "seconds": 40},
            ],
            "closed_stations": [],
        }
        kb = KnowledgeBase(data)
        result = find_best_route(kb, "A", "D", 300)
        self.assertEqual(result.stations, ["A", "C", "D"])
        self.assertEqual(result.ride_seconds, 80)
        self.assertEqual(result.total_seconds, 80)


if __name__ == "__main__":
    unittest.main()
