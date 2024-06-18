from tqdm import tqdm
import numpy as np
import math

from src.dataset_loader import DatasetLoader
from src.triple_processor import TripleProcessor
from src.evaluation_metrics import EvaluationMetrics


class Linksum:

    def __init__(self, dataset_name, data_path):
        """
        Initialize the Linksum object.
        :param dataset_name: Name of the dataset.
        :param data_path: Path to the dataset.
        """
        self.dataset_name = dataset_name
        self.data_path = data_path
        self.G, self.nodes, self.node_labels, self.root_nodes, self.desc = DatasetLoader.load_dataset(
            data_path)
        self.triples = TripleProcessor.extract_triples(self.G)
