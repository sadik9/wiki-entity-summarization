import itertools

import networkx as nx
from commons.storage import fetch_shortest_pairs_between_components_cypher, fetch_shortest_path, \
    remove_component_labels, fetch_shortest_paths, change_component_label_with, label_candidates


def _mark_candidates_sorted_by_largest_group(G: nx.MultiDiGraph):
    # TODO pick the candidates from target entities or target entities and the first neighbors
    components = list(nx.weakly_connected_components(G))
    components = sorted(components, key=len, reverse=True)
    return label_candidates(components)


def _add_paths_between_components(G: nx.MultiDiGraph, top_pairs, component_label, largest_component_label):
    for a, b, _ in top_pairs:
        for s, p, o in fetch_shortest_path(a, b):
            G.add_edge(s, o, p, predicate=p)
    change_component_label_with(component_label, largest_component_label)


def add_top_k_connectors(G: nx.MultiDiGraph, max_depth: int = 2, k: int = 5):
    components = list(nx.weakly_connected_components(G))
    if len(components) == 1:
        print("Graph is already connected.")
        return
    candidate_group_labels = _mark_candidates_sorted_by_largest_group(G)
    largest_group_label = candidate_group_labels[0]

    prev_labels_count = len(components)
    current_depth = 0
    while len(candidate_group_labels) != 1:
        if len(candidate_group_labels) == prev_labels_count:
            current_depth += 1
            if current_depth > max_depth:
                break
        prev_labels_count = len(candidate_group_labels)
        for component_label in candidate_group_labels[1:]:
            top_pairs = fetch_shortest_pairs_between_components_cypher(
                component_label, largest_group_label, max_depth, k
            )
            if len(top_pairs) < k:
                continue
            _add_paths_between_components(G, top_pairs, component_label, largest_group_label)
            candidate_group_labels.remove(component_label)


if __name__ == '__main__':
    G = nx.MultiDiGraph()
    G.add_edge('A', 'B', predicate='Knows')
    G.add_edge('B', 'A', predicate='Knows')
    G.add_edge('B', 'A', predicate='Loves')
    G.add_edge('A', 'C', predicate='Loves')
    G.add_edge('D', 'E', predicate='Loves')
    G.add_edge('E', 'F', predicate='Works With')

    add_top_k_connectors(G, 3, 5)