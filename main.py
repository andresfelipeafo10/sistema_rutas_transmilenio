"""Punto de entrada del sistema inteligente de rutas."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from sistema_rutas.a_star import find_best_route
from sistema_rutas.gtfs_loader import load_gtfs
from sistema_rutas.knowledge_base import KnowledgeBase, RuleViolation


def format_time(seconds: int) -> str:
    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes} min {remaining_seconds} s" if remaining_seconds else f"{minutes} min"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Planificador académico de rutas con base de conocimiento y algoritmo A*."
    )
    parser.add_argument("--origin", help="Nombre o identificador de la estación de origen.")
    parser.add_argument("--destination", help="Nombre o identificador de la estación de destino.")
    parser.add_argument("--gtfs", help="Ruta a un archivo ZIP GTFS estático. Si se omite, usa la red demostrativa.")
    parser.add_argument("--transfer-penalty", type=int, default=300,
                        help="Penalización por transbordo en segundos (predeterminado: 300).")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.gtfs:
            print(f"Cargando datos GTFS desde: {args.gtfs}")
            data = load_gtfs(args.gtfs)
            print("Fuente:", data["metadata"].get("name", "GTFS"))
        else:
            data_path = ROOT / "data" / "demo_network.json"
            data = json.loads(data_path.read_text(encoding="utf-8"))
            print("Modo demostración: las conexiones y tiempos son ilustrativos, no oficiales.")

        kb = KnowledgeBase(data)
        origin_text = args.origin or input("Estación de origen: ").strip()
        destination_text = args.destination or input("Estación de destino: ").strip()
        origin = kb.resolve_station(origin_text)
        destination = kb.resolve_station(destination_text)

        result = find_best_route(kb, origin, destination, args.transfer_penalty)
        print("\n--- RESULTADO DEL SISTEMA INTELIGENTE ---")
        print("Origen:", kb.station_name(origin))
        print("Destino:", kb.station_name(destination))

        if result is None:
            print("No se encontró una ruta válida con las reglas actuales.")
            return 2

        if not result.segments:
            print("El origen y el destino son la misma estación. No se requiere desplazamiento.")
        else:
            print("\nRecorrido:")
            for index, station_id in enumerate(result.stations, start=1):
                print(f"  {index}. {kb.station_name(station_id)}")
            print("\nServicios utilizados:")
            previous_route = None
            for segment in result.segments:
                if segment.route_id != previous_route:
                    print(f"  - {segment.route_name}")
                    previous_route = segment.route_id
            print("\nDetalle por tramo:")
            for start, end, edge in zip(result.stations, result.stations[1:], result.segments):
                print(f"  {kb.station_name(start)} -> {kb.station_name(end)} | {edge.route_name} | {format_time(edge.seconds)}")

        print("\nTiempo estimado en recorrido:", format_time(result.ride_seconds))
        print("Número de transbordos:", result.transfer_count)
        print("Penalización total por transbordos:", format_time(result.transfer_penalty_seconds))
        print("Costo total estimado:", format_time(result.total_seconds))
        print("Estados explorados por A*:", result.expanded_states)
        if data["metadata"].get("warning"):
            print("\nAdvertencia:", data["metadata"]["warning"])
        return 0

    except (OSError, ValueError, RuleViolation, json.JSONDecodeError) as error:
        print("Error:", error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
