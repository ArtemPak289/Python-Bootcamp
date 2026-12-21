"""Graph algorithms library (s21_graph_algorithms).

Interacts with ``Graph`` strictly through its public methods and properties,
without relying on any internal graph representation.
"""

from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
import random
from typing import Optional

from s21_graph import Graph
from s21_queue import Queue
from s21_stack import Stack


@dataclass
class TsmResult:
    """Result of solving the Traveling Salesman Problem.

    Attributes:
        vertices: Ordered list of 1-based vertices forming the closed tour
            (starting and ending at the same vertex).
        distance: Total length of the route as a float.
    """

    vertices: list[int]
    distance: float


class GraphAlgorithms:
    """Collection of classical graph traversal, shortest path, MST, and TSP
    algorithms operating on ``Graph`` instances via their public interface.
    """

    @staticmethod
    def _validate_graph_and_vertex(graph: Graph, vertex: int) -> None:
        if graph.is_empty:
            raise ValueError("Graph is empty")
        if (
            isinstance(vertex, bool)
            or not isinstance(vertex, int)
            or vertex < 1
            or vertex > graph.size
        ):
            raise ValueError(
                f"Vertex {vertex} is out of range [1, {graph.size}]"
            )

    @staticmethod
    def depth_first_search(graph: Graph, start_vertex: int) -> list[int]:
        """Perform non-recursive depth-first search from ``start_vertex``.

        Uses the self-written ``Stack`` data structure from ``s21_stack``.
        Returns the list of visited 1-based vertices in traversal order.
        """
        GraphAlgorithms._validate_graph_and_vertex(graph, start_vertex)

        visited: set[int] = set()
        result: list[int] = []
        stack: Stack[int] = Stack.stack()
        stack.push(start_vertex)

        while not stack.is_empty():
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            result.append(current)

            neighbors = graph.get_neighbors(current)
            for neighbor in reversed(neighbors):
                if neighbor not in visited:
                    stack.push(neighbor)

        return result

    @staticmethod
    def breadth_first_search(graph: Graph, start_vertex: int) -> list[int]:
        """Perform breadth-first search from ``start_vertex``.

        Uses the self-written ``Queue`` data structure from ``s21_queue``.
        Returns the list of visited 1-based vertices in traversal order.
        """
        GraphAlgorithms._validate_graph_and_vertex(graph, start_vertex)

        visited: set[int] = {start_vertex}
        result: list[int] = []
        queue: Queue[int] = Queue.queue()
        queue.push(start_vertex)

        while not queue.is_empty():
            current = queue.pop()
            result.append(current)

            for neighbor in graph.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.push(neighbor)

        return result

    @staticmethod
    def get_shortest_path_between_vertices(
        graph: Graph,
        vertex1: int,
        vertex2: int,
    ) -> int | float:
        """Find the shortest path distance between two vertices via Dijkstra.

        Returns an integer distance if reachable, or ``math.inf`` if no path
        exists from ``vertex1`` to ``vertex2``.
        """
        GraphAlgorithms._validate_graph_and_vertex(graph, vertex1)
        GraphAlgorithms._validate_graph_and_vertex(graph, vertex2)

        if vertex1 == vertex2:
            return 0

        n = graph.size
        distances: list[int | float] = [math.inf] * (n + 1)
        distances[vertex1] = 0
        heap: list[tuple[int | float, int]] = [(0, vertex1)]

        while heap:
            current_dist, current = heapq.heappop(heap)
            if current_dist > distances[current]:
                continue
            if current == vertex2:
                return current_dist

            for neighbor, weight in graph.get_weighted_neighbors(current):
                if neighbor == current:
                    continue
                new_dist = current_dist + weight
                if new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    heapq.heappush(heap, (new_dist, neighbor))

        return math.inf

    @staticmethod
    def get_shortest_paths_between_all_vertices(
        graph: Graph,
    ) -> list[list[int | float]]:
        """Find shortest paths between all vertex pairs via Floyd-Warshall.

        Returns an N x N matrix where element ``[i][j]`` is the shortest
        distance from vertex ``i + 1`` to vertex ``j + 1`` (or ``math.inf``
        if unreachable).
        """
        if graph.is_empty:
            raise ValueError("Graph is empty")

        n = graph.size
        dist: list[list[int | float]] = [
            [0 if i == j else math.inf for j in range(n)] for i in range(n)
        ]

        for u in range(1, n + 1):
            for v, weight in graph.get_weighted_neighbors(u):
                if u != v and weight < dist[u - 1][v - 1]:
                    dist[u - 1][v - 1] = weight

        for k in range(n):
            row_k = dist[k]
            for i in range(n):
                dist_ik = dist[i][k]
                if dist_ik == math.inf:
                    continue
                row_i = dist[i]
                for j in range(n):
                    via_k = dist_ik + row_k[j]
                    if via_k < row_i[j]:
                        row_i[j] = via_k

        return dist

    @staticmethod
    def get_least_spanning_tree(graph: Graph) -> list[list[int]]:
        """Find the minimum spanning tree of an undirected graph via Prim.

        Returns the N x N symmetric adjacency matrix of the resulting MST.
        Raises ``ValueError`` if the graph is empty, directed, or disconnected.
        """
        if graph.is_empty:
            raise ValueError("Graph is empty")
        if graph.is_directed:
            raise ValueError(
                "Minimum spanning tree via Prim's algorithm requires "
                "an undirected graph"
            )

        n = graph.size
        mst: list[list[int]] = [[0] * n for _ in range(n)]
        if n == 1:
            return mst

        in_mst: set[int] = {1}
        heap: list[tuple[int, int, int]] = []
        for neighbor, weight in graph.get_weighted_neighbors(1):
            if neighbor != 1:
                heapq.heappush(heap, (weight, 1, neighbor))

        while heap and len(in_mst) < n:
            weight, u, v = heapq.heappop(heap)
            if v in in_mst:
                continue
            in_mst.add(v)
            mst[u - 1][v - 1] = weight
            mst[v - 1][u - 1] = weight

            for neighbor, edge_weight in graph.get_weighted_neighbors(v):
                if neighbor not in in_mst:
                    heapq.heappush(heap, (edge_weight, v, neighbor))

        if len(in_mst) < n:
            raise ValueError(
                "Graph is disconnected; minimum spanning tree does not exist"
            )

        return mst

    @staticmethod
    def _extract_tsp_data(
        graph: Graph,
    ) -> tuple[int, list[list[int]], list[list[tuple[int, int]]]]:
        """Extract 0-based edge lookup and neighbor lists using public API."""
        if graph.is_empty:
            raise ValueError("Graph is empty")
        n = graph.size
        weights: list[list[int]] = [[0] * n for _ in range(n)]
        adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
        for u in range(1, n + 1):
            u_idx = u - 1
            for v, weight in graph.get_weighted_neighbors(u):
                v_idx = v - 1
                weights[u_idx][v_idx] = weight
                if u_idx != v_idx:
                    adj[u_idx].append((v_idx, weight))
        return n, weights, adj

    @staticmethod
    def _check_tsp_feasibility(
        n: int,
        weights: list[list[int]],
        adj: list[list[tuple[int, int]]],
    ) -> Optional[TsmResult]:
        """Handle trivial N=1 case and reject obviously non-Hamiltonian graphs.

        Returns a ``TsmResult`` for solvable ``n == 1``, or ``None`` if normal
        solving should continue. Raises ``ValueError`` if provably unsolvable.
        """
        if n == 1:
            if weights[0][0] > 0:
                return TsmResult(
                    vertices=[1, 1],
                    distance=float(weights[0][0]),
                )
            raise ValueError(
                "Cannot solve TSP for a single vertex without a self-loop"
            )

        in_degree = [0] * n
        for u in range(n):
            if not adj[u]:
                raise ValueError(
                    "Cannot solve TSP: vertex has no outgoing edges"
                )
            for v, _ in adj[u]:
                in_degree[v] += 1

        for deg in in_degree:
            if deg == 0:
                raise ValueError(
                    "Cannot solve TSP: vertex has no incoming edges"
                )
        return None

    @staticmethod
    def _canonicalize_tour(tour_zero_based: list[int]) -> list[int]:
        """Rotate a closed 0-based cycle so it starts and ends at vertex 1."""
        cycle = tour_zero_based[:-1]
        start_pos = cycle.index(0)
        rotated = cycle[start_pos:] + cycle[:start_pos]
        return [v + 1 for v in rotated] + [1]

    @staticmethod
    def solve_traveling_salesman_problem(
        graph: Graph,
        ant_count: Optional[int] = None,
        iterations: Optional[int] = None,
        alpha: float = 1.0,
        beta: float = 2.0,
        evaporation: float = 0.3,
        q: float = 100.0,
        seed: Optional[int] = None,
    ) -> TsmResult:
        """Solve the Traveling Salesman Problem using Ant Colony Optimization.

        Finds a shortest closed route visiting every vertex and returning to
        the starting vertex. Raises ``ValueError`` if no valid tour exists.
        """
        n, weights, adj = GraphAlgorithms._extract_tsp_data(graph)
        trivial = GraphAlgorithms._check_tsp_feasibility(n, weights, adj)
        if trivial is not None:
            return trivial

        rng = random.Random(seed)
        undirected = not graph.is_directed
        num_ants = ant_count if ant_count is not None else max(n, 15)
        num_iters = iterations if iterations is not None else max(100, n * 6)

        if isinstance(num_ants, bool) or not isinstance(num_ants, int) or num_ants <= 0:
            raise ValueError("ant_count must be a positive integer.")
        if isinstance(num_iters, bool) or not isinstance(num_iters, int) or num_iters <= 0:
            raise ValueError("iterations must be a positive integer.")
        if not (0.0 < evaporation < 1.0):
            raise ValueError("evaporation must be strictly between 0 and 1.")

        pheromones: list[list[float]] = [[1.0] * n for _ in range(n)]
        eta_beta: list[list[float]] = [[0.0] * n for _ in range(n)]
        for u in range(n):
            for v, w in adj[u]:
                eta_beta[u][v] = (1.0 / w) ** beta

        best_tour: Optional[list[int]] = None
        best_distance: float = math.inf
        retention = 1.0 - evaporation

        for _ in range(num_iters):
            iter_tours: list[tuple[list[int], int]] = []

            for ant_idx in range(num_ants):
                start = ant_idx % n
                visited = [False] * n
                visited[start] = True
                tour = [start]
                current = start
                total_cost = 0
                stuck = False

                for _step in range(n - 1):
                    candidates: list[int] = []
                    cand_weights: list[float] = []
                    total_desirability = 0.0

                    tau_row = pheromones[current]
                    eta_row = eta_beta[current]
                    for nxt, _w in adj[current]:
                        if not visited[nxt]:
                            tau_val = (
                                tau_row[nxt]
                                if alpha == 1.0
                                else tau_row[nxt] ** alpha
                            )
                            desirability = tau_val * eta_row[nxt]
                            candidates.append(nxt)
                            cand_weights.append(desirability)
                            total_desirability += desirability

                    if not candidates:
                        stuck = True
                        break

                    if total_desirability <= 0.0:
                        chosen = rng.choice(candidates)
                    else:
                        threshold = rng.random() * total_desirability
                        cumulative = 0.0
                        chosen = candidates[-1]
                        for cand, d_val in zip(candidates, cand_weights):
                            cumulative += d_val
                            if cumulative >= threshold:
                                chosen = cand
                                break

                    visited[chosen] = True
                    tour.append(chosen)
                    total_cost += weights[current][chosen]
                    current = chosen

                if stuck or weights[current][start] == 0:
                    continue

                total_cost += weights[current][start]
                tour.append(start)
                iter_tours.append((tour, total_cost))

                if total_cost < best_distance:
                    best_distance = float(total_cost)
                    best_tour = tour

            for u in range(n):
                row = pheromones[u]
                for v, _w in adj[u]:
                    row[v] = max(row[v] * retention, 1e-6)

            for tour, cost in iter_tours:
                deposit = q / cost
                for idx in range(n):
                    u_node = tour[idx]
                    v_node = tour[idx + 1]
                    pheromones[u_node][v_node] += deposit
                    if undirected:
                        pheromones[v_node][u_node] += deposit

            if best_tour is not None:
                elite_deposit = (2.0 * q) / best_distance
                for idx in range(n):
                    u_node = best_tour[idx]
                    v_node = best_tour[idx + 1]
                    pheromones[u_node][v_node] += elite_deposit
                    if undirected:
                        pheromones[v_node][u_node] += elite_deposit

        if best_tour is None:
            raise ValueError(
                "It is impossible to solve the traveling salesman problem "
                "for the given graph"
            )

        return TsmResult(
            vertices=GraphAlgorithms._canonicalize_tour(best_tour),
            distance=best_distance,
        )

    @staticmethod
    def _find_greedy_tour(
        n: int,
        weights: list[list[int]],
        sorted_adj: list[list[tuple[int, int]]],
    ) -> tuple[Optional[list[int]], float]:
        """Try multi-start nearest-neighbor heuristic to find a valid tour."""
        best_tour: Optional[list[int]] = None
        best_cost = math.inf

        for start in range(n):
            visited = [False] * n
            visited[start] = True
            tour = [start]
            current = start
            cost = 0
            valid = True

            for _ in range(n - 1):
                chosen = -1
                chosen_w = 0
                for nxt, w in sorted_adj[current]:
                    if not visited[nxt]:
                        chosen = nxt
                        chosen_w = w
                        break
                if chosen == -1:
                    valid = False
                    break
                visited[chosen] = True
                tour.append(chosen)
                cost += chosen_w
                current = chosen

            if valid and weights[current][start] > 0:
                cost += weights[current][start]
                if cost < best_cost:
                    best_cost = float(cost)
                    tour.append(start)
                    best_tour = tour

        return best_tour, best_cost

    @staticmethod
    def _find_any_hamiltonian_cycle(
        n: int,
        weights: list[list[int]],
        sorted_adj: list[list[tuple[int, int]]],
        max_steps: int = 100_000,
    ) -> tuple[Optional[list[int]], float]:
        """Iterative backtracking search for an initial Hamiltonian cycle."""
        visited = [False] * n
        visited[0] = True
        path = [0]
        # Stack entries hold (current_node, next_neighbor_index, cumulative_cost)
        stack: list[tuple[int, int, int]] = [(0, 0, 0)]
        steps = 0

        while stack:
            current, next_idx, cost = stack[-1]
            if len(path) == n:
                back_w = weights[current][0]
                if back_w > 0:
                    return path + [0], float(cost + back_w)
                stack.pop()
                visited[path.pop()] = False
                continue

            neighbors = sorted_adj[current]
            if next_idx >= len(neighbors):
                stack.pop()
                if len(path) > 1:
                    visited[path.pop()] = False
                continue

            stack[-1] = (current, next_idx + 1, cost)
            nxt, w = neighbors[next_idx]
            if visited[nxt]:
                continue

            steps += 1
            if steps > max_steps:
                return None, math.inf

            visited[nxt] = True
            path.append(nxt)
            stack.append((nxt, 0, cost + w))

        return None, math.inf

    @staticmethod
    def solve_traveling_salesman_problem_dynamic_programming(
        graph: Graph,
    ) -> TsmResult:
        """Solve the Traveling Salesman Problem exactly via Held-Karp DP.

        Uses bitmask dynamic programming in O(n^2 * 2^n) time to find the
        guaranteed globally optimal Hamiltonian cycle (supports up to 20
        vertices). Raises ``ValueError`` if no valid tour exists.
        """
        n, weights, adj = GraphAlgorithms._extract_tsp_data(graph)
        trivial = GraphAlgorithms._check_tsp_feasibility(n, weights, adj)
        if trivial is not None:
            return trivial

        if n > 20:
            raise ValueError(
                "Held-Karp dynamic programming supports graphs with at most "
                "20 vertices"
            )

        inf = math.inf
        num_masks = 1 << (n - 1)
        dp: list[list[float]] = [[inf] * n for _ in range(num_masks)]
        parent: list[list[int]] = [[-1] * n for _ in range(num_masks)]

        for v in range(1, n):
            if weights[0][v] > 0:
                bit = 1 << (v - 1)
                dp[bit][v] = float(weights[0][v])
                parent[bit][v] = 0

        full_mask = num_masks - 1
        for mask in range(1, num_masks):
            row = dp[mask]
            for u in range(1, n):
                cur_cost = row[u]
                if cur_cost == inf:
                    continue
                w_u = weights[u]
                remaining = (~mask) & full_mask
                while remaining:
                    lsb = remaining & -remaining
                    v = lsb.bit_length()
                    w = w_u[v]
                    if w > 0:
                        new_cost = cur_cost + w
                        next_mask = mask | lsb
                        if new_cost < dp[next_mask][v]:
                            dp[next_mask][v] = new_cost
                            parent[next_mask][v] = u
                    remaining ^= lsb

        best_cost = inf
        last_vertex = -1
        for u in range(1, n):
            if dp[full_mask][u] < inf and weights[u][0] > 0:
                total = dp[full_mask][u] + weights[u][0]
                if total < best_cost:
                    best_cost = total
                    last_vertex = u

        if last_vertex == -1:
            raise ValueError(
                "It is impossible to solve the traveling salesman problem "
                "for the given graph"
            )

        rev_path: list[int] = [0]
        mask = full_mask
        curr = last_vertex
        while curr != 0:
            rev_path.append(curr)
            prev = parent[mask][curr]
            mask ^= 1 << (curr - 1)
            curr = prev
        rev_path.append(0)
        tour = list(reversed(rev_path))

        return TsmResult(
            vertices=[v + 1 for v in tour],
            distance=best_cost,
        )

    @staticmethod
    def solve_traveling_salesman_problem_simulated_annealing(
        graph: Graph,
        cooling_rate: float = 0.99,
        min_temperature: float = 1e-3,
        seed: Optional[int] = None,
    ) -> TsmResult:
        """Solve the Traveling Salesman Problem using Simulated Annealing.

        Starts from a valid Hamiltonian cycle and improves it using 2-opt
        segment reversals (for undirected graphs) or edge-valid swaps
        (for directed graphs) guided by the Metropolis acceptance criterion.
        """
        if not (0.0 < cooling_rate < 1.0):
            raise ValueError("cooling_rate must be strictly between 0 and 1.")
        if min_temperature <= 0.0:
            raise ValueError("min_temperature must be positive.")

        n, weights, adj = GraphAlgorithms._extract_tsp_data(graph)
        trivial = GraphAlgorithms._check_tsp_feasibility(n, weights, adj)
        if trivial is not None:
            return trivial

        sorted_adj = [sorted(edges, key=lambda item: item[1]) for edges in adj]
        init_tour, init_cost = GraphAlgorithms._find_greedy_tour(
            n, weights, sorted_adj
        )
        if init_tour is None:
            init_tour, init_cost = GraphAlgorithms._find_any_hamiltonian_cycle(
                n, weights, sorted_adj
            )
        if init_tour is None:
            raise ValueError(
                "It is impossible to solve the traveling salesman problem "
                "for the given graph"
            )

        undirected = not graph.is_directed
        if n <= 2 or (undirected and n == 3):
            return TsmResult(
                vertices=GraphAlgorithms._canonicalize_tour(init_tour),
                distance=init_cost,
            )

        rng = random.Random(seed)
        current_cycle = init_tour[:-1]
        current_cost = int(init_cost)
        best_cycle = current_cycle[:]
        best_cost = current_cost

        temperature = max(float(current_cost) / n, 10.0)
        inner_steps = max(n, 8)

        while temperature > min_temperature:
            for _ in range(inner_steps):
                if undirected:
                    i = rng.randrange(n)
                    j = rng.randrange(n)
                    if i == j:
                        continue
                    if i > j:
                        i, j = j, i
                    if i == 0 and j == n - 1:
                        continue

                    prev_i = current_cycle[i - 1]
                    node_i = current_cycle[i]
                    node_j = current_cycle[j]
                    next_j = current_cycle[(j + 1) % n]

                    w_new_1 = weights[prev_i][node_j]
                    w_new_2 = weights[node_i][next_j]
                    if w_new_1 == 0 or w_new_2 == 0:
                        continue

                    old_edges = (
                        weights[prev_i][node_i] + weights[node_j][next_j]
                    )
                    delta = (w_new_1 + w_new_2) - old_edges

                    if delta <= 0 or rng.random() < math.exp(
                        -delta / temperature
                    ):
                        current_cycle[i : j + 1] = reversed(
                            current_cycle[i : j + 1]
                        )
                        current_cost += delta
                        if current_cost < best_cost:
                            best_cost = current_cost
                            best_cycle = current_cycle[:]
                else:
                    i = rng.randrange(n)
                    j = rng.randrange(n)
                    if i == j:
                        continue
                    if i > j:
                        i, j = j, i

                    candidate = current_cycle[:]
                    candidate[i], candidate[j] = candidate[j], candidate[i]

                    cand_cost = 0
                    valid = True
                    for idx in range(n):
                        w = weights[candidate[idx]][candidate[(idx + 1) % n]]
                        if w == 0:
                            valid = False
                            break
                        cand_cost += w

                    if not valid:
                        continue

                    delta = cand_cost - current_cost
                    if delta <= 0 or rng.random() < math.exp(
                        -delta / temperature
                    ):
                        current_cycle = candidate
                        current_cost = cand_cost
                        if current_cost < best_cost:
                            best_cost = current_cost
                            best_cycle = current_cycle[:]

            temperature *= cooling_rate

        best_tour = best_cycle + [best_cycle[0]]
        return TsmResult(
            vertices=GraphAlgorithms._canonicalize_tour(best_tour),
            distance=float(best_cost),
        )
