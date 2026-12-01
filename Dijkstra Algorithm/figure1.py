import heapq

vertices = list("ABCDEFGHIJKL")

# Edges: (starting vertex, ending vertex, weight)
edges = [
    ("A", "D", 4),
    ("D", "B", 8),
    ("D", "F", 6),
    ("D", "G", 3),
    ("D", "H", 9),
    ("D", "K", 6),
    ("G", "F", 1),
    ("G", "K", 4),
    ("F", "K", 7),
    ("K", "H", 6),
    ("B", "C", 2),
    ("H", "E", 4),
    ("H", "I", 3),
    ("C", "E", 5),
    ("C", "J", 10),
    ("I", "E", 9),
    ("I", "J", 7),
    ("E", "J", 2),
    ("J", "L", 1)
]

# Create adjacency list
graph = {v: [] for v in vertices}

for u, v, weight in edges:
    graph[u].append((v, weight))
    graph[v].append((u, weight))


# Create adjacency matrix
INF = float("inf")

matrix = [
    [0 if i == j else INF for j in range(12)]
    for i in range(12)
]

for u, v, weight in edges:
    i = vertices.index(u)
    j = vertices.index(v)

    matrix[i][j] = weight
    matrix[j][i] = weight


# Dijkstra's Algorithm
def dijkstra(start):
    distances = {v: INF for v in vertices}
    previous = {v: None for v in vertices}

    distances[start] = 0
    priority_queue = [(0, start)]

    while priority_queue:
        current_distance, current_vertex = heapq.heappop(priority_queue)

        if current_distance > distances[current_vertex]:
            continue

        for neighbour, weight in graph[current_vertex]:

            new_distance = current_distance + weight

            if new_distance < distances[neighbour]:
                distances[neighbour] = new_distance
                previous[neighbour] = current_vertex

                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbour)
                )

    return distances, previous


# Reconstruct shortest path
def show_path(previous, vertex):
    path = []

    while vertex is not None:
        path.append(vertex)
        vertex = previous[vertex]

    return " -> ".join(reversed(path))


# Run Dijkstra from A
distances, previous = dijkstra("A")


# Display shortest paths
print("SHORTEST PATHS FROM A")
print("---------------------")

for vertex in vertices:
    print(
        f"A to {vertex}: "
        f"Distance = {distances[vertex]}, "
        f"Path = {show_path(previous, vertex)}"
    )


# Display adjacency matrix
print("\nADJACENCY MATRIX")
print("----------------")

# Print column headings
print("     ", end="")

for vertex in vertices:
    print(f"{vertex:>5}", end="")

print()

# Print matrix rows
for i in range(len(vertices)):
    print(f"{vertices[i]:<5}", end="")

    for value in matrix[i]:
        if value == INF:
            print(f"{'-':>5}", end="")
        else:
            print(f"{value:>5}", end="")

    print()