from __future__ import annotations

from collections import deque
from typing import Hashable, Iterable


class Graph:

    def __init__(self, d: dict[Hashable, Iterable[object]] = None, structure: type = dict):
        if d is None:
            d = {}
        self.data = structure(d)
        self.structure = structure

    def __repr__(self):
        return repr(self.data)

    def __eq__(self, other):
        return self.data == other

    def __contains__(self, item):
        return self.data[item]

    def __len__(self):
        return len(self.data)

    def __getitem__(self, item):
        return self.data[item]

    def __setitem__(self, key, value):
        self.data[key] = value

    def __iter__(self):
        return iter(self.data)

    def bfs(self, start, end=None, output: type = None):
        """
        Breadth First Search algorithm to find the shortest path to all nodes

        :param start: start node
        :param end: end node
        :param output: output type
        :return: bfs dict
        """

        # Initialise the bfs dict
        visited = {start: [start]}
        if output is None:
            output = self.structure
        visited = output(visited)

        # Initialise the node visiting queue
        if not isinstance(start, Iterable):
            start = start,
        q = deque(start)

        # Cycle through nodes to be visited until either all nodes have been visited at least once, or the end node has
        # been reached
        while len(q):
            at = q.popleft()
            for element in self.data[at]:
                if element not in visited:
                    visited[element] = [*visited[at], element]
                    if element == end:
                        return visited
                    q.append(element)
        return visited

    def find_all_nodes(self, start: Hashable):
        return list(self.bfs(start).values())

    def find_shortest_path(self, start: Hashable, end: Hashable, bfs_output: type = None) -> list:
        return self.bfs(start, end, bfs_output)[end]

    def find_all_paths(self, start: Hashable, end: Hashable, path: list = None):
        if path is None:
            path = []
        path = path + [start]
        if start == end:
            return [path]
        if start not in self.data:
            return []
        paths = []
        for node in self.data[start]:
            if node not in path:
                new_paths = self.find_all_paths(node, end, path)
                for new_path in new_paths:
                    paths.append(new_path)
        return paths
