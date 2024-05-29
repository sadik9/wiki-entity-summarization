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

1. **Dataset 1: Human Arts**
    - **Unsupervised**:
      [1-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_unsupervised.zip)
    - **Train**:
      [1-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_train.zip)
    - **Validation**:
      [1-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_val.zip)
    - **Test**:
      [1-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/1_test.zip)

2. **Dataset 2: Cinema**
    - **Unsupervised**:
      [2-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_unsupervised.zip)
    - **Train**:
      [2-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_train.zip)
    - **Validation**:
      [2-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_val.zip)
    - **Test**:
      [2-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/2_test.zip)

3. **Dataset 3: Top Categories (Unfiltered)**
    - **Unsupervised**:
      [3-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_unsupervised.zip)
    - **Train**:
      [3-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_train.zip)
    - **Validation**:
      [3-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_val.zip)
    - **Test**:
      [3-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/3_test.zip)

4. **Dataset 4: Top Categories (Filtered by women)**
    - **Unsupervised**:
      [4-unsupervised](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_unsupervised.zip)
    - **Train**:
      [4-train](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_train.zip)
    - **Validation**:
      [4-val](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_val.zip)
    - **Test**:
      [4-test](https://github.com/msorkhpar/wiki-entity-summarization/releases/download/v0.1-alpha/4_test.zip)

### Dataset Details

| dataset        | #roots | #summary_edges | #nodes | #edges | roots category distribution                                                                                                                                  |
|----------------|--------|----------------|--------|--------|--------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1-unsupervised | 494    | 10416          | 149888 | 266606 | actor=150<br/> composer=35<br/> film=41<br/> novelist=24<br/> painter=59<br/> poet=39<br/> screenwriter=17<br/> singer=72<br/> writer=57                     |
| 1-train        | 346    | 7234           | 109773 | 189027 | actor=105<br/> composer=24<br/> film=29<br/> novelist=17<br/> painter=42<br/> poet=27<br/>screenwriter=12<br/> singer=50<br/> writer=40                      |
| 1-val          | 74     | 1572           | 26325  | 40680  | actor=23<br/> composer=5<br/> film=6<br/> novelist=4<br/> painter=9<br/> poet=6<br/> screenwriter=2<br/>singer=11<br/> writer=8                              | 
| 1-test         | 74     | 1626           | 28897  | 44234  | actor=22<br/> composer=6<br/> film=6<br/> novelist=3<br/> painter=8<br/> poet=6<br/> screenwriter=3<br/>singer=11<br/> writer=9                              |
| 2-unsupervised | 493    | 11750          | 117261 | 232966 | actor=405<br/> film=88                                                                                                                                       |
| 2-train        | 345    | 8374           | 88016  | 165344 | actor=284<br/> film=61                                                                                                                                       |
| 2-val          | 73     | 1650           | 22897  | 36194  | actor=59<br/> film=14                                                                                                                                        |
| 2-test         | 75     | 1744           | 26345  | 42154  | actor=62<br/> film=13                                                                                                                                        |
| 3-unsupervised | 493    | 9853           | 140555 | 239318 | actor=58<br/> football=156<br/> journalist=14<br/> lawyer=16<br/> painter=23<br/> player=25<br/> politician=125<br/> singer=27<br/> sport=21<br/> writer=28  |
| 3-train        | 345    | 6832           | 101137 | 166722 | actor=41<br/> football=109<br/> journalist=10<br/> lawyer=11<br/> painter=16<br/>player=17<br/> politician=87<br/> singer=19<br/> sport=15<br/> writer=20    |
| 3-val          | 74     | 1548           | 28943  | 42556  | actor=9<br/> football=23<br/> journalist=2<br/> lawyer=3<br/> painter=3<br/> player=4<br/>politician=19<br/> singer=4<br/> sport=3<br/> writer=4             |
| 3-test         | 74     | 1484           | 28998  | 42081  | actor=8<br/> football=24<br/> journalist=2<br/> lawyer=2<br/> painter=4<br/> player=4<br/>politician=19<br/> singer=4<br/> sport=3<br/> writer=4             |
| 4-unsupervised | 468    | 8338           | 147256 | 240895 | actor=141<br/> athletic=25<br/> football=24<br/> journalist=16<br/> painter=16<br/> player=32<br/> politician=81<br/> singer=69<br/> sport=18<br/> writer=46 |
| 4-train        | 330    | 5587           | 108219 | 172160 | actor=98<br/> athletic=18<br/> football=17<br/> journalist=9<br/> painter=13<br/>player=22<br/> politician=57<br/> singer=48<br/> sport=14<br/> writer=34    |
| 4-val          | 68     | 1367           | 26879  | 38817  | actor=21<br/> athletic=4<br/> football=3<br/> journalist=4<br/> painter=1<br/> player=5<br/>politician=13<br/> singer=11<br/> sport=1<br/> writer=5          |
| 4-test         | 70     | 1387           | 25860  | 36745  | actor=22<br/> athletic=3<br/> football=4<br/> journalist=3<br/> painter=2<br/> player=5<br/>politician=11<br/> singer=10<br/> sport=3<br/> writer=7          |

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

In the following you can see a sample of the graph format:

```python
import pickle
import networkx as nx

with open('2.pkl', 'rb') as f:
    G: nx.MultiDiGraph = pickle.load(f)
node_iter = iter(G.nodes(data=True))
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
edge_iter = iter(G.edges(data=True))
print(next(edge_iter))
"""
('Q43416', 'Q3820', data = {
    'predicate': 'P19',
    'summary_for': 'Q43416',
    'predicate_label': 'place of birth',
    'predicate_desc': 'location where the subject was born',
 })  
"""

print(next(edge_iter))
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

## Installation

To get started with this project, first fork this project, then clone your repository and install the necessary
dependencies using Poetry.

```bash
git clone https://github.com/yourusername/wiki-entity-summarization.git
cd wiki-entity-summarization
curl -sSL https://install.python-poetry.org | python3 -
poetry config virtualenvs.in-project true
poetry install
poetry shell
python3 main.py [-h] [--min_valid_summary_edges MIN_VALID_SUMMARY_EDGES] 
                [--random_walk_depth_len RANDOM_WALK_DEPTH_LEN] [--bridges_number BRIDGES_NUMBER] 
                [--max_threads MAX_THREADS] [--output_path OUTPUT_PATH] [--db_name DB_NAME] [--db_user DB_USER] 
                [--db_password DB_PASSWORD] [--db_host DB_HOST] [--db_port DB_PORT] [--neo4j_user NEO4J_USER] 
                [--neo4j_password NEO4J_PASSWORD] [--neo4j_host NEO4J_HOST] [--neo4j_port NEO4J_PORT]
                [dataset_name] [min_random_walk_number] [max_random_walk_number] [seed_node_ids] [categories]
                
        positional arguments:
                dataset_name           The name of the dataset to process (required)
                min_random_walk_number Minimum number of random walks for each seed node (required)
                max_random_walk_number Maximum number of random walks for each seed node (required)
                seed_node_ids          Seed node ids in comma separated format (required)
                categories             Seed node categories in comma separated format (optional)
                
        options:
                -h, --help            show this help message and exit
                --min_valid_summary_edges  Minimum number of valid summaries for a seed ndoe
                --random_walk_depth_len Depth length of random walks (number of nodes in each ramdom walk)
                --bridges_number number of connecting path bridges between components
                --max_threads Maximum number of threads
                --output_path  Path to save output data
                --db_name      Database name
                --db_user      Database user
                --db_password Database password
                --db_host Database host
                --db_port Database port
                --neo4j_user Neo4j user
                --neo4j_password Neo4j password
                --neo4j_host Neo4j host
                --neo4j_port Neo4j port

```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
