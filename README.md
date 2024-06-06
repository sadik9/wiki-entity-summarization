# Wiki-Entity-Summarization

This repository leverages
the [wiki-entity-summarization-preprocessor](https://github.com/msorkhpar/wiki-entity-summarization-preprocessor)
project to construct a graph based on a given set of nodes with their summaries as ground truths. The project tries to
maintain the structure of the Wikidata knowledge graph by performing random walk sampling with a depth of two, starting
from seed nodes. It then checks if the expanded graph is a single weakly connected component. If not, it finds K paths
to connect the components. The end result is a heterogeneous graph with nodes and edges of different types.
<br/>
<br/>
![A single root entity with its summary edges and other expanded edges by random walk](/Wiki-es-example.drawio.svg)

## Loading the Datasets

To load the dataset, we have introduced a toolkit that can be used to download, load, work, and evaluate 48 
Wiki-Entity-Summarization datasets. The toolkit is available as a Python package and can be installed using pip:

```bash
pip install wikes-toolkit
```

A simple example of how to use the toolkit is as follows:

```python
from wikes_toolkit import WikESToolkit, V1, WikESGraph

toolkit = WikESToolkit(save_path="./data")  # save_path is optional
G = toolkit.load_graph(
    WikESGraph,
    V1.First.SMALL_FULL,
    entity_formatter=lambda e: f"Entity({e.wikidata_label})",
    predicate_formatter=lambda p: f"Predicate({p.label})",
    triple_formatter=lambda
        t: f"({t.subject_entity.wikidata_label})-[{t.predicate.label}]-> ({t.object_entity.wikidata_label})"
)

root_nodes = G.root_entities()
nodes = G.entities()

```

Please refer to the [Wiki-Entity-Summarization-Toolkit](https://github.com/msorkhpar/wiki-entity-summarization-toolkit) 
repository for more information.

## Loading the Pre-processed Databases

As described in [wiki-entity-summarization-preprocessor](https://github.com/msorkhpar/wiki-entity-summarization-preprocessor), we have imported en-wikidata items as a graph with their summaries into a Neo4j database using Wikipedia and Wikidata XML dump files. Additionally, all the other related metadata was imported into a Postgres database. 

If you want to create your own dataset but do not want to run the pre-processor again, you can download and load the exported files from these two databases. Please refer to the release notes of the current version `1.0.0` (enwiki-2023-05-1 and wikidata-wiki-2023-05-1).
    - [PostgreSQL-1.0.0 (wiki 2023-05-01)](https://github.com/msorkhpar/wiki-entity-summarization-preprocessor/releases/tag/PostgreSQL-1.0.0)
    - [Neo4j-1.0.0 (wiki 2023-05-01)](https://github.com/msorkhpar/wiki-entity-summarization-preprocessor/releases/tag/Neo4j-1.0.0)


## Process Overview

### 1. **Building the Summary Graph**

- Create a summary graph where each seed node is expanded with its summary edges.

### 2. **Expanding the Summary Graph**

- Perform random walks starting from the seed nodes to mimic the structure of the Wikidata graph.
- Scale the number of walks based on the degree of the seed nodes.
- Add new edges to the graph from the random walk results.

### 3. **Connecting Components**

- Check if the expanded graph forms a single weakly connected component.
- If not, iteratively connect smaller components using the shortest paths until a single component is achieved.

### 4. **Adding Metadata**

- Enhance the final graph with additional metadata for each node and edge.
- Include labels, descriptions, and other relevant information from Wikidata, Wikipedia, and predicates information.

## Datasets

We have generated datasets using [A Brief History of Human Time project](https://medialab.github.io/bhht-datascape/).
These datasets contain different sets of seed nodes, categorized by various human arts and professions.

### Available Datasets

1. **[Dataset 1: Human Arts](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1-all.zip)**
    - **[1-small-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_small.zip)**:
        - [1-small](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_small_unsupervised.zip)
        - [1-small-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_small_train.zip)
        - [1-small-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_small_val.zip)
        - [1-small-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_small_test.zip)

    - **[1-medium-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_medium.zip)**:
        - [1-medium](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_medium_unsupervised.zip)
        - [1-medium-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_medium_train.zip)
        - [1-medium-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_medium_val.zip)
        - [1-medium-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_medium_test.zip)

    - **[1-large-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_large.zip)**:
        - [1-large](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_large_unsupervised.zip)
        - [1-large-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_large_train.zip)
        - [1-large-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_large_val.zip)
        - [1-large-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/1_large_test.zip)

2. **[Dataset 2: Cinema](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2-all.zip)**
    - **[2-small-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_small.zip)**:
        - [2-small](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_small_unsupervised.zip)
        - [2-small-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_small_train.zip)
        - [2-small-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_small_val.zip)
        - [2-small-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_small_test.zip)

    - **[2-medium-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_medium.zip)**:
        - [2-medium](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_medium_unsupervised.zip)
        - [2-medium-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_medium_train.zip)
        - [2-medium-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_medium_val.zip)
        - [2-medium-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_medium_test.zip)

    - **[2-large-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_large.zip)**:
        - [2-large](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_large_unsupervised.zip)
        - [2-large-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_large_train.zip)
        - [2-large-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_large_val.zip)
        - [2-large-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/2_large_test.zip)

3. **[Dataset 3: Top Categories (unfiltered)](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3-all.zip)**
    - **[3-small-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_small.zip)**:
        - [3-small](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_small_unsupervised.zip)
        - [3-small-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_small_train.zip)
        - [3-small-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_small_val.zip)
        - [3-small-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_small_test.zip)

    - **[3-medium-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_medium.zip)**:
        - [3-medium](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_medium_unsupervised.zip)
        - [3-medium-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_medium_train.zip)
        - [3-medium-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_medium_val.zip)
        - [3-medium-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_medium_test.zip)

    - **[3-large-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_large.zip)**:
        - [3-large](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_large_unsupervised.zip)
        - [3-large-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_large_train.zip)
        - [3-large-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_large_val.zip)
        - [3-large-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/3_large_test.zip)

4. **[Dataset 4: Top Categories (filtered by women)](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4-all.zip)**
    - **[4-small-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_small.zip)**:
        - [4-small](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_small_unsupervised.zip)
        - [4-small-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_small_train.zip)
        - [4-small-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_small_val.zip)
        - [4-small-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_small_test.zip)

    - **[4-medium-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_medium.zip)**:
        - [4-medium](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_medium_unsupervised.zip)
        - [4-medium-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_medium_train.zip)
        - [4-medium-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_medium_val.zip)
        - [4-medium-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_medium_test.zip)

    - **[4-large-all](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_large.zip)**:
        - [4-large](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_large_unsupervised.zip)
        - [4-large-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_large_train.zip)
        - [4-large-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_large_val.zip)
        - [4-large-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/4_large_test.zip)

**[Download All in One](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/1.0.4/all.zip)**

### Dataset Details

| dataset        | #roots | #smmaries | #nodes | #edges | #labels | roots category distribution                                                                                                                                  | Running Time(sec) |
|----------------|--------|-----------|--------|--------|---------|--------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------|
| 1_small        | 494    | 10416     | 85346  | 136950 | 547     | actor=150<br/> composer=35<br/> film=41<br/> novelist=24<br/> painter=59<br/> poet=39<br/> screenwriter=17<br/> singer=72<br/> writer=57                     | 91.934            |
| 1_small_train  | 346    | 7234      | 61885  | 96497  | 508     | actor=105<br/> composer=24<br/> film=29<br/> novelist=17<br/> painter=42<br/> poet=27<br/> screenwriter=12<br/> singer=50<br/> writer=40                     | 66.023            |
| 1_small_val    | 74     | 1572      | 14763  | 20795  | 340     | actor=23<br/> composer=5<br/> film=6<br/> novelist=4<br/> painter=9<br/> poet=6<br/> screenwriter=2<br/> singer=11<br/> writer=8                             | 14.364            |
| 1_small_test   | 74     | 1626      | 15861  | 22029  | 350     | actor=22<br/> composer=6<br/> film=6<br/> novelist=3<br/> painter=8<br/> poet=6<br/> screenwriter=3<br/> singer=11<br/> writer=9                             | 14.6              |
| 1_medium       | 494    | 10416     | 128061 | 220263 | 604     | actor=150<br/> composer=35<br/> film=41<br/> novelist=24<br/> painter=59<br/> poet=39<br/> screenwriter=17<br/> singer=72<br/> writer=57                     | 155.368           |
| 1_medium_train | 346    | 7234      | 93251  | 155667 | 566     | actor=105<br/> composer=24<br/> film=29<br/> novelist=17<br/> painter=42<br/> poet=27<br/> screenwriter=12<br/> singer=50<br/> writer=40                     | 111.636           |
| 1_medium_val   | 74     | 1572      | 22214  | 33547  | 375     | actor=23<br/> composer=5<br/> film=6<br/> novelist=4<br/> painter=9<br/> poet=6<br/> screenwriter=2<br/> singer=11<br/> writer=8                             | 22.957            |
| 1_medium_test  | 74     | 1626      | 24130  | 35980  | 394     | actor=22<br/> composer=6<br/> film=6<br/> novelist=3<br/> painter=8<br/> poet=6<br/> screenwriter=3<br/> singer=11<br/> writer=9                             | 26.187            |
| 1_large        | 494    | 10416     | 239491 | 466905 | 703     | actor=150<br/> composer=35<br/> film=41<br/> novelist=24<br/> painter=59<br/> poet=39<br/> screenwriter=17<br/> singer=72<br/> writer=57                     | 353.113           |
| 1_large_train  | 346    | 7234      | 176057 | 332279 | 661     | actor=105<br/> composer=24<br/> film=29<br/> novelist=17<br/> painter=42<br/> poet=27<br/> screenwriter=12<br/> singer=50<br/> writer=40                     | 244.544           |
| 1_large_val    | 74     | 1572      | 42745  | 71734  | 446     | actor=23<br/> composer=5<br/> film=6<br/> novelist=4<br/> painter=9<br/> poet=6<br/> screenwriter=2<br/> singer=11<br/> writer=8                             | 57.263            |
| 1_large_test   | 74     | 1626      | 46890  | 77931  | 493     | actor=22<br/> composer=6<br/> film=6<br/> novelist=3<br/> painter=8<br/> poet=6<br/> screenwriter=3<br/> singer=11<br/> writer=9                             | 60.466            |
| 2_small        | 493    | 11750     | 70753  | 126915 | 469     | actor=405<br/> film=88                                                                                                                                       | 118.014           |
| 2_small_train  | 345    | 8374      | 52712  | 89306  | 437     | actor=284<br/> film=61                                                                                                                                       | 84.364            |
| 2_small_val    | 73     | 1650      | 13362  | 19280  | 305     | actor=59<br/> film=14                                                                                                                                        | 18.651            |
| 2_small_test   | 75     | 1744      | 14777  | 21567  | 313     | actor=62<br/> film=13                                                                                                                                        | 19.851            |
| 2_medium       | 493    | 11750     | 101529 | 196061 | 541     | actor=405<br/> film=88                                                                                                                                       | 196.413           |
| 2_medium_train | 345    | 8374      | 75900  | 138897 | 491     | actor=284<br/> film=61                                                                                                                                       | 142.091           |
| 2_medium_val   | 73     | 1650      | 19674  | 30152  | 344     | actor=59<br/> film=14                                                                                                                                        | 31.722            |
| 2_medium_test  | 75     | 1744      | 22102  | 34499  | 342     | actor=62<br/> film=13                                                                                                                                        | 33.674            |
| 2_large        | 493    | 11750     | 185098 | 397546 | 614     | actor=405<br/> film=88                                                                                                                                       | 475.679           |
| 2_large_train  | 345    | 8374      | 139598 | 284417 | 575     | actor=284<br/> film=61                                                                                                                                       | 333.148           |
| 2_large_val    | 73     | 1650      | 37352  | 63744  | 412     | actor=59<br/> film=14                                                                                                                                        | 68.62             |
| 2_large_test   | 75     | 1744      | 43238  | 74205  | 426     | actor=62<br/> film=13                                                                                                                                        | 87.07             |
| 3_small        | 493    | 9853      | 79825  | 125912 | 616     | actor=58<br/> football=156<br/> journalist=14<br/> lawyer=16<br/> painter=23<br/> player=25<br/> politician=125<br/> singer=27<br/> sport=21<br/> writer=28  | 126.119           |
| 3_small_train  | 345    | 6832      | 57529  | 87768  | 575     | actor=41<br/> football=109<br/> journalist=10<br/> lawyer=11<br/> painter=16<br/> player=17<br/> politician=87<br/> singer=19<br/> sport=15<br/> writer=20   | 89.874            |
| 3_small_val    | 74     | 1548      | 15769  | 21351  | 405     | actor=9<br/> football=23<br/> journalist=2<br/> lawyer=3<br/> painter=3<br/> player=4<br/> politician=19<br/> singer=4<br/> sport=3<br/> writer=4            | 21.021            |
| 3_small_test   | 74     | 1484      | 15657  | 21145  | 384     | actor=8<br/> football=24<br/> journalist=2<br/> lawyer=2<br/> painter=4<br/> player=4<br/> politician=19<br/> singer=4<br/> sport=3<br/> writer=4            | 21.743            |
| 3_medium       | 493    | 9853      | 119305 | 198663 | 670     | actor=58<br/> football=156<br/> journalist=14<br/> lawyer=16<br/> painter=23<br/> player=25<br/> politician=125<br/> singer=27<br/> sport=21<br/> writer=28  | 208.157           |
| 3_medium_train | 345    | 6832      | 86434  | 138676 | 633     | actor=41<br/> football=109<br/> journalist=10<br/> lawyer=11<br/> painter=16<br/> player=17<br/> politician=87<br/> singer=19<br/> sport=15<br/> writer=20   | 141.563           |
| 3_medium_val   | 74     | 1548      | 24230  | 34636  | 463     | actor=9<br/> football=23<br/> journalist=2<br/> lawyer=3<br/> painter=3<br/> player=4<br/> politician=19<br/> singer=4<br/> sport=3<br/> writer=4            | 36.045            |
| 3_medium_test  | 74     | 1484      | 24117  | 34157  | 462     | actor=8<br/> football=24<br/> journalist=2<br/> lawyer=2<br/> painter=4<br/> player=4<br/> politician=19<br/> singer=4<br/> sport=3<br/> writer=4            | 36.967            |
| 3_large        | 493    | 9853      | 230442 | 412766 | 769     | actor=58<br/> football=156<br/> journalist=14<br/> lawyer=16<br/> painter=23<br/> player=25<br/> politician=125<br/> singer=27<br/> sport=21<br/> writer=28  | 489.409           |
| 3_large_train  | 345    | 6832      | 166685 | 290069 | 725     | actor=41<br/> football=109<br/> journalist=10<br/> lawyer=11<br/> painter=16<br/> player=17<br/> politician=87<br/> singer=19<br/> sport=15<br/> writer=20   | 334.864           |
| 3_large_val    | 74     | 1548      | 48205  | 74387  | 549     | actor=9<br/> football=23<br/> journalist=2<br/> lawyer=3<br/> painter=3<br/> player=4<br/> politician=19<br/> singer=4<br/> sport=3<br/> writer=4            | 84.089            |
| 3_large_test   | 74     | 1484      | 47981  | 72845  | 546     | actor=8<br/> football=24<br/> journalist=2<br/> lawyer=2<br/> painter=4<br/> player=4<br/> politician=19<br/> singer=4<br/> sport=3<br/> writer=4            | 92.545            |
| 4_small        | 468    | 8338      | 79926  | 123193 | 571     | actor=141<br/> athletic=25<br/> football=24<br/> journalist=16<br/> painter=16<br/> player=32<br/> politician=81<br/> singer=69<br/> sport=18<br/> writer=46 | 177.63            |
| 4_small_train  | 330    | 5587      | 58329  | 87492  | 521     | actor=98<br/> athletic=18<br/> football=17<br/> journalist=9<br/> painter=13<br/> player=22<br/> politician=57<br/> singer=48<br/> sport=14<br/> writer=34   | 127.614           |
| 4_small_val    | 68     | 1367      | 14148  | 19360  | 344     | actor=21<br/> athletic=4<br/> football=3<br/> journalist=4<br/> painter=1<br/> player=5<br/> politician=13<br/> singer=11<br/> sport=1<br/> writer=5         | 29.081            |
| 4_small_test   | 70     | 1387      | 13642  | 18567  | 360     | actor=22<br/> athletic=3<br/> football=4<br/> journalist=3<br/> painter=2<br/> player=5<br/> politician=11<br/> singer=10<br/> sport=3<br/> writer=7         | 27.466            |
| 4_medium       | 468    | 8338      | 122728 | 196838 | 631     | actor=141<br/> athletic=25<br/> football=24<br/> journalist=16<br/> painter=16<br/> player=32<br/> politician=81<br/> singer=69<br/> sport=18<br/> writer=46 | 301.718           |
| 4_medium_train | 330    | 5587      | 89922  | 140505 | 600     | actor=98<br/> athletic=18<br/> football=17<br/> journalist=9<br/> painter=13<br/> player=22<br/> politician=57<br/> singer=48<br/> sport=14<br/> writer=34   | 217.699           |
| 4_medium_val   | 68     | 1367      | 21978  | 31230  | 409     | actor=21<br/> athletic=4<br/> football=3<br/> journalist=4<br/> painter=1<br/> player=5<br/> politician=13<br/> singer=11<br/> sport=1<br/> writer=5         | 46.793            |
| 4_medium_test  | 70     | 1387      | 21305  | 29919  | 394     | actor=22<br/> athletic=3<br/> football=4<br/> journalist=3<br/> painter=2<br/> player=5<br/> politician=11<br/> singer=10<br/> sport=3<br/> writer=7         | 46.317            |
| 4_large        | 468    | 8338      | 248012 | 413895 | 722     | actor=141<br/> athletic=25<br/> football=24<br/> journalist=16<br/> painter=16<br/> player=32<br/> politician=81<br/> singer=69<br/> sport=18<br/> writer=46 | 768.99            |
| 4_large_train  | 330    | 5587      | 183710 | 297686 | 676     | actor=98<br/> athletic=18<br/> football=17<br/> journalist=9<br/> painter=13<br/> player=22<br/> politician=57<br/> singer=48<br/> sport=14<br/> writer=34   | 544.893           |
| 4_large_val    | 68     | 1367      | 46018  | 67193  | 492     | actor=21<br/> athletic=4<br/> football=3<br/> journalist=4<br/> painter=1<br/> player=5<br/> politician=13<br/> singer=11<br/> sport=1<br/> writer=5         | 116.758           |
| 4_large_test   | 70     | 1387      | 44193  | 63563  | 472     | actor=22<br/> athletic=3<br/> football=4<br/> journalist=3<br/> painter=2<br/> player=5<br/> politician=11<br/> singer=10<br/> sport=3<br/> writer=7         | 118.524           |

**Keep in mind that by providing a new set of seed nodes, you can generate the output for your own dataset.**

### Dataset Parameters

| Parameter                     | Value |
|-------------------------------|-------|
| Min valid summary edges       | 5     |
| Random walk depth length      | 3     |
| Min random walk number-small  | 100   |
| Min random walk number-medium | 150   |
| Min random walk number-large  | 300   |
| Max random walk number-small  | 300   |
| Max random walk number-medium | 600   |
| Max random walk number-large  | 1800  |
| Bridges number                | 5     |

## Graph structure

In the following you can see a sample of the graph format (we highly recommend using our toolkit to load the datasets):

```python
import pickle
import networkx as nx

with open('2.pkl', 'rb') as f:
    G: nx.MultiDiGraph = pickle.load(f)

node_iter = iter(G.nodes(data=True))
outedge_iter = iter(G.out_edges(data=True))
inedge_iter = iter(G.in_edges(data=True))

print(next(node_iter))
"""
('Q43416', data = {
    'is_root': True,
    'category': 'actor',
    'wikidata_label': 'Keanu Reeves',
    'wikidata_desc': 'Canadian actor (born 1964)',
    'wikipedia_title': 'Keanu_Reeves',
    'wikipedia_id': 16603
})
"""

print(next(node_iter))
"""
('Q3820', data = {
    'wikidata_label': 'Beirut',
    'wikidata_desc': 'capital and largest city of Lebanon',
    'wikipedia_title': 'Beirut',
    'wikipedia_id': 37428
})
"""

print(next(node_iter))
"""
('Q639669', data = {
    'wikidata_label': 'musician',
    'wikidata_desc': 'person who composes, conducts or performs music',
    'wikipedia_title': 'Musician',
    'wikipedia_id': 38284
})
"""

print(next(node_iter))
"""
('Q219150', data = {
    'wikidata_label': 'Constantine',
    'wikidata_desc': '2005 film directed by Francis Lawrence',
    'wikipedia_title': 'Constantine_(film)',
    'wikipedia_id': 1210303
})
"""

print(next(outedge_iter))
"""
('Q43416', 'Q3820', data = {
    'predicate': 'P19',
    'summary_for': 'Q43416',
    'predicate_label': 'place of birth',
    'predicate_desc': 'location where the subject was born',
 })  
"""

print(next(outedge_iter))
"""
('Q43416', 'Q639669', data = {
    'predicate': 'P106',
    'predicate_label': 'occupation',
    'predicate_desc': 'occupation of a person; see also "field of work" (Property:P101), "position held" (Property:P39)',
 }) 
"""

print(next(inedge_iter))
"""
('Q219150', 'Q43416', data = {
    'predicate': 'P161',
    'summary_for': 'Q43416',
    'predicate_label': 'cast member',
    'predicate_desc': 'actor in the subject production [use "character role" (P453) and/or "name of the character role" (P4633) as qualifiers] [use "voice actor" (P725) for voice-only role]',
 })  
"""
```

## Output File formats

In this dataset we have tried to provide the output in different formats to make it easier for the users to use them in
their projects.
We suggest using [NewtorkX](https://networkx.org/) library to load the graph object and use it in your project if you
use Python programming
language. In case you want to load the graph in other programming languages, you can use
our [GraphML](http://graphml.graphdrawing.org/) format.

## SQLite Meta db files

Metadata info including labels, descriptions, titles, and predicates.

- `root_entities` table:

| column name       | description                                   |
|-------------------|-----------------------------------------------|
| qid               | Wikidata id                                   |
| wikipedia_id      | Wikipedia id (nullable)                       |
| wikipedia_title   | Wikipedia title (nullable)                    |
| wikidata_label    | Wikidata label info (nullable)                |
| wikidata_desc     | Wikidata description info (nullable)          |
| category          | Root category                                 |
| summaries_counter | Number of summaries for the entity            |
| degree            | Degree of the node in Wikidata original graph |

- `entities` table:

| column name     | description                          |
|-----------------|--------------------------------------|
| qid             | Wikidata id                          |
| wikipedia_id    | Wikipedia id (nullable)              |
| wikipedia_title | Wikipedia title (nullable)           |
| wikidata_label  | Wikidata label info (nullable)       |
| wikidata_desc   | Wikidata description info (nullable) |

- `predicates` table:

| column name    | description                    | 
|----------------|--------------------------------|
| property_id    | Wikidata predicate id          |
| property_label | Wikidata predicate label       |
| description    | Wikidata predicate description |

## Usage

To get started with this project, first fork this project, then clone your repository and install the necessary
dependencies using Poetry.

```bash
git clone https://github.com/yourusername/wiki-entity-summarization.git
cd wiki-entity-summarization
curl -sSL https://install.python-poetry.org | python3 -
poetry config virtualenvs.in-project true
poetry install
poetry shell

# You can set the parameters via .env file instead of providing command line arguments.
cp .env_sample .env

python3 main.py [-h] [--min_valid_summary_edges MIN_VALID_SUMMARY_EDGES] 
                [--random_walk_depth_len RANDOM_WALK_DEPTH_LEN] [--bridges_number BRIDGES_NUMBER] 
                [--max_threads MAX_THREADS] [--output_path OUTPUT_PATH] [--db_name DB_NAME] [--db_user DB_USER] 
                [--db_password DB_PASSWORD] [--db_host DB_HOST] [--db_port DB_PORT] [--neo4j_user NEO4J_USER] 
                [--neo4j_password NEO4J_PASSWORD] [--neo4j_host NEO4J_HOST] [--neo4j_port NEO4J_PORT]
                [dataset_name] [min_random_walk_number] [max_random_walk_number] [seed_node_ids] [categories]
                
        options:
                -h, --help                Show this help message and exit
                --min_valid_summary_edges Minimum number of valid summaries for a seed ndoe
                --random_walk_depth_len   Depth length of random walks (number of nodes in each ramdom walk)
                --bridges_number          Number of connecting path bridges between components
                --max_threads             Maximum number of threads
                --output_path             Path to save output data
                --db_name                 Database name
                --db_user                 Database user
                --db_password             Database password
                --db_host                 Database host
                --db_port                 Database port
                --neo4j_user              Neo4j user
                --neo4j_password          Neo4j password
                --neo4j_host              Neo4j host
                --neo4j_port              Neo4j port

        positional arguments:
                dataset_name              The name of the dataset to process (required)
                min_random_walk_number    Minimum number of random walks for each seed node (required)
                max_random_walk_number    Maximum number of random walks for each seed node (required)
                seed_node_ids             Seed node ids in comma separated format (required)
                categories                Seed node categories in comma separated format (optional)

```

To re-construct our pre-generated datasets, you can use the following command:

```bash 
python3 human_history_dataset.py
```

**This project uses our [pre-processor project](https://github.com/msorkhpar/wiki-entity-summarization-preprocessor)
databases. Make sure you have loaded the data and run the databases properly.**

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

In the following, you can check other licenses that we used as external services, libraries, or software:
1. Wikipedia:
  - https://www.gnu.org/licenses/fdl-1.3.html
  - https://creativecommons.org/licenses/by-sa/3.0/
  - https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use
2. Wikidata:
  - https://creativecommons.org/publicdomain/zero/1.0/
  - https://creativecommons.org/licenses/by-sa/3.0/
3. Python:
  - https://docs.python.org/3/license.html#psf-license
  - https://docs.python.org/3/license.html#bsd0
  - https://docs.python.org/3/license.html#otherlicenses
4. DistilBERT:
  - https://github.com/RayWilliam46/FineTune-DistilBERT/blob/main/LICENSE
5. Networkx:
  - https://github.com/networkx/nx-guides/blob/main/LICENSE
6. Postgres:
  - https://opensource.org/license/postgresql
7. Neo4j:
  - https://www.gnu.org/licenses/quick-guide-gplv3.html
8. Docker:
  - https://github.com/moby/moby/blob/master/LICENSE
9. PyTorch:
  - https://github.com/intel/torch/blob/master/LICENSE.md
10. Scikit-learn:
  - https://github.com/scikit-learn/scikit-learn/blob/main/COPYING
11. Pandas:
  - https://github.com/pandas-dev/pandas/blob/main/LICENSE
12. Numpy:
  - https://numpy.org/doc/stable/license.html
13. Java-open:
  - https://github.com/openjdk/jdk21/blob/master/LICENSE
14. Spring framework
  - https://github.com/spring-projects/spring-boot/blob/main/LICENSE.txt
15. Other libraries:
  - https://github.com/tatuylonen/wikitextprocessor/blob/main/LICENSE
  - https://github.com/aaronsw/html2text/blob/master/COPYING
  - https://github.com/earwig/mwparserfromhell/blob/main/LICENSE
  - https://github.com/more-itertools/more-itertools/blob/master/LICENSE
  - https://github.com/siznax/wptools/blob/master/LICENSE
  - https://github.com/tqdm/tqdm/blob/master/LICENCE
