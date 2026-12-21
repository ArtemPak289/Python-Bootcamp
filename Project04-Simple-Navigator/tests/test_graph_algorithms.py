"""Unit tests for the s21_graph_algorithms library."""

import math
from pathlib import Path
import sys
from typing import cast

import pytest

from s21_graph import Graph
from s21_graph_algorithms import GraphAlgorithms, TsmResult

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


def _assert_valid_tour(graph: Graph, result: TsmResult) -> None:
    """Verify that a TsmResult represents a valid Hamiltonian cycle."""
    assert isinstance(result, TsmResult)
    n = graph.size
    assert len(result.vertices) == n + 1
    assert result.vertices[0] == result.vertices[-1]
    assert set(result.vertices[:-1]) == set(range(1, n + 1))

    total = 0
    for idx in range(n):
        u = result.vertices[idx]
        v = result.vertices[idx + 1]
        weight = graph.get_edge_weight(u, v)
        assert weight > 0, f"Missing edge ({u}, {v}) in TSP route"
        total += weight
    assert math.isclose(result.distance, float(total))


class _AdjacencyListGraph:
    """Duck-typed graph backed by adjacency lists (no adjacency matrix).

    Verifies that GraphAlgorithms interacts solely with Graph's public API.
    """

    def __init__(self, adj: dict[int, list[tuple[int, int]]]) -> None:
        self._adj = adj

    @property
    def size(self) -> int:
        return len(self._adj)

    @property
    def is_empty(self) -> bool:
        return len(self._adj) == 0

    @property
    def is_directed(self) -> bool:
        for u, edges in self._adj.items():
            for v, w in edges:
                if (u, w) not in self._adj[v]:
                    return True
        return False

    def get_neighbors(self, vertex: int) -> list[int]:
        return sorted(v for v, _ in self._adj[vertex])

    def get_weighted_neighbors(self, vertex: int) -> list[tuple[int, int]]:
        return sorted(self._adj[vertex], key=lambda item: item[0])

    def get_edge_weight(self, vertex1: int, vertex2: int) -> int:
        for v, w in self._adj[vertex1]:
            if v == vertex2:
                return w
        return 0


class TestEncapsulation:
    """Ensure GraphAlgorithms never relies on Graph's internal storage."""

    def test_works_with_non_matrix_graph(self) -> None:
        mock = cast(
            Graph,
            _AdjacencyListGraph(
                {
                    1: [(2, 1), (3, 4)],
                    2: [(1, 1), (3, 2)],
                    3: [(1, 4), (2, 2)],
                }
            ),
        )
        assert GraphAlgorithms.depth_first_search(mock, 1) == [1, 2, 3]
        assert GraphAlgorithms.breadth_first_search(mock, 1) == [1, 2, 3]
        assert (
            GraphAlgorithms.get_shortest_path_between_vertices(mock, 1, 3) == 3
        )
        all_sp = GraphAlgorithms.get_shortest_paths_between_all_vertices(mock)
        assert all_sp == [[0, 1, 3], [1, 0, 2], [3, 2, 0]]
        mst = GraphAlgorithms.get_least_spanning_tree(mock)
        assert mst == [[0, 1, 0], [1, 0, 2], [0, 2, 0]]
        tsp = GraphAlgorithms.solve_traveling_salesman_problem(mock, seed=42)
        assert tsp.distance == 7.0


class TestTraversals:
    """Tests for non-recursive DFS and BFS."""

    def test_dfs_and_bfs_tree_order(self) -> None:
        # 1 -- 2 -- 4
        # |    `-- 5
        # `-- 3 -- 6
        g = Graph()
        g.load_from_matrix(
            [
                [0, 1, 1, 0, 0, 0],
                [1, 0, 0, 1, 1, 0],
                [1, 0, 0, 0, 0, 1],
                [0, 1, 0, 0, 0, 0],
                [0, 1, 0, 0, 0, 0],
                [0, 0, 1, 0, 0, 0],
            ]
        )
        algo = GraphAlgorithms()
        assert algo.depth_first_search(g, 1) == [1, 2, 4, 5, 3, 6]
        assert algo.breadth_first_search(g, 1) == [1, 2, 3, 4, 5, 6]
        assert GraphAlgorithms.depth_first_search(g, 4) == [4, 2, 1, 3, 6, 5]
        assert GraphAlgorithms.breadth_first_search(g, 4) == [4, 2, 1, 5, 3, 6]

    def test_dfs_and_bfs_directed_and_loops(self) -> None:
        g = Graph()
        g.load_from_matrix(
            [
                [5, 1, 0, 0],
                [0, 2, 1, 0],
                [0, 0, 0, 1],
                [0, 1, 0, 0],
            ]
        )
        assert GraphAlgorithms.depth_first_search(g, 1) == [1, 2, 3, 4]
        assert GraphAlgorithms.breadth_first_search(g, 1) == [1, 2, 3, 4]
        assert GraphAlgorithms.depth_first_search(g, 2) == [2, 3, 4]
        assert GraphAlgorithms.breadth_first_search(g, 2) == [2, 3, 4]

    def test_dfs_and_bfs_disconnected_and_single(self) -> None:
        g = Graph()
        g.load_from_matrix(
            [
                [0, 1, 0, 0],
                [1, 0, 0, 0],
                [0, 0, 0, 1],
                [0, 0, 1, 0],
            ]
        )
        assert GraphAlgorithms.depth_first_search(g, 1) == [1, 2]
        assert GraphAlgorithms.breadth_first_search(g, 3) == [3, 4]

        single = Graph()
        single.load_from_matrix([[0]])
        assert GraphAlgorithms.depth_first_search(single, 1) == [1]
        assert GraphAlgorithms.breadth_first_search(single, 1) == [1]

    def test_dfs_is_non_recursive_beyond_recursion_limit(self) -> None:
        chain_len = sys.getrecursionlimit() + 200
        adj: dict[int, list[tuple[int, int]]] = {
            i: ([(i + 1, 1)] if i < chain_len else [])
            for i in range(1, chain_len + 1)
        }
        mock = cast(Graph, _AdjacencyListGraph(adj))
        order = GraphAlgorithms.depth_first_search(mock, 1)
        assert order == list(range(1, chain_len + 1))

    def test_traversal_invalid_inputs(self) -> None:
        empty = Graph()
        with pytest.raises(ValueError):
            GraphAlgorithms.depth_first_search(empty, 1)
        with pytest.raises(ValueError):
            GraphAlgorithms.breadth_first_search(empty, 1)

        g = Graph()
        g.load_from_matrix([[0, 1], [1, 0]])
        for bad in (0, -1, 3, True):
            with pytest.raises(ValueError):
                GraphAlgorithms.depth_first_search(g, bad)
            with pytest.raises(ValueError):
                GraphAlgorithms.breadth_first_search(g, bad)


class TestShortestPaths:
    """Tests for Dijkstra and Floyd-Warshall algorithms."""

    def test_dijkstra_prefers_multi_hop_shorter_path(self) -> None:
        g = Graph()
        g.load_from_matrix(
            [
                [0, 2, 10, 0],
                [2, 0, 3, 8],
                [10, 3, 0, 1],
                [0, 8, 1, 0],
            ]
        )
        # 1 -> 2 (2) -> 3 (3) -> 4 (1) = 6
        assert GraphAlgorithms.get_shortest_path_between_vertices(g, 1, 4) == 6
        assert GraphAlgorithms.get_shortest_path_between_vertices(g, 1, 3) == 5
        assert GraphAlgorithms.get_shortest_path_between_vertices(g, 1, 1) == 0

    def test_dijkstra_with_loops_and_unreachable(self) -> None:
        g = Graph()
        g.load_from_matrix(
            [
                [7, 4, 0],
                [0, 3, 5],
                [0, 0, 2],
            ]
        )
        assert GraphAlgorithms.get_shortest_path_between_vertices(g, 1, 1) == 0
        assert GraphAlgorithms.get_shortest_path_between_vertices(g, 1, 3) == 9
        assert math.isinf(
            GraphAlgorithms.get_shortest_path_between_vertices(g, 3, 1)
        )

    def test_dijkstra_matches_floyd_warshall_on_all_examples(self) -> None:
        for name in (
            "graph_11.txt",
            "graph_undirected.txt",
            "graph_directed.txt",
            "graph_loops.txt",
        ):
            g = Graph()
            g.load_graph_from_file(EXAMPLES_DIR / name)
            fw = GraphAlgorithms.get_shortest_paths_between_all_vertices(g)
            assert len(fw) == g.size
            for i in range(1, g.size + 1):
                assert fw[i - 1][i - 1] == 0
                for j in range(1, g.size + 1):
                    dijk = GraphAlgorithms.get_shortest_path_between_vertices(
                        g, i, j
                    )
                    assert fw[i - 1][j - 1] == dijk

    def test_floyd_warshall_unreachable_and_single(self) -> None:
        g = Graph()
        g.load_from_matrix([[0, 3, 0], [0, 0, 4], [0, 0, 0]])
        fw = GraphAlgorithms.get_shortest_paths_between_all_vertices(g)
        assert fw[0] == [0, 3, 7]
        assert fw[1] == [math.inf, 0, 4]
        assert fw[2] == [math.inf, math.inf, 0]

        single = Graph()
        single.load_from_matrix([[9]])
        assert GraphAlgorithms.get_shortest_paths_between_all_vertices(
            single
        ) == [[0]]

    def test_shortest_path_invalid_inputs(self) -> None:
        empty = Graph()
        with pytest.raises(ValueError):
            GraphAlgorithms.get_shortest_path_between_vertices(empty, 1, 1)
        with pytest.raises(ValueError):
            GraphAlgorithms.get_shortest_paths_between_all_vertices(empty)

        g = Graph()
        g.load_from_matrix([[0, 1], [1, 0]])
        with pytest.raises(ValueError):
            GraphAlgorithms.get_shortest_path_between_vertices(g, 0, 2)
        with pytest.raises(ValueError):
            GraphAlgorithms.get_shortest_path_between_vertices(g, 1, 3)


class TestMinimumSpanningTree:
    """Tests for Prim's minimum spanning tree algorithm."""

    @staticmethod
    def _assert_valid_mst(
        graph: Graph,
        mst_matrix: list[list[int]],
        expected_weight: int,
    ) -> None:
        n = graph.size
        assert len(mst_matrix) == n
        edge_count = 0
        total_weight = 0
        for i in range(n):
            assert len(mst_matrix[i]) == n
            assert mst_matrix[i][i] == 0
            for j in range(i + 1, n):
                assert mst_matrix[i][j] == mst_matrix[j][i]
                w = mst_matrix[i][j]
                if w > 0:
                    assert graph.get_edge_weight(i + 1, j + 1) == w
                    edge_count += 1
                    total_weight += w
        assert edge_count == n - 1
        assert total_weight == expected_weight

        mst_graph = Graph()
        mst_graph.load_from_matrix(mst_matrix)
        assert len(GraphAlgorithms.breadth_first_search(mst_graph, 1)) == n

    def test_mst_undirected_example(self) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_undirected.txt")
        mst = GraphAlgorithms.get_least_spanning_tree(g)
        # Edges: (1,2)=2, (2,3)=3, (2,5)=5, (1,4)=6 => total 16
        self._assert_valid_mst(g, mst, expected_weight=16)

    def test_mst_loops_and_graph_11(self) -> None:
        g_loops = Graph()
        g_loops.load_graph_from_file(EXAMPLES_DIR / "graph_loops.txt")
        mst_loops = GraphAlgorithms.get_least_spanning_tree(g_loops)
        # Edges: (1,2)=2, (2,3)=4, (3,4)=6 => total 12
        self._assert_valid_mst(g_loops, mst_loops, expected_weight=12)

        g11 = Graph()
        g11.load_graph_from_file(EXAMPLES_DIR / "graph_11.txt")
        mst11 = GraphAlgorithms.get_least_spanning_tree(g11)
        # Verify MST weight for 11-vertex graph:
        # (6,10)=3, (1,9)=4, (4,5)=4, (3,8)=9, (5,8)=9, (1,8)=12,
        # (2,11)=12, (4,6)=12, (3,11)=13 (or (8,11)=13), (2,7)=72 => 150
        self._assert_valid_mst(g11, mst11, expected_weight=150)

    def test_mst_single_vertex(self) -> None:
        g = Graph()
        g.load_from_matrix([[5]])
        assert GraphAlgorithms.get_least_spanning_tree(g) == [[0]]

    def test_mst_error_cases(self) -> None:
        empty = Graph()
        with pytest.raises(ValueError):
            GraphAlgorithms.get_least_spanning_tree(empty)

        directed = Graph()
        directed.load_graph_from_file(EXAMPLES_DIR / "graph_directed.txt")
        with pytest.raises(ValueError):
            GraphAlgorithms.get_least_spanning_tree(directed)

        disconnected = Graph()
        disconnected.load_from_matrix(
            [
                [0, 1, 0, 0],
                [1, 0, 0, 0],
                [0, 0, 0, 2],
                [0, 0, 2, 0],
            ]
        )
        with pytest.raises(ValueError):
            GraphAlgorithms.get_least_spanning_tree(disconnected)


class TestTravelingSalesmanProblem:
    """Tests for ACO, Held-Karp DP, and Simulated Annealing TSP solvers."""

    def test_tsp_graph_11_all_three_solvers(self) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_11.txt")
        alg = GraphAlgorithms

        res_aco = alg.solve_traveling_salesman_problem(g, seed=42)
        res_dp = alg.solve_traveling_salesman_problem_dynamic_programming(g)
        res_sa = alg.solve_traveling_salesman_problem_simulated_annealing(
            g, seed=42
        )

        for res in (res_aco, res_dp, res_sa):
            _assert_valid_tour(g, res)
            assert res.distance == 253.0

    def test_tsp_directed_graph_all_three_solvers(self) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_directed.txt")
        alg = GraphAlgorithms

        res_dp = alg.solve_traveling_salesman_problem_dynamic_programming(g)
        res_aco = alg.solve_traveling_salesman_problem(g, seed=7)
        res_sa = alg.solve_traveling_salesman_problem_simulated_annealing(
            g, seed=7
        )

        for res in (res_dp, res_aco, res_sa):
            _assert_valid_tour(g, res)
            assert res.distance == res_dp.distance
        # Optimal for graph_directed.txt: 1->2 (10)->4 (10)->3 (9)->1 (6) = 35
        assert res_dp.distance == 35.0

    def test_tsp_incomplete_cycle_and_loops(self) -> None:
        alg = GraphAlgorithms
        # 4-cycle without diagonals: unique tour 1-2-3-4-1 (distance 10)
        cycle = Graph()
        cycle.load_from_matrix(
            [
                [0, 1, 0, 4],
                [1, 0, 2, 0],
                [0, 2, 0, 3],
                [4, 0, 3, 0],
            ]
        )
        for res in (
            alg.solve_traveling_salesman_problem(cycle, seed=1),
            alg.solve_traveling_salesman_problem_dynamic_programming(cycle),
            alg.solve_traveling_salesman_problem_simulated_annealing(
                cycle, seed=1
            ),
        ):
            _assert_valid_tour(cycle, res)
            assert res.distance == 10.0

        # Incomplete graph with self-loops (graph_loops.txt): 2+4+6+7=19
        loops = Graph()
        loops.load_graph_from_file(EXAMPLES_DIR / "graph_loops.txt")
        for res in (
            alg.solve_traveling_salesman_problem(loops, seed=1),
            alg.solve_traveling_salesman_problem_dynamic_programming(loops),
            alg.solve_traveling_salesman_problem_simulated_annealing(
                loops, seed=1
            ),
        ):
            _assert_valid_tour(loops, res)
            assert res.distance == 19.0

    def test_tsp_small_graphs(self) -> None:
        alg = GraphAlgorithms
        # N = 1 with loop
        g1 = Graph()
        g1.load_from_matrix([[5]])
        for res in (
            alg.solve_traveling_salesman_problem(g1),
            alg.solve_traveling_salesman_problem_dynamic_programming(g1),
            alg.solve_traveling_salesman_problem_simulated_annealing(g1),
        ):
            assert res == TsmResult(vertices=[1, 1], distance=5.0)

        # N = 2 symmetric
        g2 = Graph()
        g2.load_from_matrix([[0, 7], [7, 0]])
        for res in (
            alg.solve_traveling_salesman_problem(g2, seed=1),
            alg.solve_traveling_salesman_problem_dynamic_programming(g2),
            alg.solve_traveling_salesman_problem_simulated_annealing(
                g2, seed=1
            ),
        ):
            _assert_valid_tour(g2, res)
            assert res.distance == 14.0

        # N = 3 asymmetric directed where 1->3->2->1 (12) < 1->2->3->1 (21)
        g3 = Graph()
        g3.load_from_matrix(
            [
                [0, 1, 5],
                [3, 0, 17],
                [3, 4, 0],
            ]
        )
        for res in (
            alg.solve_traveling_salesman_problem(g3, seed=1),
            alg.solve_traveling_salesman_problem_dynamic_programming(g3),
            alg.solve_traveling_salesman_problem_simulated_annealing(
                g3, seed=1
            ),
        ):
            _assert_valid_tour(g3, res)
            assert res.distance == 12.0

    def test_tsp_sparse_backtracking_fallback(self) -> None:
        alg = GraphAlgorithms
        # Unique Hamiltonian cycle: 1->3->2->4->5->1 = 10+1+1+1+1 = 14
        # Greedy from 1 picks 1->2(1) and misses 3!
        g = Graph()
        g.load_from_matrix(
            [
                [0, 1, 10, 0, 0],
                [0, 0, 0, 1, 0],
                [0, 1, 0, 0, 0],
                [0, 0, 0, 0, 1],
                [1, 0, 0, 0, 0],
            ]
        )
        res_dp = alg.solve_traveling_salesman_problem_dynamic_programming(g)
        res_sa = alg.solve_traveling_salesman_problem_simulated_annealing(
            g, seed=1
        )
        res_aco = alg.solve_traveling_salesman_problem(g, seed=1)
        for res in (res_dp, res_sa, res_aco):
            _assert_valid_tour(g, res)
            assert res.distance == 14.0

    def test_tsp_impossible_graphs_raise(self) -> None:
        alg = GraphAlgorithms
        empty = Graph()
        single_no_loop = Graph()
        single_no_loop.load_from_matrix([[0]])

        tree = Graph()
        tree.load_graph_from_file(EXAMPLES_DIR / "graph_no_tsp.txt")

        one_way = Graph()
        one_way.load_from_matrix([[0, 5], [0, 0]])

        no_incoming = Graph()
        no_incoming.load_from_matrix(
            [
                [0, 1, 0],
                [0, 0, 1],
                [0, 1, 0],
            ]
        )

        disconnected = Graph()
        disconnected.load_from_matrix(
            [
                [0, 1, 0, 0],
                [1, 0, 0, 0],
                [0, 0, 0, 1],
                [0, 0, 1, 0],
            ]
        )

        # Every vertex has in-degree >= 1 and out-degree >= 1, yet no
        # Hamiltonian cycle (two triangles sharing one bridge vertex 3).
        bowtie = Graph()
        bowtie.load_from_matrix(
            [
                [0, 1, 1, 0, 0],
                [1, 0, 1, 0, 0],
                [1, 1, 0, 1, 1],
                [0, 0, 1, 0, 1],
                [0, 0, 1, 1, 0],
            ]
        )

        solvers = [
            alg.solve_traveling_salesman_problem,
            alg.solve_traveling_salesman_problem_dynamic_programming,
            alg.solve_traveling_salesman_problem_simulated_annealing,
        ]
        for bad_graph in (
            empty,
            single_no_loop,
            tree,
            one_way,
            no_incoming,
            disconnected,
            bowtie,
        ):
            for solver in solvers:
                with pytest.raises(ValueError):
                    solver(bad_graph)

    def test_tsp_directed_sa_improvement_and_aco_alpha(self) -> None:
        alg = GraphAlgorithms
        # Directed 5-vertex graph where greedy picks suboptimal edge
        g = Graph()
        g.load_from_matrix(
            [
                [0, 1, 5, 50, 50],
                [50, 0, 1, 50, 5],
                [50, 50, 0, 1, 50],
                [5, 50, 50, 0, 1],
                [1, 50, 50, 50, 0],
            ]
        )
        res_dp = alg.solve_traveling_salesman_problem_dynamic_programming(g)
        res_aco = alg.solve_traveling_salesman_problem(
            g, alpha=1.5, beta=2.0, seed=3
        )
        res_sa = alg.solve_traveling_salesman_problem_simulated_annealing(
            g, seed=3
        )
        for res in (res_dp, res_aco, res_sa):
            _assert_valid_tour(g, res)
            assert res.distance == 5.0

    def test_held_karp_rejects_over_20_vertices(self) -> None:
        n = 21
        matrix = [[0 if i == j else 1 for j in range(n)] for i in range(n)]
        g = Graph()
        g.load_from_matrix(matrix)
        alg = GraphAlgorithms
        with pytest.raises(ValueError):
            alg.solve_traveling_salesman_problem_dynamic_programming(g)
