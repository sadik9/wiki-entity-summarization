"""
Compare a newly generated dataset (final graph pickle) with the published WikES release, e.g. v1.0.5.

    poetry run python scripts/compare_with_v105.py \
        --new "data/output/2_small_unsupervised/2_small_unsupervised_<hash>.pkl" \
        --old "../wikes-toolkit data/data/1.0.5/WikiCinema-s.pkl"

Ground truth per edge: summary_for_all (every root) if present, else summary_for, as the patched toolkit reads it.
--new-ground-truth best_per_pair / wikes selects summary_best_for / wikes_summary_for(_all) (RELIEF variant A,
1.0.5-relief).
"""
from __future__ import annotations

import argparse
import pickle
import statistics

import networkx as nx


def load(path: str) -> nx.MultiDiGraph:
    with open(path, "rb") as f:
        return pickle.load(f)


GROUND_TRUTHS = {"default": ("summary_for_all", "summary_for"), "best_per_pair": ("summary_best_for",),
                 "wikes": ("wikes_summary_for_all", "wikes_summary_for")}


def summaries_by_root(graph: nx.MultiDiGraph, ground_truth: str = "default") -> dict[str, set[tuple[str, str, str]]]:
    """Ground truth of the graph's roots only (a dropped root keeps its node, not its root status)."""
    roots = {n for n, d in graph.nodes(data=True) if d.get("is_root")}
    summaries: dict[str, set[tuple[str, str, str]]] = {}
    for s, t, data in graph.edges(data=True):
        value = next((data[k] for k in GROUND_TRUTHS[ground_truth] if data.get(k)), "")
        for root in filter(None, value.split("|")):
            if root in roots:
                summaries.setdefault(root, set()).add((s, data["predicate"], t))
    return summaries


def describe(graph: nx.MultiDiGraph, ground_truth: str = "default") -> dict[str, float]:
    roots = [n for n, d in graph.nodes(data=True) if d.get("is_root")]
    summaries = summaries_by_root(graph, ground_truth)
    counts = [len(summaries.get(root, ())) for root in roots] or [0]
    return {
        "roots": len(roots),
        "summary edges": sum(counts),
        "summaries per root (mean)": statistics.mean(counts),
        "summaries per root (median)": statistics.median(counts),
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "predicates": len({d.get("predicate") for *_, d in graph.edges(data=True)}),
        "edges without predicate": sum(1 for *_, d in graph.edges(data=True) if not d.get("predicate")),
        "nodes without label (%)": 100 * sum("wikidata_label" not in d for _, d in graph.nodes(data=True))
                                   / max(graph.number_of_nodes(), 1),
        "weakly connected components": nx.number_weakly_connected_components(graph),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--new", required=True, help="final graph pickle of the new dataset")
    parser.add_argument("--old", required=True, help="pickle of the published dataset to compare with")
    parser.add_argument("--new-ground-truth", choices=sorted(GROUND_TRUTHS), default="default")
    args = parser.parse_args()

    new_graph, old_graph = load(args.new), load(args.old)
    new_stats, old_stats = describe(new_graph, args.new_ground_truth), describe(old_graph)
    print(f"{'metric':<32}{'old':>14}{'new':>14}")
    for metric in old_stats:
        print(f"{metric:<32}{old_stats[metric]:>14.2f}{new_stats[metric]:>14.2f}")

    new_summaries, old_summaries = summaries_by_root(new_graph, args.new_ground_truth), summaries_by_root(old_graph)
    common = sorted(new_summaries.keys() & old_summaries.keys())
    print(f"\nroots: {len(common)} in both, {len(old_summaries.keys() - new_summaries.keys())} only in old, "
          f"{len(new_summaries.keys() - old_summaries.keys())} only in new")
    if common:
        jaccard = [len(new_summaries[r] & old_summaries[r]) / len(new_summaries[r] | old_summaries[r]) for r in common]
        ratio = [len(new_summaries[r]) / len(old_summaries[r]) for r in common]
        print(f"summary overlap per common root (Jaccard): mean={statistics.mean(jaccard):.3f} "
              f"median={statistics.median(jaccard):.3f}")
        print(f"summary count new/old per common root: mean={statistics.mean(ratio):.3f} "
              f"median={statistics.median(ratio):.3f}")
        lost = sorted(common, key=lambda r: len(new_summaries[r]) / len(old_summaries[r]))[:10]
        print("roots that lost the most summaries:",
              ", ".join(f"{r} ({len(old_summaries[r])}->{len(new_summaries[r])})" for r in lost))


if __name__ == "__main__":
    main()
