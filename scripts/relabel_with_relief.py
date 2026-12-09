"""
Variant A (RELIEF ground-truth policy §8): relabel published WikES graphs with the RELIEF ground truth.

    python scripts/relabel_with_relief.py --run-id seeds-v1 \
        --old-dir ~/.wikes_data/1.0.5 --out-dir ~/.wikes_data/1.0.5-relief [--only WikiCinema-s ...]

Reads PostgreSQL (relief_summaries, entity and predicate metadata) and Neo4j (the authors' SUMMARY edges) with the
DB_* / NEO4J_* variables of the preprocessor's .env. Per published file (the graphs are not regenerated):

  old ground truth  every `summary_for` is removed; the authors' ground truth is re-read from Neo4j SUMMARY edges and
                    stored as wikes_summary_for / wikes_summary_for_all (D3). Neo4j has one SUMMARY edge per root, so
                    this also restores the triples the generator's overwrite bug lost.
  roots             a root with fewer than MIN_SUMMARIES RELIEF summaries stops being a root (is_root = False,
                    relief_dropped_root = True); its node and edges stay (D5).
  RELIEF summaries  each summary of a kept root goes on the copy of the fact that is in the graph: the summary itself
                    (root as subject where possible), else its collapsed inverse/symmetric twin (D2); if neither is an
                    edge, the summary is added, with the neighbour node if needed (D1; relief_added = True).
                    summary_for = first root (graph order), summary_for_all = every root ("|"-joined),
                    summary_best_for = roots for which it is the best predicate of its pair (D4).

Writes <out-dir>/<name>.pkl and <out-dir>/reports/<name>.json, and after all files reports/summary.csv and
reports/consistency.json (check c: a root's RELIEF facts are identical in every file it appears in).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import pickle
import subprocess
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import networkx as nx

MIN_SUMMARIES = 10
SETS = ("WikiLitArt", "WikiCinema", "WikiPro", "WikiProFem")
NAMES = [f"{s}-{size}{part}" for s in SETS for size in "sml" for part in ("", "-train", "-val", "-test")]
SUMMARY_KEYS = ("summary_for", "summary_for_all", "summary_best_for", "wikes_summary_for", "wikes_summary_for_all")


# ---------------------------------------------------------------- data from the databases

def pg_connect():
    import psycopg2
    return psycopg2.connect(host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "5432")),
                            dbname=os.getenv("DB_NAME", "wikies"), user=os.getenv("DB_USER", "postgres"),
                            password=os.getenv("DB_PASSWORD", "postgres"))


def relief_summaries(pg, run_id: str) -> dict[str, list[dict]]:
    with pg.cursor() as cur:
        cur.execute("SELECT root, s, p, o, coalesce(collapsed_from, ''), coalesce(best_per_pair, false) "
                    "FROM relief_summaries WHERE run_id = %s ORDER BY root, s, p, o", (run_id,))
        out = defaultdict(list)
        for root, s, p, o, collapsed, best in cur.fetchall():
            twins = [tuple(t.split("|")) for t in collapsed.split()]
            out[root].append({"triple": (s, p, o), "twins": twins, "best": bool(best)})
    if not out:
        raise SystemExit(f"relief_summaries has no rows for run {run_id!r}")
    return out


def wikes_summaries(roots: list[str]) -> dict[str, set[tuple[str, str, str]]]:
    """The authors' ground truth: one SUMMARY edge per (root, triple) in Neo4j, self-loops dropped as the generator
    does (summary_graph_builder.load_node_summaries)."""
    from neo4j import GraphDatabase
    uri = f"bolt://{os.getenv('NEO4J_HOST', 'localhost')}:{os.getenv('NEO4J_PORT', '7687')}"
    auth = (os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "password"))
    out = defaultdict(set)
    with GraphDatabase.driver(uri, auth=auth) as driver, driver.session() as session:
        records = session.run("""
            UNWIND $roots AS root
            MATCH (s:WikiEntity)-[r:SUMMARY {summary_for: root}]->(t:WikiEntity)
            WHERE s.entityName = root OR t.entityName = root
            RETURN root, s.entityName AS s, r.predicate AS p, t.entityName AS t""", roots=roots)
        for r in records:
            if r["s"] != r["t"]:
                out[r["root"]].add((r["s"], r["p"], r["t"]))
    return out


def entity_metadata(pg, qids) -> dict[str, dict]:
    """Same query and attributes as the generator's MetadataManager (commons/pg_storage.fetch_entities_metadata)."""
    out, qids = {}, sorted(set(qids))
    with pg.cursor() as cur:
        for i in range(0, len(qids), 1000):
            cur.execute("""SELECT DISTINCT ON (wd.name) wd.name, wd.label, wd.description, wp.id, wp.title
                           FROM subjects wd
                           LEFT JOIN wiki_page_to_wiki_data_mappings m ON wd.name = m.wikidata_id
                           LEFT JOIN wikipedia_pages wp ON m.wikipedia_id = wp.id
                           WHERE wd.name IN %s ORDER BY wd.name, (wp.id IS NOT NULL) DESC""", (tuple(qids[i:i + 1000]),))
            for qid, label, desc, wp_id, wp_title in cur.fetchall():
                attrs = {"wikidata_label": label, "wikidata_desc": desc, "wikipedia_id": wp_id,
                         "wikipedia_title": wp_title}
                out[qid] = {k: v for k, v in attrs.items() if v}
    return out


def predicate_metadata(pg, pids) -> dict[str, dict]:
    with pg.cursor() as cur:
        cur.execute("SELECT property_id, property_label, description FROM predicates WHERE property_id IN %s",
                    (tuple(sorted(set(pids))) or ("",),))
        return {pid: {k: v for k, v in (("predicate_label", label), ("predicate_desc", desc)) if v}
                for pid, label, desc in cur.fetchall()}


# ---------------------------------------------------------------- relabelling (pure: no database access)

def _join(roots: list[str]) -> str:
    return "|".join(dict.fromkeys(roots))


def relabel(G: nx.MultiDiGraph, relief: dict[str, list[dict]], wikes: dict[str, set], entity_meta, predicate_meta,
            min_summaries: int = MIN_SUMMARIES) -> tuple[nx.MultiDiGraph, dict, dict]:
    """Returns the relabelled copy, the report and, per kept root, the RELIEF facts with the copy used:
    {root: {summary triple: placed triple}} (for the cross-file check)."""
    G = G.copy()
    roots = [n for n, d in G.nodes(data=True) if d.get("is_root")]
    edges = {(u, d["predicate"], v) for u, v, d in G.edges(data=True)}
    components_before = nx.number_weakly_connected_components(G)
    report = {"nodes_before": G.number_of_nodes(), "edges_before": G.number_of_edges(), "roots_before": len(roots)}

    # the published ground truth, kept only to measure what the overwrite bug lost
    published = defaultdict(set)
    for u, v, d in G.edges(data=True):
        if d.get("summary_for"):
            published[d["summary_for"]].add((u, d["predicate"], v))
    for _, _, d in G.edges(data=True):
        for key in SUMMARY_KEYS:
            d.pop(key, None)

    # D3: the authors' ground truth from Neo4j, bug-free
    wikes_for = defaultdict(list)
    for root in roots:
        for t in wikes.get(root, ()):
            wikes_for[t].append(root)
    missing_wikes = [t for t in wikes_for if t not in edges]
    for (s, p, o), owners in wikes_for.items():
        if (s, p, o) in edges:
            G.edges[s, o, p]["wikes_summary_for"] = owners[0]
            G.edges[s, o, p]["wikes_summary_for_all"] = _join(owners)
    report["wikes_summaries"] = sum(len(wikes.get(r, ())) for r in roots)
    report["wikes_published"] = sum(len(v) for v in published.values())
    report["wikes_recovered"] = sum(len(wikes.get(r, set()) - published.get(r, set())) for r in roots)
    report["wikes_published_not_in_neo4j"] = sum(len(published.get(r, set()) - wikes.get(r, set())) for r in roots)
    report["wikes_not_an_edge"] = len(missing_wikes)

    # D5: roots below the minimum
    kept, dropped = [], []
    for root in roots:
        (kept if len(relief.get(root, ())) >= min_summaries else dropped).append(root)
    for root in dropped:
        G.nodes[root]["is_root"] = False
        G.nodes[root]["relief_dropped_root"] = True
    report.update(roots=len(kept), roots_dropped=len(dropped), dropped=sorted(dropped))

    # D1/D2: place every RELIEF summary of a kept root
    summary_for, best_for, placed = defaultdict(list), defaultdict(list), {}
    added_edges, added_nodes, used = [], set(), Counter()
    for root in kept:
        placed[root] = {}
        for row in relief[root]:
            candidates = [row["triple"]] + row["twins"]
            target = next((t for t in candidates if t in edges), None)
            if target is None:
                target = row["triple"]
                s, p, o = target
                for node in (s, o):
                    if node not in G:
                        G.add_node(node, **entity_meta.get(node, {}), relief_added=True)
                        added_nodes.add(node)
                G.add_edge(s, o, key=p, predicate=p, **predicate_meta.get(p, {}), relief_added=True)
                edges.add(target)
                added_edges.append(target)
                used["added"] += 1
            else:
                used["summary" if target == row["triple"] else "twin"] += 1
            placed[root][row["triple"]] = target
            summary_for[target].append(root)
            if row["best"]:
                best_for[target].append(root)
    for (s, p, o), owners in summary_for.items():
        d = G.edges[s, o, p]
        d["summary_for"], d["summary_for_all"] = owners[0], _join(owners)
        if best_for.get((s, p, o)):
            d["summary_best_for"] = _join(best_for[(s, p, o)])

    # checks a, b, d
    gt = defaultdict(set)
    for u, v, d in G.edges(data=True):
        for r in d.get("summary_for_all", "").split("|"):
            if r:
                gt[r].add((u, d["predicate"], v))
    report.update(
        relief_summaries=sum(len(relief[r]) for r in kept),
        relief_ground_truth=sum(len(gt[r]) for r in kept),
        relief_best_per_pair=sum(1 for _, _, d in G.edges(data=True) for r in d.get("summary_best_for", "").split("|") if r),
        placed_on_summary=used["summary"], placed_on_twin=used["twin"], added_edges=used["added"],
        added_nodes=len(added_nodes), shared_triples=sum(len(o) > 1 for o in summary_for.values()),
        nodes=G.number_of_nodes(), edges=G.number_of_edges(),
        components_before=components_before, components=nx.number_weakly_connected_components(G),
        predicates_added=sorted({p for _, p, _ in added_edges} - {d["predicate"] for *_, d in G.edges(data=True)
                                                                  if not d.get("relief_added")}),
        nodes_without_label=sum("wikidata_label" not in G.nodes[n] for n in added_nodes),
    )
    report["check_a_every_summary_is_an_edge"] = all(t in edges for r in kept for t in gt[r])
    report["check_b_min_summaries"] = min((len(gt[r]) for r in kept), default=0) >= min_summaries
    report["check_b_ground_truth_equals_relief"] = all(len(gt[r]) == len(relief[r]) for r in kept)
    report["check_d_components_not_grown"] = report["components"] <= components_before
    report["check_g_wikes_equals_neo4j"] = report["wikes_not_an_edge"] == 0 and report["wikes_published_not_in_neo4j"] == 0
    return G, report, placed


# ---------------------------------------------------------------- driver

def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              cwd=Path(__file__).parent).stdout.strip()
    except OSError:
        return ""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-id", required=True, help="RELIEF run in relief_summaries, e.g. seeds-v1")
    parser.add_argument("--old-dir", type=Path, default=Path.home() / ".wikes_data" / "1.0.5")
    parser.add_argument("--out-dir", type=Path, default=Path.home() / ".wikes_data" / "1.0.5-relief")
    parser.add_argument("--only", nargs="*", help="dataset names (default: all 48)")
    parser.add_argument("--min-summaries", type=int, default=MIN_SUMMARIES)
    args = parser.parse_args()

    names = args.only or NAMES
    missing = [n for n in names if not (args.old_dir / f"{n}.pkl").exists()]
    if missing:
        raise SystemExit(f"missing published files in {args.old_dir}: {missing}")
    (args.out_dir / "reports").mkdir(parents=True, exist_ok=True)

    pg = pg_connect()
    relief = relief_summaries(pg, args.run_id)
    graphs = {}
    for name in names:
        with open(args.old_dir / f"{name}.pkl", "rb") as f:
            graphs[name] = pickle.load(f)
        print(f"loaded {name}", flush=True)
    all_roots = sorted({n for G in graphs.values() for n, d in G.nodes(data=True) if d.get("is_root")})
    wikes = wikes_summaries(all_roots)
    needed_nodes, needed_predicates = set(), set()
    for root in all_roots:
        for row in relief.get(root, ()):
            s, p, o = row["triple"]
            needed_nodes.update((s, o))
            needed_predicates.add(p)
    entity_meta, predicate_meta = entity_metadata(pg, needed_nodes), predicate_metadata(pg, needed_predicates)

    rows, placements = [], {}
    for name in names:
        t0 = time.time()
        G, report, placed = relabel(graphs.pop(name), relief, wikes, entity_meta, predicate_meta, args.min_summaries)
        with open(args.out_dir / f"{name}.pkl", "wb") as f:
            pickle.dump(G, f, protocol=pickle.HIGHEST_PROTOCOL)
        report = {"dataset": name, "seconds": round(time.time() - t0, 1), **report}
        (args.out_dir / "reports" / f"{name}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        rows.append(report)
        placements[name] = placed
        print(f"{name}: roots {report['roots']} (-{report['roots_dropped']}), RELIEF GT {report['relief_ground_truth']}"
              f" (+{report['added_edges']} edges, +{report['added_nodes']} nodes), WikES GT {report['wikes_summaries']}"
              f" (+{report['wikes_recovered']} recovered), components {report['components_before']}"
              f"->{report['components']}", flush=True)

    # check c: a root has the same RELIEF facts everywhere; count the files where a different copy was used
    by_root = defaultdict(dict)
    for name, placed in placements.items():
        for root, facts in placed.items():
            by_root[root][name] = facts
    fact_differences, copy_differences = [], 0
    for root, files in by_root.items():
        fact_sets = {frozenset(f) for f in files.values()}
        if len(fact_sets) > 1:
            fact_differences.append(root)
        for summary in next(iter(files.values())):
            copy_differences += len({f.get(summary) for f in files.values()}) > 1
    consistency = {"roots": len(by_root), "check_c_same_facts_everywhere": not fact_differences,
                   "roots_with_different_facts": fact_differences,
                   "facts_on_a_different_copy_somewhere": copy_differences}
    (args.out_dir / "reports" / "consistency.json").write_text(json.dumps(consistency, indent=2), encoding="utf-8")

    columns = [k for k in rows[0] if k not in ("dropped", "predicates_added")]
    with open(args.out_dir / "reports" / "summary.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    manifest = {"version": "1.0.5-relief", "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "relief_run": args.run_id, "min_summaries": args.min_summaries, "generator_commit": git_commit(),
                "source": str(args.old_dir), "files": len(rows),
                "checks_passed": all(all(v for k, v in r.items() if k.startswith("check_")) for r in rows)
                and consistency["check_c_same_facts_everywhere"]}
    (args.out_dir / "reports" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({**manifest, **{k: v for k, v in consistency.items() if k != "roots_with_different_facts"}}))


if __name__ == "__main__":
    main()
