import pandas as pd
from src.methods.relin import Relin
from src.utils import save_results_to_csv, save_results


def run_method(method, dataset_name, data_path, topK):
    if method == 'relin':
        model = Relin(dataset_name, data_path)
        model_scores = model.run(topK)
        evaluate_results = model.evaluate(topK, model_scores)

    # elif method == 'linksum':
    #     model = Linksum(dataset_name, data_path)
    #     # Add similar run logic for Linksum here
    #     # results = model.run(topK)
    else:
        raise ValueError(f"Unsupported method: {method}")

    # Save scores results
    save_results(model_scores, dataset_name, method)

    # Save results to CSV
    save_results_to_csv(evaluate_results, dataset_name, method, topK)


if __name__ == "__main__":
    dataset_name = '4'
    base_path_template = f"./data/WIKES/{dataset_name}_small_unsupervised/{dataset_name}_small_unsupervised.pkl"
    method = 'relin'  # or 'linksum'
    topK = 5  # Define your topK value

    run_method(method, dataset_name, base_path_template, topK)
