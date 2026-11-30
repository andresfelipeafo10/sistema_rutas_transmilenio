"""Búsqueda A* para minimizar tiempo estimado más penalización de transbordos."""
from __future__ import annotations

import heapq
import itertools
import math
from dataclasses import dataclass

from .knowledge_base import KnowledgeBase, Edge, RuleViolation

# Cota deliberadamente alta para que la distancia recta produzca una estimación
# conservadora del tiempo restante. No representa la velocidad de los buses.
HEURISTIC_SPEED_M_S = 300.0
EARTH_RADIUS_M = 6_371_000.0


@dataclass
class RouteResult:
    stations: list[str]
    segments: list[Edge]
    ride_seconds: int
    transfer_count: int
    transfer_penalty_seconds: int
    total_seconds: int
    expanded_states: int


def haversine_m(a: dict, b: dict) -> float | None:
    """Distancia geográfica en metros, si ambas estaciones tienen coordenadas."""
    keys = (a.get("lat"), a.get("lon"), b.get("lat"), b.get("lon"))
    if any(value is None for value in keys):
        return None
    lat1, lon1, lat2, lon2 = map(math.radians, keys)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def heuristic_seconds(kb: KnowledgeBase, station_id: str, destination: str) -> float:
    """Heurística A*: distancia recta / velocidad límite conservadora; si no hay coords, 0."""
    distance = haversine_m(kb.stations[station_id], kb.stations[destination])
    if distance is None:
        return 0.0
    return distance / HEURISTIC_SPEED_M_S


def find_best_route(
    kb: KnowledgeBase,
    origin: str,
    destination: str,
    transfer_penalty_seconds: int = 300,
) -> RouteResult | None:
    """Devuelve la ruta óptima en el grafo según tiempo de viaje + transbordos."""
    kb.validate_request(origin, destination)
    if transfer_penalty_seconds < 0:
        raise ValueError("La penalización de transbordo no puede ser negativa.")
    if origin == destination:
        return RouteResult([origin], [], 0, 0, 0, 0, 0)

    # El estado incluye la última ruta usada para detectar cambios de servicio.
    start_state = (origin, None)
    counter = itertools.count()
    frontier = [(heuristic_seconds(kb, origin, destination), 0, next(counter), start_state)]
    best_cost = {start_state: 0.0}
    came_from: dict[tuple[str, str | None], tuple[tuple[str, str | None], Edge, int]] = {}
    expanded = 0
    final_state = None

    while frontier:
        _, cost_so_far, _, state = heapq.heappop(frontier)
        if cost_so_far > best_cost.get(state, float("inf")):
            continue

        current, current_route = state
        if current == destination:
            final_state = state
            break
        expanded += 1

        for edge in kb.graph.get(current, []):
            if not kb.edge_is_allowed(current, edge, current_route):
                continue
            changed_route = current_route is not None and edge.route_id != current_route
            penalty = transfer_penalty_seconds if changed_route else 0
            next_state = (edge.target, edge.route_id)
            new_cost = cost_so_far + edge.seconds + penalty
            if new_cost < best_cost.get(next_state, float("inf")):
                best_cost[next_state] = new_cost
                came_from[next_state] = (state, edge, penalty)
                priority = new_cost + heuristic_seconds(kb, edge.target, destination)
                heapq.heappush(frontier, (priority, new_cost, next(counter), next_state))

    if final_state is None:
        return None

    states = [final_state]
    segments_reversed: list[Edge] = []
    current_state = final_state
    while current_state != start_state:
        previous_state, edge, penalty = came_from[current_state]
        segments_reversed.append(edge)
        states.append(previous_state)
        current_state = previous_state

    segments = list(reversed(segments_reversed))
    stations = [state[0] for state in reversed(states)]
    transfer_count = sum(1 for left, right in zip(segments, segments[1:])
                         if left.route_id != right.route_id)
    ride_seconds = sum(edge.seconds for edge in segments)
    penalty_total = transfer_count * transfer_penalty_seconds
    total_seconds = ride_seconds + penalty_total

    return RouteResult(
        stations=stations,
        segments=segments,
        ride_seconds=ride_seconds,
        transfer_count=transfer_count,
        transfer_penalty_seconds=penalty_total,
        total_seconds=total_seconds,
        expanded_states=expanded,
    )
