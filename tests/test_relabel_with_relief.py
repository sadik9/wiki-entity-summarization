"""Variant A relabelling (scripts/relabel_with_relief.py) on a toy graph."""
import importlib.util
from pathlib import Path

import networkx as nx

spec = importlib.util.spec_from_file_location("relabel", Path(__file__).parents[1] / "scripts" / "relabel_with_relief.py")
relabel_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(relabel_module)
relabel = relabel_module.relabel

A, B, C = "QA", "QB", "QC"                  # two roots and a root that will be dropped


def published():
    G = nx.MultiDiGraph()
    for q in (A, B, C):
        G.add_node(q, is_root=True, category="writer", wikidata_label=q)
    for q in ("Q1", "Q2", "Q3"):
        G.add_node(q, wikidata_label=q)
    e = dict(predicate_label="x")
    G.add_edge(A, B, key="P26", predicate="P26", summary_for=B, **e)       # shared by A and B: the bug kept only B
    G.add_edge(B, A, key="P40", predicate="P40", **e)                       # child: twin of A -P22 father-> B
    G.add_edge(A, "Q1", key="P27", predicate="P27", summary_for=A, **e)
    G.add_edge(C, "Q2", key="P27", predicate="P27", summary_for=C, **e)
    G.add_edge("Q2", "Q3", key="P31", predicate="P31", **e)                 # a separate component
    return G


def row(t, twins=(), best=True):
    return {"triple": t, "twins": list(twins), "best": best}


RELIEF = {
    A: [row((A, "P26", B)), row((A, "P22", B), [(B, "P40", A)]), row((A, "P106", "Q9")), row((A, "P27", "Q1"))],
    B: [row((A, "P26", B)), row((B, "P1412", "Q1"), best=False)],
    C: [row((C, "P27", "Q2"))],
}
WIKES = {A: {(A, "P26", B), (A, "P27", "Q1")}, B: {(A, "P26", B)}, C: {(C, "P27", "Q2")}}


def run():
    return relabel(published(), RELIEF, WIKES, {"Q9": {"wikidata_label": "novelist"}},
                   {"P106": {"predicate_label": "occupation"}, "P1412": {"predicate_label": "languages"}},
                   min_summaries=2)


def test_relabel_places_every_summary_and_keeps_the_old_ground_truth():
    G, report, placed = run()
    assert G.edges[A, B, "P26"]["summary_for_all"] == f"{A}|{B}"                # shared: both roots
    assert G.edges[A, B, "P26"]["wikes_summary_for_all"] == f"{A}|{B}"          # the bug's lost copy is back
    assert report["wikes_recovered"] == 1 and report["check_g_wikes_equals_neo4j"]
    assert placed[A][(A, "P22", B)] == (B, "P40", A)                            # D2: the twin in the graph
    assert not G.has_edge(A, B, "P22")
    assert G.edges[A, "Q9", "P106"]["relief_added"] and G.nodes["Q9"]["wikidata_label"] == "novelist"   # D1
    assert G.edges[A, "Q9", "P106"]["predicate_label"] == "occupation"
    assert G.edges[B, "Q1", "P1412"]["summary_for_all"] == B and "summary_best_for" not in G.edges[B, "Q1", "P1412"]
    assert not G.nodes[C]["is_root"] and G.nodes[C]["relief_dropped_root"] and C in G               # D5
    assert "summary_for" not in G.edges[C, "Q2", "P27"]
    assert G.edges[C, "Q2", "P27"]["wikes_summary_for"] == C
    assert report["roots"] == 2 and report["roots_dropped"] == 1
    assert report["added_edges"] == 2 and report["added_nodes"] == 1 and report["placed_on_twin"] == 1
    assert report["relief_ground_truth"] == report["relief_summaries"] == 6
    assert all(v for k, v in report.items() if k.startswith("check_"))


def test_the_published_graph_is_not_changed():
    G = published()
    relabel(G, RELIEF, WIKES, {}, {}, min_summaries=2)
    assert G.edges[A, B, "P26"]["summary_for"] == B and G.nodes[C]["is_root"]
