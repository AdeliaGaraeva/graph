import os
import sys
from collections import deque


def read_graph(filename, separator):
    graph = {}
    with open(filename, encoding="utf-8-sig") as file:
        for line in file:
            if not line.strip():
                continue
            vertex, *neighbors = map(int, line.strip().split(separator))
            graph.setdefault(vertex, [])
            for neighbor in neighbors:
                graph.setdefault(neighbor, [])
                if neighbor not in graph[vertex]:
                    graph[vertex].append(neighbor)
    return graph


def reverse_graph(graph):
    reverse = {vertex: [] for vertex in graph}
    for vertex in graph:
        for neighbor in graph[vertex]:
            reverse[neighbor].append(vertex)
    return reverse


def add_start_and_end(graph):
    incoming = reverse_graph(graph)
    result = {vertex: graph[vertex][:] for vertex in graph}
    result["Start"] = []
    result["End"] = []

    for vertex in graph:
        if not incoming[vertex]:
            result["Start"].append(vertex)
        if not graph[vertex]:
            result[vertex].append("End")

    if not graph:
        result["Start"].append("End")
    return result


def topological_sort(graph, incoming):
    degree = {vertex: len(incoming[vertex]) for vertex in graph}
    queue = deque(vertex for vertex in graph if degree[vertex] == 0)
    order = []

    while queue:
        vertex = queue.popleft()
        order.append(vertex)
        for neighbor in graph[vertex]:
            degree[neighbor] -= 1
            if degree[neighbor] == 0:
                queue.append(neighbor)

    if len(order) != len(graph):
        raise ValueError("Граф содержит цикл")
    return order


def dominator_tree(order, incoming):
    root = order[0]
    dominators = {root: {root}}
    tree = {vertex: [] for vertex in order}

    for vertex in order[1:]:
        parents = incoming[vertex]
        common = dominators[parents[0]].copy()
        for parent in parents[1:]:
            common &= dominators[parent]

        parent = max(common, key=lambda node: len(dominators[node]))
        tree[parent].append(vertex)
        dominators[vertex] = common | {vertex}

    return tree


def save_dot(filename, graph):
    with open(filename, "w", encoding="utf-8") as file:
        file.write("digraph {\n")
        for vertex in graph:
            file.write(f'    "{vertex}";\n')
        for vertex in graph:
            for neighbor in graph[vertex]:
                file.write(f'    "{vertex}" -> "{neighbor}";\n')
        file.write("}\n")


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("Запуск: python3 solve.py файл [разделитель]")

    separator = sys.argv[2] if len(sys.argv) == 3 else None
    try:
        graph = read_graph(sys.argv[1], separator)
        extended = add_start_and_end(graph)
        incoming = reverse_graph(extended)
        order = topological_sort(extended, incoming)
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")

    dominators = dominator_tree(order, incoming)
    postdominators = dominator_tree(order[::-1], extended)

    os.makedirs("results", exist_ok=True)
    save_dot("results/graph.dot", graph)
    save_dot("results/extended_graph.dot", extended)
    save_dot("results/dominator_tree.dot", dominators)
    save_dot("results/postdominator_tree.dot", postdominators)
    print("Топологический порядок:", " → ".join(map(str, order)))


if __name__ == "__main__":
    main()
