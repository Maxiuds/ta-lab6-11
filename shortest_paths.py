"""Найкоротші шляхи за алгоритмами Дейкстри та Флойда."""

import argparse
import heapq
import json
from math import inf
from pathlib import Path


def load_graph(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    vertices = data["vertices"]
    graph = {v: {} for v in vertices}
    if not vertices or len(graph) != len(vertices):
        raise ValueError("Потрібен непорожній список різних вершин")
    for u, v, w in data["edges"]:
        if u not in graph or v not in graph or u == v or v in graph[u]:
            raise ValueError(f"Некоректне або повторне ребро {u}–{v}")
        if type(w) is not int or w < 0:
            raise ValueError("Дейкстра потребує невід’ємних цілих ваг")
        graph[u][v] = graph[v][u] = w
    return graph


def dijkstra(graph, start):
    distances = dict.fromkeys(graph, inf)
    previous = dict.fromkeys(graph)
    distances[start] = 0
    queue = [(0, start)]
    while queue:
        distance, u = heapq.heappop(queue)
        if distance != distances[u]:
            continue
        for v, weight in graph[u].items():
            candidate = distance + weight
            if candidate < distances[v]:
                distances[v] = candidate
                previous[v] = u
                heapq.heappush(queue, (candidate, v))
    return distances, previous


def floyd(graph):
    distance = {
        u: {v: 0 if u == v else graph[u].get(v, inf) for v in graph}
        for u in graph
    }
    for k in graph:
        for u in graph:
            for v in graph:
                candidate = distance[u][k] + distance[k][v]
                if candidate < distance[u][v]:
                    distance[u][v] = candidate
    return distance


def path_to(previous, start, target):
    path = [target]
    while path[-1] != start:
        parent = previous[path[-1]]
        if parent is None:
            return []
        path.append(parent)
    return path[::-1]


def fmt(distance):
    return "∞" if distance == inf else str(distance)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("graph", type=Path)
    cli.add_argument("--start", default="1")
    args = cli.parse_args()
    try:
        graph = load_graph(args.graph)
        if args.start not in graph:
            raise ValueError(f"Невідома вершина {args.start}")
    except (OSError, ValueError, KeyError, TypeError) as error:
        cli.error(str(error))

    distances, previous = dijkstra(graph, args.start)
    print(f"Дейкстра, старт {args.start}")
    for v in graph:
        route = " → ".join(path_to(previous, args.start, v)) or "—"
        print(f"{v}: {fmt(distances[v])} | {route}")

    print("Флойд")
    print("  " + " ".join(graph))
    for u, row in floyd(graph).items():
        print(u, *(fmt(row[v]) for v in graph))


if __name__ == "__main__":
    main()
