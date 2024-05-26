import os
import pickle
import networkx as nx
from collections import defaultdict

# Mapping from file names to their corresponding URLs
file_url_mapping = {
    "1_train.pkl": "[1-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_train.zip)",
    "1_val.pkl": "[1-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_val.zip)",
    "1_test.pkl": "[1-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_test.zip)",
    "2_train.pkl": "[2-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_train.zip)",
    "2_val.pkl": "[2-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_val.zip)",
    "2_test.pkl": "[2-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_test.zip)",
    "3_train.pkl": "[3-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_train.zip)",
    "3_val.pkl": "[3-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_val.zip)",
    "3_test.pkl": "[3-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_test.zip)",
    "4_train.pkl": "[4-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_train.zip)",
    "4_val.pkl": "[4-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_val.zip)",
    "4_test.pkl": "[4-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_test.zip)",
    "1_unsupervised.pkl": "[1-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_unsupervised.zip)",
    "2_unsupervised.pkl": "[2-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_unsupervised.zip)",
    "3_unsupervised.pkl": "[3-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_unsupervised.zip)",
    "4_unsupervised.pkl": "[4-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_unsupervised.zip)"
}

def find_pickle_files(directory):
    """
    Recursively finds all pickle files in the given directory and its subdirectories.
    """
    pickle_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.pkl'):
                pickle_files.append(os.path.join(root, file))
    return pickle_files

def process_graph_file(file_path):
    """
    Processes a single graph pickle file to extract and return required statistics.
    """
    with open(file_path, 'rb') as file:
        G = pickle.load(file)

    # Extract node and edge information
    nodes_data = list(G.nodes(data=True))
    edges_data = list(G.edges(data=True))

    # Calculate the statistics
    num_roots = sum(1 for _, data in nodes_data if data.get('is_root', False))
    num_summary_edges = sum(1 for _, _, data in edges_data if 'summary_for' in data)
    num_nodes = G.number_of_nodes()
    num_edges = G.number_of_edges()

    # Calculate category distribution for root nodes
    category_distribution = {}
    for _, data in nodes_data:
        if data.get('is_root', False):
            category = data.get('category', 'unknown')
            category_distribution[category] = category_distribution.get(category, 0) + 1

    # Sort the category distribution alphabetically
    sorted_category_distribution = dict(sorted(category_distribution.items()))
    category_distribution_str = '<br/> '.join([f"{cat}={count}" for cat, count in sorted_category_distribution.items()])

    return {
        "file_path": file_path,
        "num_roots": num_roots,
        "num_summary_edges": num_summary_edges,
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "category_distribution_str": category_distribution_str,
    }

def generate_output(directory):
    pickle_files = find_pickle_files(directory)
    output_rows = []

    for file_path in pickle_files:
        result = process_graph_file(file_path)
        file_name = os.path.basename(result['file_path'])
        file_url = file_url_mapping.get(file_name, file_name)  # Use the URL mapping or fall back to the file name
        output_rows.append(
            f"| {file_url} | {result['num_roots']} | {result['num_summary_edges']} | "
            f"{result['num_nodes']} | {result['num_edges']} | {result['category_distribution_str']} |"
        )

    header = "| dataset | #roots | #smmary_edges | #nodes | #edges | roots category distribution |"
    separator = "|---------|--------|---------------|--------|--------|------------------------------|"
    output = f"{header}\n{separator}\n" + "\n".join(output_rows)

    return output

# Main execution
if __name__ == "__main__":
    directory = './output'  # Replace with your directory path
    output = generate_output(directory)
    print(output)
