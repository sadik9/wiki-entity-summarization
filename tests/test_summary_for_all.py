"""summary_for_all fix (RELIEF-clarifications §1c) and the SUMMARY_SOURCE switch."""
import sys

sys.argv = sys.argv[:1]                      # Config() parses the command line when commons is imported

import networkx as nx  # noqa: E402

from graph_generator import summary_graph_builder as sgb  # noqa: E402
from graph_generator.config import Config  # noqa: E402

A, B = "Q_hughes", "Q_plath"


def test_a_shared_triple_keeps_both_roots():
    g = nx.MultiDiGraph()
    sgb.SummaryGraphBuilder.add_summary_edge(g, A, B, "P26", A)
    sgb.SummaryGraphBuilder.add_summary_edge(g, A, B, "P26", B)
    sgb.SummaryGraphBuilder.add_summary_edge(g, A, B, "P26", B)          # repeated: no duplicate
    sgb.SummaryGraphBuilder.add_summary_edge(g, A, B, "P737", B)
    assert g.number_of_edges() == 2
    assert g.edges[A, B, "P26"]["summary_for"] == A                     # the first root, as older readers expect
    assert g.edges[A, B, "P26"]["summary_for_all"] == f"{A}|{B}"
    assert g.edges[A, B, "P737"]["summary_for_all"] == B


def test_roots_are_added_in_seed_order_not_completion_order(monkeypatch):
    def load(seed):
        return [(A, B, "P26", seed)], object()

    monkeypatch.setattr(sgb.SummaryGraphBuilder, "load_node_summaries", staticmethod(load))
    for _ in range(5):
        g = sgb.SummaryGraphBuilder([B, A], [], 1, 8).build_summary_graph()
        assert g.edges[A, B, "P26"]["summary_for"] == B
        assert g.edges[A, B, "P26"]["summary_for_all"] == f"{B}|{A}"


def test_summary_source_defaults():
    config = Config()
    saved = config.args.summary_source, config.args.min_valid_summary_edges
    try:
        config.args.min_valid_summary_edges = None                     # as without MIN_VALID_SUMMARY_EDGES in .env
        config.args.summary_source = "wikes"
        assert config.min_valid_summary_edges == 5
        config.args.summary_source = "relief"
        assert config.min_valid_summary_edges == 10
        config.args.min_valid_summary_edges = 7                        # an explicit value wins
        assert config.min_valid_summary_edges == 7
    finally:
        config.args.summary_source, config.args.min_valid_summary_edges = saved
