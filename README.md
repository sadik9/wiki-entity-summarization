# Wiki-Entity-Summarization

This repository leverages
the [wiki-entity-summarization-preprocessor](https://github.com/msorkhpar/wiki-entity-summarization-preprocessor)
project to construct a graph based on a given set of nodes with their summaries as ground truths. The project tries to
maintain the structure of the Wikidata knowledge graph by performing random walk sampling with a depth of two, starting
from seed nodes. It then checks if the expanded graph is a single weakly connected component. If not, it finds K paths
to connect the components. The end result is a heterogeneous graph with nodes and edges of different types.

## Unsupervised Output

We have already generated the output for 4 set of ~500 seed nodes
using [A Brief History of Human Time project](https://medialab.github.io/bhht-datascape/) dataset.

1. first dataset contains 494 seed nodes related to human arts (movie, music, literature, and painting).
2. second dataset contains 493 seed nodes related to cinema.
3. third dataset contains 493 seed nodes of top 10 most categories in the original dataset regardless of the gender.
4. forth dataset contains 468 seed nodes of top 10 most categories in the original dataset filtered by female.

To split the graph into train and test sets, we decided to keep the original category frequencies mentioned in the
previous table. We split the graph into 70% train, 15% validation and 15% test sets.

For the detail of each set, please refer to the following table:

| dataset                                                                                                                  | #roots | #summary_edges | #nodes | #edges | roots category distribution                                                                                                                                  |
|--------------------------------------------------------------------------------------------------------------------------|--------|----------------|--------|--------|--------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [1-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_unsupervised.zip) | 494    | 10416          | 149888 | 266606 | actor=150<br/> composer=35<br/> film=41<br/> novelist=24<br/> painter=59<br/> poet=39<br/> screenwriter=17<br/> singer=72<br/> writer=57                     |
| [1-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_train.zip)               | 346    | 7234           | 109773 | 189027 | actor=105<br/> composer=24<br/> film=29<br/> novelist=17<br/> painter=42<br/> poet=27<br/>screenwriter=12<br/> singer=50<br/> writer=40                      |
| [1-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_val.zip)                   | 74     | 1572           | 26325  | 40680  | actor=23<br/> composer=5<br/> film=6<br/> novelist=4<br/> painter=9<br/> poet=6<br/> screenwriter=2<br/>singer=11<br/> writer=8                              | 
| [1-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_test.zip)                 | 74     | 1626           | 28897  | 44234  | actor=22<br/> composer=6<br/> film=6<br/> novelist=3<br/> painter=8<br/> poet=6<br/> screenwriter=3<br/>singer=11<br/> writer=9                              |
| [2-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_unsupervised.zip) | 493    | 11750          | 117261 | 232966 | actor=405<br/> film=88                                                                                                                                       |
| [2-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_train.zip)               | 345    | 8374           | 88016  | 165344 | actor=284<br/> film=61                                                                                                                                       |
| [2-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_val.zip)                   | 73     | 1650           | 22897  | 36194  | actor=59<br/> film=14                                                                                                                                        |
| [2-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_test.zip)                 | 75     | 1744           | 26345  | 42154  | actor=62<br/> film=13                                                                                                                                        |
| [3-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_unsupervised.zip) | 493    | 9853           | 140555 | 239318 | actor=58<br/> football=156<br/> journalist=14<br/> lawyer=16<br/> painter=23<br/> player=25<br/> politician=125<br/> singer=27<br/> sport=21<br/> writer=28  |
| [3-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_train.zip)               | 345    | 6832           | 101137 | 166722 | actor=41<br/> football=109<br/> journalist=10<br/> lawyer=11<br/> painter=16<br/>player=17<br/> politician=87<br/> singer=19<br/> sport=15<br/> writer=20    |
| [3-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_val.zip)                   | 74     | 1548           | 28943  | 42556  | actor=9<br/> football=23<br/> journalist=2<br/> lawyer=3<br/> painter=3<br/> player=4<br/>politician=19<br/> singer=4<br/> sport=3<br/> writer=4             |
| [3-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_test.zip)                 | 74     | 1484           | 28998  | 42081  | actor=8<br/> football=24<br/> journalist=2<br/> lawyer=2<br/> painter=4<br/> player=4<br/>politician=19<br/> singer=4<br/> sport=3<br/> writer=4             |
| [4-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_unsupervised.zip) | 468    | 8338           | 147256 | 240895 | actor=141<br/> athletic=25<br/> football=24<br/> journalist=16<br/> painter=16<br/> player=32<br/> politician=81<br/> singer=69<br/> sport=18<br/> writer=46 |
| [4-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_train.zip)               | 330    | 5587           | 108219 | 172160 | actor=98<br/> athletic=18<br/> football=17<br/> journalist=9<br/> painter=13<br/>player=22<br/> politician=57<br/> singer=48<br/> sport=14<br/> writer=34    |
| [4-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_val.zip)                   | 68     | 1367           | 26879  | 38817  | actor=21<br/> athletic=4<br/> football=3<br/> journalist=4<br/> painter=1<br/> player=5<br/>politician=13<br/> singer=11<br/> sport=1<br/> writer=5          |
| [4-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_test.zip)                 | 70     | 1387           | 25860  | 36745  | actor=22<br/> athletic=3<br/> football=4<br/> journalist=3<br/> painter=2<br/> player=5<br/>politician=11<br/> singer=10<br/> sport=3<br/> writer=7          |

**Keep in mind that by providing a new set of seed nodes, you can generate the output for your own dataset.**

## Graph structure

In the following you can see a sample of the graph format:

```python
import pickle
import networkx as nx

with open('2.pkl', 'rb') as f:
    G: nx.MultiDiGraph = pickle.load(f)

print(next(iter(G.nodes(data=True))))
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

print(next(iter(G.nodes(data=True))))
"""
('Q3820', data = {
    'wikidata_label': 'Beirut',
    'wikidata_desc': 'capital and largest city of Lebanon',
    'wikipedia_title': 'Beirut',
    'wikipedia_id': 37428
})
"""

print(next(iter(G.nodes(data=True))))
"""
('Q639669', data = {
    'wikidata_label': 'musician',
    'wikidata_desc': 'person who composes, conducts or performs music',
    'wikipedia_title': 'Musician',
    'wikipedia_id': 38284
})
"""

print(next(iter(G.edges(data=True))))
"""
('Q43416', 'Q3820', data = {
    'predicate': 'P19',
    'summary_for': 'Q43416',
    'predicate_label': 'place of birth',
    'predicate_desc': 'location where the subject was born',
 })  
"""

print(next(iter(G.edges(data=True))))
"""
('Q43416', 'Q639669', data = {
    'predicate': 'P106',
    'predicate_label': 'occupation',
    'predicate_desc': 'occupation of a person; see also "field of work" (Property:P101), "position held" (Property:P39)',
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

| column name          | description                                       |
|----------------------|---------------------------------------------------|
| qid                  | Wikidata id                                       |
| wikipedia_id         | Wikipedia id (nullable)                           |
| wikipedia_title      | Wikipedia title (nullable)                        |
| wikidata_label       | Wikidata label info (nullable)                    |
| wikidata_desc        | Wikidata description info (nullable)              |
| category             | Root category                                     |
| user_clicked_counter | Number of times the entity was visited by clients |
| summaries_counter    | Number of summaries for the entity                |
| degree               | Degree of the node in Wikidata original graph     |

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

## Installation

To get started with this project, clone the repository and install the necessary dependencies using Poetry.

```bash
git clone https://github.com/yourusername/wiki-entity-summarization.git
cd wiki-entity-summarization
poetry install
python3 main.py
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
