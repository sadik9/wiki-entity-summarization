import logging
import os
import shutil
import tempfile
import zipfile

import pandas as pd

from graph_generator import ProcessManager
from graph_generator.config import Config

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s:%(message)s')


def load_seed_nodes(path) -> tuple[list[str], list[str]]:
    """
    :param path:  csv file path of the seed nodes
    :return list of the seed nodes based on wikidata_id
    """
    df = pd.read_csv(path, index_col=1)
    return df.index.tolist(), df['level3_main_occ'].tolist()


if __name__ == '__main__':
    config = Config()
    datasets = {
        '1_unsupervised': './data/seed_nodes/1/1.csv',
        '1_train': './data/seed_nodes/1/1-train.csv',
        '1_val': './data/seed_nodes/1/1-val.csv',
        '1_test': './data/seed_nodes/1/1-test.csv',
        '2_unsupervised': './data/seed_nodes/2/2.csv',
        '2_train': './data/seed_nodes/2/2-train.csv',
        '2_val': './data/seed_nodes/2/2-val.csv',
        '2_test': './data/seed_nodes/2/2-test.csv',
        '3_unsupervised': './data/seed_nodes/3/3.csv',
        '3_train': './data/seed_nodes/3/3-train.csv',
        '3_val': './data/seed_nodes/3/3-val.csv',
        '3_test': './data/seed_nodes/3/3-test.csv',
        '4_unsupervised': './data/seed_nodes/4/4.csv',
        '4_train': './data/seed_nodes/4/4-train.csv',
        '4_val': './data/seed_nodes/4/4-val.csv',
        '4_test': './data/seed_nodes/4/4-test.csv'
    }
    for name, path in datasets.items():
        seed_nodes, categories = load_seed_nodes(path)
        ProcessManager(name, seed_nodes, categories).run_process()

    dataset_files = []
    with tempfile.TemporaryDirectory() as temp_dir:
        for name in datasets.keys():
            directory = os.path.join(config.output_path, name)
            target_dir = os.path.join(temp_dir, name)
            if os.path.exists(target_dir):
                os.remove(target_dir)
            os.makedirs(target_dir)
            for root, dirs, files in os.walk(directory):
                for file in files:
                    if file.startswith(name):
                        new_file_name = file[:len(name)] + file[len(name) + 1 + 64:]
                        shutil.copy(os.path.join(root, file), os.path.join(target_dir, new_file_name))

        zip_path = os.path.join(config.output_path, f"dataset")
        if os.path.exists(zip_path):
            os.remove(zip_path)
        shutil.make_archive(zip_path, 'zip', temp_dir)
