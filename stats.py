import itertools
import os
import pickle

import networkx as nx


def find_pickle_files(directory):
    pickle_files = {}
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.pkl'):
                if (not file.startswith('es_graph')
                        and not file.startswith('summary_graph')
                        and not file.startswith('expanded_graph')):
                    pickle_files[file[:-len('.pkl')]] = os.path.join(root, file)
    return pickle_files


def process_graph_file(file_path):
    with open(file_path, 'rb') as file:
        G: nx.MultiGraph = pickle.load(file)

    # Extract node and edge information
    nodes_data = list(G.nodes(data=True))
    edges_data = list(G.edges(data=True))

    num_roots = sum(1 for _, data in nodes_data if data.get('is_root', False))
    num_summary_edges = sum(1 for _, _, data in edges_data if 'summary_for' in data)
    num_nodes = G.number_of_nodes()
    num_edges = G.number_of_edges()
    predicates = set(data['predicate'] for _, _, data in edges_data if 'predicate' in data)

    category_distribution = {}
    for _, data in nodes_data:
        if data.get('is_root', False):
            category = data.get('category', 'unknown')
            category_distribution[category] = category_distribution.get(category, 0) + 1

    sorted_category_distribution = dict(sorted(category_distribution.items()))
    category_distribution_str = '<br/> '.join([f"{cat}={count}" for cat, count in sorted_category_distribution.items()])

    return {
        "file_path": file_path,
        "num_roots": num_roots,
        "num_summary_edges": num_summary_edges,
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "num_predicates": len(predicates),
        "category_distribution_str": category_distribution_str,
    }


def generate_output(directory, files, base_url, time_report):
    pickle_files = find_pickle_files(directory)
    output_rows = []
    file_urls = ""
    for f in files:
        pickle_file = pickle_files.get(f)
        result = process_graph_file(pickle_file)
        file_url = f"[{f}]({base_url}/{f}.zip"
        file_urls += f"{file_url} \n"
        output_rows.append(
            f"| {f} | {result['num_roots']} | {result['num_summary_edges']} | "
            f"{result['num_nodes']} | {result['num_edges']} | {result['num_predicates']} |"
            f" {result['category_distribution_str']} | {time_report[f]}|"
        )

    header = ("| dataset | #roots | #smmary_edges | #nodes | #edges | #predicates | "
              "roots category distribution | Running Time(sec) |")
    separator = ("|-------------|--------|---------------|--------|-----|--------|"
                 "------------------------------|------------|")
    output = f"{header}\n{separator}\n" + "\n".join(output_rows)

    return output, file_urls


if __name__ == "__main__":
    datasets = ['1', '2', '3', '4']
    sizes = ['small', 'medium', 'large']
    types = ['unsupervised', 'train', 'val', 'test']
    dataset_files = list(itertools.product(list(itertools.product(datasets, sizes)), types))
    files = []
    for (dataset, size), t in dataset_files:
        files.append(f"{dataset}_{size}_{t}")

    time_report = {

        '1_small_unsupervised': 91.934,
        '1_small_train': 66.023,
        '1_small_val': 14.364,
        '1_small_test': 14.6,
        '1_medium_unsupervised': 155.368,
        '1_medium_train': 111.636,
        '1_medium_val': 22.957,
        '1_medium_test': 26.187,
        '1_large_unsupervised': 353.113,
        '1_large_train': 244.544,
        '1_large_val': 57.263,
        '1_large_test': 60.466,
        '2_small_unsupervised': 118.014,
        '2_small_train': 84.364,
        '2_small_val': 18.651,
        '2_small_test': 19.851,
        '2_medium_unsupervised': 196.413,
        '2_medium_train': 142.091,
        '2_medium_val': 31.722,
        '2_medium_test': 33.674,
        '2_large_unsupervised': 475.679,
        '2_large_train': 333.148,
        '2_large_val': 68.62,
        '2_large_test': 87.07,
        '3_small_unsupervised': 126.119,
        '3_small_train': 89.874,
        '3_small_val': 21.021,
        '3_small_test': 21.743,
        '3_medium_unsupervised': 208.157,
        '3_medium_train': 141.563,
        '3_medium_val': 36.045,
        '3_medium_test': 36.967,
        '3_large_unsupervised': 489.409,
        '3_large_train': 334.864,
        '3_large_val': 84.089,
        '3_large_test': 92.545,
        '4_small_unsupervised': 177.63,
        '4_small_train': 127.614,
        '4_small_val': 29.081,
        '4_small_test': 27.466,
        '4_medium_unsupervised': 301.718,
        '4_medium_train': 217.699,
        '4_medium_val': 46.793,
        '4_medium_test': 46.317,
        '4_large_unsupervised': 768.99,
        '4_large_train': 544.893,
        '4_large_val': 116.758,
        '4_large_test': 118.524,
    }

    output_path = './data/output/'
    directory = './data/output'
    base_url = "https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v1.0"
    output, file_urls = generate_output(directory, files, base_url, time_report)
    print(output)
    print(file_urls)
