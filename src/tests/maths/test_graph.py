from lowerhouse.maths.graph import Graph

_graph = {'A': ['B', 'C'],
          'B': ['C', 'D', 'F'],
          'C': ['D'],
          'D': ['C'],
          'E': ['F'],
          'F': ['E']}


class TestGraph:

    def test_init_empty(self):
        graph = Graph()
        assert  isinstance(graph, Graph)

    def test_init(self):
        graph = Graph(_graph)
        assert isinstance(graph, Graph)

    def test_repr_graph(self):
        graph = Graph(_graph)
        assert repr(graph) == repr(_graph)

    def test_eq(self):
        graph_1 = Graph(_graph)
        _graph_2 = {'A': ['B', 'C'],
                    'B': ['C', 'D', 'F'],
                    'C': ['D'],
                    'D': ['C'],
                    'F': ['E'],
                    'E': ['F']}
        graph_2 = Graph(_graph_2)
        assert graph_1 == graph_2

    def test_eq_dict(self):
        graph_1 = Graph(_graph)
        graph_2 = {'A': ['B', 'C'],
                    'B': ['C', 'D', 'F'],
                    'C': ['D'],
                    'D': ['C'],
                    'F': ['E'],
                    'E': ['F']}
        assert graph_1 == graph_2

    def test_bfs(self):
        graph = Graph(_graph)
        actual = graph.bfs('A')
        expected = {'A': ['A'],
                    'B': ['A', 'B'],
                    'C': ['A', 'C'],
                    'D': ['A', 'B', 'D'],
                    'E': ['A', 'B', 'F', 'E'],
                    'F': ['A', 'B', 'F']}
        assert actual == expected

    def test_bfs_to_end(self):
        graph = Graph(_graph)
        actual = graph.bfs('A', 'D')
        expected = {'A': ['A'],
                    'B': ['A', 'B'],
                    'C': ['A', 'C'],
                    'D': ['A', 'B', 'D']}
        assert actual == expected

    def test_find_shortest_path(self):
        graph = Graph(_graph)
        actual = graph.find_shortest_path('A', 'D')
        expected = ['A', 'B', 'D']
        assert actual == expected

    def test_find_all_paths(self):
        graph = Graph(_graph)
        actual = graph.find_all_paths('A', 'D')
        expected = [['A', 'B', 'C', 'D'], ['A', 'B', 'D'], ['A', 'C', 'D']]
        assert actual == expected
