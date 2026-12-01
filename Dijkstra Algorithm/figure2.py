import heapq

vertices = list("ABCDEFGHIJ")

# Edges: (starting vertex, ending vertex, weight)
edges = [
    ("A", "B", 2),
    ("A", "D", 15),
    ("A", "I", 9),
    ("B", "C", 3),
    ("B", "D", 5),
    ("B", "E", 17),
    ("C", "E", 12),
    ("C", "F", 18),
    ("D", "E", 4),
    ("D", "G", 6),
    ("E", "F", 13),
    ("E", "G", 11),
    ("E", "H", 7),
    ("F", "H", 14),
    ("G", "H", 19),
    ("G", "I", 8),
    ("G", "J", 1),
    ("H", "J", 16),
    ("I", "J", 1)
]

# Create adjacency list
graph = {v: [] for v in vertices}

for u, v, weight in edges:
    graph[u].append((v, weight))
    graph[v].append((u, weight))


# Create adjacency matrix
INF = float("inf")

matrix = [
    [0 if i == j else INF for j in range(10)]
    for i in range(10)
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


# Appendix D: Dijkstra's Shortest Path Algorithm
# The programs implement Dijkstra's algorithm separately for Figure 1 and Figure 2 to determine the shortest distances from starting vertex A to all other vertices. The graphs are represented using adjacency lists and adjacency matrices, with dictionaries storing the shortest distances and previous vertices. A priority queue implemented with heapq selects vertices with the smallest tentative distances, while the algorithm updates distances whenever a shorter route is discovered. The show_path() function reconstructs the shortest routes using the recorded previous vertices. Finally, the programs display the shortest distances, corresponding paths and adjacency matrices for both graphs.