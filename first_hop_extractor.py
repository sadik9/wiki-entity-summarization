import logging
import os
import pickle
from functools import lru_cache

import networkx as nx
import pandas as pd

from commons.neo4j_storage import fetch_first_neighbors, fetch_node_degree
from graph_generator.config import Config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s:%(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


@lru_cache
def load_seed_nodes(path) -> list[str]:
    """
    :param path:  csv file path of the seed nodes
    :return list of the seed nodes based on wikidata_id
    """
    df = pd.read_csv(path, index_col=1)
    return df.index.tolist()


if __name__ == '__main__':
    config = Config()

    dataset_configs = {
        '1': './data/seed_nodes/1/1.csv',
        '2': './data/seed_nodes/2/2.csv',
        '3': './data/seed_nodes/3/3.csv',
        '4': './data/seed_nodes/4/4.csv',
    }
    os.makedirs(f"{config.output_path}/first_hop_graph", exist_ok=True)
    for name, path in dataset_configs.items():
        seed_nodes = load_seed_nodes(path)
        graph = nx.MultiDiGraph()
        for seed_node in seed_nodes:
            graph.add_node(seed_node, is_root=True)
        for seed_node in seed_nodes:
            logger.info(f"Fetching first hop neighbors for {seed_node}")
            first_hop_neighbors = fetch_first_neighbors(seed_node)
            logger.info(f"Adding first hop neighbors [{len(first_hop_neighbors)}] to the graph")
            for s, p, o in first_hop_neighbors:
                if graph.has_edge(s, o, p):
                    continue
                graph.add_edge(s, o, key=p, predicate=p)
        for node in graph.nodes:
            logger.info(f"Fetching degree for {node}")
            node_degree_in_wikidata_original_graph = fetch_node_degree(node)
            logger.info(f"Degree for {node} is {node_degree_in_wikidata_original_graph}")
            graph.nodes[node]['degree'] = node_degree_in_wikidata_original_graph

        logger.info(f"Saving the first hop graph for {name}")
        with open(f"{config.output_path}/first_hop_graph/{name}.pkl", 'wb') as file:
            pickle.dump(graph, file)
