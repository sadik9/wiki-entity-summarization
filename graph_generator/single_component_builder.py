import copy
import logging
import networkx as nx


class SingleComponentBuilder:
    def __init__(self, expanded_graph: nx.MultiDiGraph, bridges_number: int):
        self.bridges_number = bridges_number
        self.es_graph: nx.MultiDiGraph = copy.deepcopy(expanded_graph)

    def _connect_components(self) -> nx.MultiDiGraph:
        components = list(nx.weakly_connected_components(self.es_graph))
        logging.info(f"Number of components: {len(components)}")
        for i, component in enumerate(components):
            logging.info(f"Component[{i}] size: {len(component)}")

        # TODO: Implement the rest of the function to connect the components
        return self.es_graph

    def build_single_component(self) -> nx.MultiDiGraph:
        if nx.number_weakly_connected_components(self.es_graph) == 1:
            logging.info("The graph is already connected.")
            return self.es_graph
        return self._connect_components()
