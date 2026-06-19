from collections import defaultdict, deque
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INF = 10**9

NODE_LABELS = {
    0: "Супер-джерело",
    1: "Термінал 1",
    2: "Термінал 2",
    3: "Склад 1",
    4: "Склад 2",
    5: "Склад 3",
    6: "Склад 4",
    **{i: f"Магазин {i - 6}" for i in range(7, 21)},
    21: "Супер-стік",
}


def build_capacity_matrix() -> list[list[int]]:
    """Побудова матриці пропускних здатностей для мережі з 22 вузлами."""
    n = 22
    capacity = [[0] * n for _ in range(n)]

    capacity[0][1] = INF
    capacity[0][2] = INF

    capacity[1][3] = 25
    capacity[1][4] = 20
    capacity[1][5] = 15
    capacity[2][4] = 10
    capacity[2][5] = 15
    capacity[2][6] = 30

    capacity[3][7] = 15
    capacity[3][8] = 10
    capacity[3][9] = 20
    capacity[4][10] = 15
    capacity[4][11] = 10
    capacity[4][12] = 25
    capacity[5][13] = 20
    capacity[5][14] = 15
    capacity[5][15] = 10
    capacity[6][16] = 20
    capacity[6][17] = 10
    capacity[6][18] = 15
    capacity[6][19] = 5
    capacity[6][20] = 10

    for shop in range(7, 21):
        capacity[shop][21] = INF

    return capacity


def bfs(
    capacity: list[list[int]],
    flow: list[list[int]],
    source: int,
    sink: int,
    parent: list[int],
) -> bool:
    """Пошук збільшуючого шляху за допомогою BFS."""
    visited = [False] * len(capacity)
    queue = deque([source])
    visited[source] = True

    while queue:
        node = queue.popleft()
        for neighbor in range(len(capacity)):
            residual = capacity[node][neighbor] - flow[node][neighbor]
            if not visited[neighbor] and residual > 0:
                visited[neighbor] = True
                parent[neighbor] = node
                if neighbor == sink:
                    return True
                queue.append(neighbor)
    return False


def edmonds_karp(
    capacity: list[list[int]], source: int, sink: int
) -> tuple[int, list[list[int]], list[dict], dict[tuple[int, int], int]]:
    """
    Алгоритм Едмондса-Карпа.

    Повертає максимальний потік, матрицю потоків, журнал кроків
    і розподіл потоку між парами термінал-магазин.
    """
    n = len(capacity)
    flow = [[0] * n for _ in range(n)]
    parent = [-1] * n
    max_flow = 0
    steps: list[dict] = []
    terminal_shop: dict[tuple[int, int], int] = defaultdict(int)

    while bfs(capacity, flow, source, sink, parent):
        path_flow = INF
        node = sink
        while node != source:
            prev = parent[node]
            path_flow = min(path_flow, capacity[prev][node] - flow[prev][node])
            node = prev

        path: list[int] = []
        node = sink
        while node != source:
            path.append(node)
            node = parent[node]
        path.append(source)
        path.reverse()

        terminal = path[1]
        shop = path[-2]
        terminal_shop[(terminal, shop)] += path_flow

        node = sink
        while node != source:
            prev = parent[node]
            flow[prev][node] += path_flow
            flow[node][prev] -= path_flow
            node = prev

        max_flow += path_flow
        steps.append(
            {
                "step": len(steps) + 1,
                "path": path,
                "path_flow": path_flow,
                "total_flow": max_flow,
            }
        )

    return max_flow, flow, steps, terminal_shop


def print_results(
    max_flow: int,
    steps: list[dict],
    flows: dict[tuple[int, int], int],
    flow_matrix: list[list[int]],
    capacity: list[list[int]],
) -> None:
    print("=" * 60)
    print("АЛГОРИТМ ЕДМОНДСА-КАРПА — ПОКРОКОВИЙ РОЗРАХУНОК")
    print("=" * 60)

    for step in steps:
        path_labels = " -> ".join(NODE_LABELS[node] for node in step["path"])
        print(f"\nКрок {step['step']}:")
        print(f"  Збільшуючий шлях: {path_labels}")
        print(f"  Вузьке місце шляху: {step['path_flow']} одиниць")
        print(f"  Накопичений потік: {step['total_flow']} одиниць")

    print("\n" + "=" * 60)
    print(f"МАКСИМАЛЬНИЙ ПОТІК: {max_flow} одиниць")
    print("=" * 60)

    print("\nТаблиця потоків між терміналами та магазинами:")
    print(f"{'Термінал':<12}{'Магазин':<14}{'Фактичний Потік (одиниць)'}")
    print("-" * 46)

    total_t1 = 0
    total_t2 = 0
    for terminal in (1, 2):
        for shop in range(7, 21):
            value = flows.get((terminal, shop), 0)
            if value > 0:
                print(
                    f"Термінал {terminal:<5}"
                    f"Магазин {shop - 6:<7}"
                    f"{value}"
                )
            if terminal == 1:
                total_t1 += value
            else:
                total_t2 += value

    print("-" * 46)
    print(f"Загальний потік з Терміналу 1: {total_t1}")
    print(f"Загальний потік з Терміналу 2: {total_t2}")

    print("\nПотік через ключові ребра:")
    key_edges = [
        (1, 3), (1, 4), (1, 5),
        (2, 4), (2, 5), (2, 6),
        (3, 7), (3, 8), (3, 9),
        (4, 10), (4, 11), (4, 12),
        (5, 13), (5, 14), (5, 15),
        (6, 16), (6, 17), (6, 18), (6, 19), (6, 20),
    ]
    for u, v in key_edges:
        if flow_matrix[u][v] > 0:
            print(
                f"  {NODE_LABELS[u]} -> {NODE_LABELS[v]}: "
                f"{flow_matrix[u][v]} / {capacity[u][v]}"
            )


if __name__ == "__main__":
    capacity = build_capacity_matrix()
    source = 0
    sink = 21

    max_flow, flow_matrix, steps, flows = edmonds_karp(capacity, source, sink)
    print_results(max_flow, steps, flows, flow_matrix, capacity)
