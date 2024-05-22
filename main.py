import hashlib
import logging
import multiprocessing
import os
import pickle
import copy
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

import networkx as nx
import pandas as pd

from commons.storage import check_and_create_projection, fetch_random_walk_paths
from commons.wiki_entity import WikiEntity
from commons.wiki_mapping import WikiMapping

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s:%(message)s')
min_valid_summary_edges = 5
random_walk_depth_len = 3
random_walk_number = 300
max_threads = min(8, multiprocessing.cpu_count())
graph_lock = Lock()


def build_summary_graph_for_node(seed_node: str, category: str) -> list:
    """
    Build summaries for a single seed node.
    :param seed_node: wikidata_id of the seed node
    :param category: category of the seed node
    :return: list of summaries for the seed node
    """
    summaries = []
    try:
        root_entity = WikiEntity(WikiMapping(wikidata_id=seed_node))
        summaries = root_entity.get_summaries()
        return [(summary[0], summary[2], summary[1], seed_node) for summary in summaries if summary[0] != summary[2]]
    except Exception as e:
        logging.error(f"Error processing node {seed_node}: {e}")
    return summaries


def build_summary_graph(seed_nodes: list[tuple[str, str]]) -> tuple[nx.MultiDiGraph, list]:
    """
    Build the summary graph using seed nodes.
    :param seed_nodes: list of seed nodes based on wikidata_id
    :return: nx.MultiDiGraph containing seed nodes as root and the summary edges containing summary_for attribute
    Node info:
    'Q43416', data = {
        'is_root': True,
        'category': 'actor'}
    Edge info:
    'Q43416', 'Q3820', data = {
        'predicate': 'P19',
        'summary_for': 'Q43416'}
    """
    summary_graph = nx.MultiDiGraph()
    to_remove = set()
    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        future_to_node = {executor.submit(build_summary_graph_for_node, seed_node, category): (seed_node, category) for
                          seed_node, category in seed_nodes}
        for future in as_completed(future_to_node):
            seed_node, category = future_to_node[future]
            try:
                summaries = future.result()
                if len(summaries) < min_valid_summary_edges:
                    logging.warning(
                        f"Seed[{seed_node}] with [{len(summaries)}] summaries is less than {min_valid_summary_edges} "
                        "min allowed summaries. Ignoring...")
                    to_remove.add((seed_node, category))
                    continue
                logging.info(
                    f"Building summary graph for seed node[{seed_node}], number of summaries: {len(summaries)}")
                with graph_lock:
                    for s, t, p, root in summaries:
                        summary_graph.add_edge(s, t, key=(p, root), predicate=p, summary_for=root)
                    summary_graph.nodes[seed_node]['category'] = category
                    summary_graph.nodes[seed_node]['is_root'] = True
            except Exception as exc:
                logging.error(f"Node {seed_node} generated an exception: {exc}")
    seed_nodes = list(set(seed_nodes) - to_remove)
    return summary_graph, seed_nodes


#
# def build_summary_graph(seed_nodes: list[tuple[str, str]]) -> nx.MultiDiGraph:
#     """
#     :param seed_nodes list of the seed nodes based on wikidata_id
#     :return nx.MultiDiGraph containing seed nodes as root and the summary edges containing summary_for attribute
#     Node info:
#     'Q43416', data = {
#     'is_root': True,
#     'category': 'actor'}
#     Edge info:
#     'Q43416', 'Q3820', data = {
#     'predicate': 'P19',
#     'summary_for': 'Q43416'}
#     """
#     summary_graph = nx.MultiDiGraph()
#     total_seed_nodes = len(seed_nodes)
#     total_summaries = 0
#     total_summary_list = []
#     for i, (seed_node, category) in enumerate(seed_nodes):
#         root_entity = WikiEntity(WikiMapping(wikidata_id=seed_node))
#         summaries = root_entity.get_summaries()
#         if len(summaries) < min_valid_summary_edges:
#             logging.warning(
#                 f"Seed node[{i}]: {seed_node} with {len(summaries)} is less than {min_valid_summary_edges} "
#                 "min valid summaries. Ignoring...")
#             continue
#         logging.info(f"Building summary graph for seed node[{i}]: {seed_node}, number of summaries: {len(summaries)}")
#         total_summaries += len(summaries)
#         for summary in summaries:
#             if summary[0] == summary[2]:
#                 logging.warning(f"Self loop detected: {summary}")
#                 continue
#             summary_graph.add_edge(summary[0], summary[2], key=(summary[1], seed_node), predicate=summary[1],
#                                    summary_for=seed_node)
#         total_summary_list.extend(summaries)
#         summary_graph.nodes[seed_node]['category'] = category
#         summary_graph.nodes[seed_node]['is_root'] = True
#
#     logging.info(f"Total seed nodes: {total_seed_nodes}, Total summaries: {total_summaries}")
#     return summary_graph
#

def expand_summary_graph_for_node(seed_node: str) -> list:
    """
    Expand the graph for a single seed node using random walks.
    :param seed_node: wikidata_id of the seed node
    :return: list of expanded edges for the seed node
    """
    expanded_edges = []
    try:
        walks = fetch_random_walk_paths(seed_node, random_walk_depth_len, random_walk_number)
        return [(s, p, t) for walk in walks for s, p, t in walk]
    except Exception as e:
        logging.error(f"Error processing node {seed_node}: {e}")
    return expanded_edges


def expand_summary_graph(seed_nodes: list[str], summary_graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """
    Expand the summary graph using random walks based on seed nodes.
    :param seed_nodes: list of seed nodes based on wikidata_id
    :param summary_graph: the existing summary graph
    :return: nx.MultiDiGraph expanded graph using random walk based on the seed nodes
    """
    expanded_graph = copy.deepcopy(summary_graph)
    check_and_create_projection()

    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        future_to_node = {executor.submit(expand_summary_graph_for_node, seed_node): seed_node for seed_node in
                          seed_nodes}
        for future in as_completed(future_to_node):
            seed_node = future_to_node[future]
            try:
                expanded_edges = future.result()
                logging.info(f"Expanding graph with {len(expanded_edges)} edges for seed node[{seed_node}]")
                with graph_lock:
                    for s, p, t in expanded_edges:
                        expanded_graph.add_edge(s, t, key=(p, s), predicate=p)
            except Exception as exc:
                logging.error(f"Error during expansion: {exc}")

    return expanded_graph


# def expand_summary_graph(seed_nodes: list[str], summary_graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
#     """
#     :param seed_nodes list of the seed nodes based on wikidata_id
#     :param summary_graph
#     :return nx.MultiDiGraph expanded graph using random walk based on the seed_nodes
#     """
#     expanded_graph: nx.MultiDiGraph = copy.deepcopy(summary_graph)
#     check_and_create_projection()
#
#     for i, root_entity in enumerate(seed_nodes):
#         logging.info(f"Expanding from root entity[{i}]: {root_entity}")
#         walks = fetch_random_walk_paths(root_entity, random_walk_depth_len, random_walk_number)
#         for walk in walks:
#             for s, p, t in walk:
#                 expanded_graph.add_edge(s, t, key=(p, s), predicate=p)
#     return expanded_graph
#

def connect_components(expanded_graph: nx.MultiDiGraph, bridges_number: int) -> nx.MultiDiGraph:
    """
    :expanded_graph expanded graph using random walk based on the seed_nodes
    :bridges_number find K shortest paths connecting components and add them to the graph
    :return by adding some paths, connect the components to each other, and make a single connected component
    """
    es_graph: nx.MultiDiGraph = copy.deepcopy(expanded_graph)

    if nx.number_weakly_connected_components(es_graph) == 1:
        logging.info("The graph is already connected.")
        return es_graph

    components = list(nx.weakly_connected_components(es_graph))
    logging.info(f"Number of components: {len(components)}")
    for i, component in enumerate(components):
        logging.info(f"Component[{i}] size: {len(component)}")
    #TODO: Implement the rest of the function to connect the components


def build_entities_metadata(es_graph: nx.MultiDiGraph) -> str:
    '''
    :es_graph single connected component multi-directed graph called entity summarization graph
    :return path of the generated SQLite file

    Fetch the wikidata label, wikidata description, wikipedia title, and wikipedia id of each used predicates and add it to the local DB
    '''
    pass


def build_predicates_metadata(es_graph: nx.MultiDiGraph) -> str:
    '''
    :es_graph single connected component multi-directed graph called entity summarization graph
    :return path of the generated SQLite file

    Fetch the labels and descriptions of each used predicates and add it to the local DB
    '''
    pass


def add_metadata_indexes(sqlite_path: str):
    '''
    :sqlite_path sqlite file path

    Add indexes to the tables to fetch the results faster
    '''
    pass


def check_missing_labels_over_metadata():
    pass


def add_abstracts_to_wikipedia_based_entities():
    pass


def load_seed_nodes(path) -> list[tuple[str, str]]:
    """
    :param path:  csv file path of the seed nodes
    :return list of the seed nodes based on wikidata_id
    """
    df = pd.read_csv(path)
    return list(zip(df['wikidata_code'].tolist(), df['level3_main_occ'].tolist()))


def load_summary_graph(seed_nodes) -> tuple[nx.MultiDiGraph, list, str]:
    seed_node_hash = hashlib.sha256(''.join([t[0] for t in seed_nodes]).encode()).hexdigest()
    path = f"./data/output/summary_graph_{seed_node_hash}.pkl"
    if not os.path.exists(path):
        summary_graph, seed_nodes = build_summary_graph(seed_nodes)
        with open(path, "wb") as f:
            pickle.dump(summary_graph, f)
    with open(path, "rb") as f:
        summary_graph = pickle.load(f)
        seed_nodes = [node for node, data in summary_graph.nodes(data=True) if data.get('is_root', False)]
        return summary_graph, seed_nodes, seed_node_hash


def load_expanded_graph(seed_nodes, summary_graph, hash_code) -> nx.MultiDiGraph:
    path = f"./data/output/expanded_graph_{hash_code}.pkl"
    if not os.path.exists(path):
        expanded_graph = expand_summary_graph(seed_nodes, summary_graph)
        with open(path, "wb") as f:
            pickle.dump(expanded_graph, f)
    with open(path, "rb") as f:
        return pickle.load(f)


if __name__ == '__main__':
    os.makedirs('./data/output', exist_ok=True)
    seed_nodes = load_seed_nodes('./data/seed_nodes/3/3.csv')
    logging.info("Seed nodes loaded.")
    logging.info("Building summary graph...")
    summary_graph, seed_nodes, hash_code = load_summary_graph(seed_nodes)
    logging.info("Summary graph loaded.")
    logging.info(summary_graph)
    logging.info("Expanding summary graph...")
    expanded_graph = load_expanded_graph(seed_nodes, summary_graph, hash_code)
    logging.info("Expanded graph loaded.")
    logging.info(expanded_graph)
    connect_components(expanded_graph, 10)
