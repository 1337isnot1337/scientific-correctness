from fractions import Fraction

import networkx as nx


print(f"NetworkX {nx.__version__}")
for graph_type in (nx.MultiGraph, nx.MultiDiGraph):
    graph = graph_type()
    graph.add_edge(0, 1, weight=4)
    graph.add_edge(0, 1)
    graph.add_edge(0, 2, weight=2)
    target = "in" if graph.is_directed() else "out"

    # One target has degree two, and the other has degree one.
    for weight, expected in ((None, Fraction(5, 3)), ("weight", Fraction(12, 7))):
        actual = nx.average_neighbor_degree(graph, nodes=[0], target=target, weight=weight)
        print(f"{graph_type.__name__}, {weight=}: actual={actual[0]}, expected={expected}")
