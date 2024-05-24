from __future__ import annotations

import hashlib
import logging
import multiprocessing
import os
import pickle
import copy
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
from threading import Lock

import networkx as nx
import numpy as np
import pandas as pd

from commons.neo4j_storage import fetch_node_degree, fetch_random_walk_paths, check_and_create_projection
from commons.sqlite_storage import insert_root_entity_metadata, load_degree_distribution, insert_entities_metadata, \
    insert_predicates_metadata, create_metadata_tables
from commons.wiki_entity import WikiEntity
from commons.wiki_mapping import WikiMapping


# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s:%(message)s')
min_valid_summary_edges = 5
random_walk_depth_len = 3
min_random_walk_number = 150
max_random_walk_number = 850
max_threads = min(8, multiprocessing.cpu_count())
graph_lock = Lock()
OUTPUT_PATH = './data/output'

def get_db_path(hashcode: str, name: str) -> str:
    return f"{OUTPUT_PATH}/{name}/{hashcode}.meta.db"


def build_summary_graph_for_node(seed_node: str) -> tuple[list, WikiEntity | None]:
    """
    Build summaries for a single seed node.
    :param seed_node: wikidata_id of the seed node
    :return: list of summaries for the seed node
    """
    summaries = []
    try:
        root_entity = WikiEntity(WikiMapping(wikidata_id=seed_node))
        summaries = root_entity.get_summaries()
        for summary in summaries:
            if summary[0] == summary[2]:
                logging.warning(f"Self loop detected: {summary}")
        return [(summary[0], summary[2], summary[1], seed_node) for summary in summaries if
                summary[0] != summary[2]], root_entity
    except Exception as e:
        logging.error(f"Error processing node {seed_node}: {e}")
    return summaries, None


def build_summary_graph(seed_nodes: list[tuple[str, str, str, int]], name: str, hashcode: str) -> tuple[
    nx.MultiDiGraph, list]:
    """
    Build the summary graph using seed nodes.
    :param hashcode:
    :param name:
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
    db_path = get_db_path(hashcode, name)
    seed_node_ids = list()
    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        future_to_node = {executor.submit(build_summary_graph_for_node, seed_nodes[i][0]): i for
                          i in range(len(seed_nodes))}
        for future in as_completed(future_to_node):
            seed_node_index = future_to_node[future]
            try:
                summaries, wiki_entity = future.result()
                seed_node, gender, category, user_click_counter = seed_nodes[seed_node_index]
                if len(summaries) < min_valid_summary_edges:
                    logging.warning(
                        f"Seed[{seed_node}] with [{len(summaries)}] summaries is less than {min_valid_summary_edges} "
                        "min allowed summaries. Ignoring...")
                    continue
                logging.info(
                    f"Building summary graph for seed node[{seed_node}], number of summaries: {len(summaries)}")
                with graph_lock:
                    for s, t, p, root in summaries:
                        summary_graph.add_edge(s, t, key=p, predicate=p, summary_for=root)
                    summary_graph.nodes[seed_node]['category'] = category
                    summary_graph.nodes[seed_node]['is_root'] = True
                degree = fetch_node_degree(seed_node)
                insert_root_entity_metadata(
                    data=(
                        wiki_entity.wikidata_id,
                        wiki_entity.get_wikidata_label(),
                        wiki_entity.get_wikidata_description(),
                        wiki_entity.wikipedia_id,
                        wiki_entity.wikipedia_page_title,
                        category,
                        user_click_counter,
                        gender,
                        len(summaries),
                        degree
                    ), database_path=db_path)
                seed_node_ids.append(seed_node)
            except Exception as exc:
                logging.error(f"Node {seed_node} generated an exception: {exc}")
    return summary_graph, seed_node_ids


@lru_cache
def get_scaled_random_walk_rage(hashcode: str, name: str) -> dict[str, int]:
    db_path = get_db_path(hashcode, name)
    degree_distribution = load_degree_distribution(database_path=db_path)

    log_degrees = {seed_node: np.log(deg) for seed_node, deg in degree_distribution.items()}

    min_log_deg = min(log_degrees.values())
    max_log_deg = max(log_degrees.values())
    for seed_node, log_deg in log_degrees.items():
        scaled_log_deg = (log_deg - min_log_deg) / (max_log_deg - min_log_deg)
        degree_distribution[seed_node] = int(
            min_random_walk_number + scaled_log_deg * (max_random_walk_number - min_random_walk_number)
        )
    return degree_distribution


def expand_summary_graph_for_node(seed_node: str, hashcode: str, name: str) -> list:
    """
    Expand the graph for a single seed node using random walks.
    :param seed_node: wikidata_id of the seed node
    :param hashcode: hashcode of the seed nodes
    :param name: name of the seed nodes
    :return: list of expanded edges for the seed node
    """
    expanded_edges = []
    try:
        walks = fetch_random_walk_paths(
            seed_node, random_walk_depth_len, get_scaled_random_walk_rage(hashcode, name)[seed_node]
        )
        return [(s, p, t) for walk in walks for s, p, t in walk]
    except Exception as e:
        logging.error(f"Error processing node {seed_node}: {e}")
    return expanded_edges


def expand_summary_graph(seed_nodes: list[str], summary_graph: nx.MultiDiGraph, hashcode: str,
                         name: str) -> nx.MultiDiGraph:
    """
    Expand the summary graph using random walks based on seed nodes.
    :param name:
    :param hashcode:
    :param seed_nodes: list of seed nodes based on wikidata_id
    :param summary_graph: the existing summary graph
    :return: nx.MultiDiGraph expanded graph using random walk based on the seed nodes
    """
    expanded_graph = copy.deepcopy(summary_graph)
    check_and_create_projection()
    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        future_to_node = {executor.submit(expand_summary_graph_for_node, seed_node, hashcode, name): seed_node for
                          seed_node in
                          seed_nodes}
        for future in as_completed(future_to_node):
            seed_node = future_to_node[future]
            try:
                expanded_edges = future.result()
                logging.info(f"Expanding graph with {len(expanded_edges)} edges for seed node[{seed_node}]")
                with graph_lock:
                    for s, p, t in expanded_edges:
                        if not expanded_graph.has_edge(s, t, key=p):
                            expanded_graph.add_edge(s, t, key=p, predicate=p)
            except Exception as exc:
                logging.error(f"Error during expansion: {exc}")

    return expanded_graph


def connect_components(expanded_graph: nx.MultiDiGraph, bridges_number: int) -> nx.MultiDiGraph:
    """
    :expanded_graph expanded graph using random walk based on the seed_nodes
    :bridges_number find K-shortest paths connecting components and add them to the graph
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
    exit()
    # TODO: Implement the rest of the function to connect the components


def build_entities_metadata(es_graph: nx.MultiDiGraph, db_path) -> str:
    """
    Fetch the wikidata label, wikidata description, wikipedia title, and wikipedia id of each used predicates
    and add it to the local DB
    :es_graph single connected component multi-directed graph called entity summarization graph
    :return path of the generated SQLite file
    """

    def insert_callback(entities):
        for entity in entities:
            qid, wikidata_label, wikidata_desc, wikipedia_id, wikipedia_title = entity
            if wikidata_label:
                es_graph.nodes[qid]['wikidata_label'] = wikidata_label
            if wikidata_desc:
                es_graph.nodes[qid]['wikidata_desc'] = wikidata_desc
            if wikipedia_id:
                es_graph.nodes[qid]['wikipedia_id'] = wikipedia_id
            if wikipedia_title:
                es_graph.nodes[qid]['wikipedia_title'] = wikipedia_title

    entity_ids = set(es_graph.nodes())
    insert_entities_metadata(entity_ids=entity_ids, callback=insert_callback, database_path=db_path)


def build_predicates_metadata(es_graph: nx.MultiDiGraph, db_path) -> str:
    """
    Fetch the labels and descriptions of each used predicates and add it to the local DB
    :es_graph single connected component multi-directed graph called entity summarization graph
    :return path of the generated SQLite file
    """

    def insert_callback(predicates):
        predicates = {predicate: {"label": label, "description": description} for predicate, label, description in
                      predicates}
        for s, t, data in es_graph.edges(data=True):
            if data['predicate'] in predicates:
                label = None if 'label' not in predicates[data['predicate']] else predicates[data['predicate']]['label']
                description = None if 'description' not in predicates[data['predicate']] else \
                    predicates[data['predicate']]['description']
                if es_graph.has_edge(s, t, data['predicate']):
                    if label:
                        es_graph.edges[s, t, data['predicate']]['predicate_label'] = label
                    if description:
                        es_graph.edges[s, t, data['predicate']]['predicate_desc'] = description

    predicate_ids = set()
    for s, t, data in es_graph.edges(data=True):
        predicate_ids.add(data['predicate'])
    insert_predicates_metadata(predicate_ids=predicate_ids, callback=insert_callback, database_path=db_path)


def insert_metadata(es_graph: nx.MultiDiGraph, hashcode, name):
    db_path = get_db_path(hashcode, name)
    build_entities_metadata(es_graph, db_path)
    build_predicates_metadata(es_graph, db_path)
    path = f"{OUTPUT_PATH}/{name}/es_graph_{hashcode}.pkl"
    with open(path, "wb") as f:
        pickle.dump(es_graph, f)


def load_seed_nodes(path) -> list[tuple[str, str, str, int]]:
    """
    :param path:  csv file path of the seed nodes
    :return list of the seed nodes based on wikidata_id
    """
    df = pd.read_csv(path, index_col=1)
    return list(zip(df.index.tolist(), df['gender'], df['level3_main_occ'].tolist(), df['wiki_readers_2015_2018']))


def load_summary_graph(seed_nodes: list[tuple[str, str, str, int]], name) -> tuple[nx.MultiDiGraph, list, str]:
    seed_node_hash = hashlib.sha256(''.join([t[0] for t in seed_nodes]).encode()).hexdigest()
    path = f"{OUTPUT_PATH}/{name}/summary_graph_{seed_node_hash}.pkl"
    db_path = get_db_path(seed_node_hash, name)
    create_metadata_tables(database_path=db_path)
    if not os.path.exists(path):
        summary_graph, seed_node_ids = build_summary_graph(seed_nodes, name, seed_node_hash)
        with open(path, "wb") as f:
            pickle.dump(summary_graph, f)
    with open(path, "rb") as f:
        summary_graph = pickle.load(f)
        seed_node_ids = [node for node, data in summary_graph.nodes(data=True) if data.get('is_root', False)]
        return summary_graph, seed_node_ids, seed_node_hash


def load_expanded_graph(seed_nodes: list[str], summary_graph: nx.MultiDiGraph, hashcode: str,
                        name: str) -> nx.MultiDiGraph:
    path = f"{OUTPUT_PATH}/{name}/expanded_graph_{hashcode}.pkl"
    if not os.path.exists(path):
        expanded_graph = expand_summary_graph(seed_nodes, summary_graph, hashcode, name)
        with open(path, "wb") as f:
            pickle.dump(expanded_graph, f)
    with open(path, "rb") as f:
        return pickle.load(f)


def load_single_weakly_connected_component(expanded_graph: nx.MultiDiGraph, bridges_number: int, hashcode: str,
                                           name: str) -> nx.MultiDiGraph:
    path = f"{OUTPUT_PATH}/{name}/es_graph_{hashcode}.pkl"
    if not os.path.exists(path):
        es_graph = connect_components(expanded_graph, bridges_number)
        with open(path, "wb") as f:
            pickle.dump(es_graph, f)
    with open(path, "rb") as f:
        return pickle.load(f)


def main(seed_nodes_path, name):
    os.makedirs(os.path.join(OUTPUT_PATH, name), exist_ok=True)
    seed_nodes = load_seed_nodes(seed_nodes_path)
    logging.info("Seed nodes loaded.")
    logging.info("Building summary graph...")
    summary_graph, seed_node_ids, hashcode = load_summary_graph(seed_nodes, name)
    logging.info("Summary graph loaded.")
    logging.info(summary_graph)
    logging.info("Expanding summary graph...")
    expanded_graph = load_expanded_graph(seed_node_ids, summary_graph, hashcode, name)
    logging.info("Expanded graph loaded.")
    logging.info(expanded_graph)
    logging.info("Connecting components...")
    es_graph = load_single_weakly_connected_component(expanded_graph, 10, hashcode, name)
    logging.info("Entity summarization graph loaded.")
    logging.info(es_graph)
    logging.info("Inserting entities metadata...")
    insert_metadata(es_graph, hashcode, name)
    logging.info("Metadata info inserted.")
    logging.info("Converting to GraphML...")
    nx.write_graphml(es_graph, f"{OUTPUT_PATH}/{name}/es_graph_{hashcode}.graphml")
    logging.info("GraphML file created.")
    logging.info(f"Process completed for [{name}].")


if __name__ == '__main__':
    os.makedirs(OUTPUT_PATH, exist_ok=True)
    main('./data/seed_nodes/1/1.csv', '1')
    # main('./data/seed_nodes/1/1-val.csv', '1_val')
    # main('./data/seed_nodes/1/1-train.csv', '1_train')
    # main('./data/seed_nodes/1/1.csv', '1')
    #
    # main('./data/seed_nodes/2/2-test.csv', '2_test')
    # main('./data/seed_nodes/2/2-val.csv', '2_val')
    # main('./data/seed_nodes/2/2-train.csv', '2_train')
    # main('./data/seed_nodes/2/2.csv', '2')
    #
    # main('./data/seed_nodes/3/3-test.csv', '3_test')
    # main('./data/seed_nodes/3/3-val.csv', '3_val')
    # main('./data/seed_nodes/3/3-train.csv', '3_train')
    # main('./data/seed_nodes/3/3.csv', '3')
    #
    # main('./data/seed_nodes/4/4-test.csv', '4_test')
    # main('./data/seed_nodes/4/4-val.csv', '4_val')
    # main('./data/seed_nodes/4/4-train.csv', '4_train')
    # main('./data/seed_nodes/4/4.csv', '4')
