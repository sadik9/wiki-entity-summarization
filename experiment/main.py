import pandas as pd
from src.methods.relin import Relin
from src.methods.linksum import Linksum
from src.utils import save_results_to_csv, save_results, save_results_json


def run_method(method, dataset_name, data_path, topK, result_path_backlink=None):
    if method == 'relin':
        model = Relin(dataset_name, data_path)
        model_scores = model.run()
        # Save scores results
        save_results(model_scores, dataset_name, method)
        evaluate_results = model.evaluate(topK, model_scores)

    elif method == 'linksum':
        model = Linksum(dataset_name, data_path, result_path_backlink)
        summaries = model.run()
        save_results_json(summaries, dataset_name, method)
        evaluate_results = model.evaluate(topK, summaries)

    else:
        raise ValueError(f"Unsupported method: {method}")

    # Save results to CSV
    save_results_to_csv(evaluate_results, dataset_name, method, topK)


if __name__ == "__main__":
    dataset_name = '4'
    data_path_template = f"./data/WIKES/{dataset_name}_small_unsupervised/{dataset_name}_small_unsupervised.pkl"
    result_path_backlink = f"./results/backlink/backlinks_{dataset_name}_small_unsupervised.json"
    method = 'linksum'  # or 'linksum'
    topK = 5  # Define your topK value

    run_method(method, dataset_name, data_path_template,
               topK, result_path_backlink)
