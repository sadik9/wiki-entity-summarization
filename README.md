# Wiki-Entity-Summarization

This repository leverages
the [wiki-entity-summarization-preprocessor](https://github.com/msorkhpar/wiki-entity-summarization-preprocessor)
project to construct a graph based on a given set of nodes with their summaries as ground truths. The project maintains
the original structure of the Wikidata knowledge graph by performing random walk sampling with a depth of two, starting
from seed nodes. It then checks if the expanded graph is a single weakly connected component. If not, it finds K paths
to connect the components. The end result is a heterogeneous graph with nodes and edges of different types.

The output of this project includes a NetworkX graph object for further analysis and a SQLite database containing graph
metadata, including labels, descriptions, abstracts, titles, etc.

## Features

### Summary Graph Construction

The summary graph is constructed by:

1. Fetching the summaries of the given nodes from our preprocessed data.
2. Creating a NetworkX graph object with the seed nodes as roots and all the summary neighbors as children, with edge
   labels as predicates.

### Expanding the Summary Graph

The expanded graph is constructed by:

1. Running random walk sampling with a depth of two, starting from seed nodes.
2. Preserving the original degree distribution of the seed nodes with respect to the Wikidata knowledge graph.

### Connecting the Components

The expanded graph is checked for connectivity:

1. If the graph is not a single weakly connected component, it will find K paths to connect the components to each
   other.

### Metadata Appender

The metadata appender is a script that:

1. Fetches the metadata of the nodes in the graph and appends them to a local SQLite nodes table.
2. Fetches the used predicates in the graph and adds them to the local SQLite predicates table.

**Note**: The metadata appender does not include Wikipedia page information for the root entities to prevent potential
misuse by models.

## Usage

1. **Summary Graph Construction**
    - Run the script to fetch summaries and construct the initial summary graph.

2. **Expanding the Summary Graph**
    - Use the random walk sampling method to expand the summary graph while preserving the degree distribution.

3. **Connecting Components**
    - Check if the expanded graph forms a single weakly connected component. If not, find and add K paths to connect all
      components.

4. **Appending Metadata**
    - Run the metadata appender script to fetch and store metadata in the SQLite database.

## Unsupervised Output

We have already generated the output for 4 set of ~500 seed nodes
using [A Brief History of Human Time project](https://medialab.github.io/bhht-datascape/) dataset.

1. first dataset contains 500 seed nodes related to human arts (movie, music, literature, and painting).
2. second dataset contains 500 seed nodes related to cinema.
3. third dataset contains top 10 most categories in the original dataset regardless of the gender.
4. forth dataset contains top 10 most categories in the original dataset filtered by female.

For the detail of each set, please refer to the following table:

| # | output file | #roots    | #smmary_edges  | #nodes | #edges | roots category distribution                                                                                                                                              |
|---|-------------|-----------|----------------|--------|--------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1 | 1.pkl       | 500 roots | 5000 summaries | 1000   | 1000   | actor=150 <br/> film=41 <br/> writer=59 <br/> novelist=24 <br/> screenwriter=17 <br/> poet=40 <br/> painters=61 <br/> singer=72 <br/> composer=36                        |
| 2 | 2.pkl       | 500 roots | 5000 summaries | 1000   | 1000   | actor=411 <br/> film=89                                                                                                                                                  |
| 3 | 3.pkl       | 500 roots | 5000 summaries | 1000   | 1000   | sport=21 <br/> journalist=15 <br/>  politician=125 <br/>  football=157 <br/>  actor=58 <br/> writer=29 <br/> painter=23 <br/> singer=27 <br/> player=26 <br/> lawyer=19  |
| 4 | 4.pkl       | 499 roots | 5000 summaries | 1000   | 1000   | sport=20 <br/> journalist=23 <br/>  politician=87 <br/>  football=25 <br/>  actor=142 <br/> writer=50 <br/> painter=23 <br/> singer=69 <br/> player=32 <br/> athletic=28 |

**Keep in mind that by providing a new set of seed nodes, you can generate the output for your own dataset.**

## Supervised Output

To split the graph into train and test sets, we decided to keep the original category frequencies mentioned in the
previous table. We split the graph into 70% train, 15% validation and 15% test sets.

| #  | output file | #roots    | #smmary_edges | #nodes | #edges | roots category distribution                                                                                                                         |
|----|-------------|-----------|---------------|--------|--------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| 1  | 1-train.pkl | 350 roots | x summaries   | 0      | 0      | actor=105<br/>film=29<br/>writer=41<br/>novelist=17<br/>screenwriter=12<br/>poet=28<br/>painters=43<br/>singer=50<br/>composer=25                   |
| 2  | 1-val.pkl   | 75 roots  | x summaries   | 0      | 0      | actor=23<br/>film=6<br/>writer=9<br/>novelist=4<br/>screenwriter=2<br/>poet=6<br/>painters=9<br/>singer=11<br/>composer=5                           |
| 3  | 1-test.pkl  | 75 roots  | x summaries   | 0      | 0      | actor=22<br/>film=6<br/>writer=9<br/>novelist=3<br/>screenwriter=3<br/>poet=6<br/>painters=9<br/>singer=11<br/>composer=6                           |
| 4  | 2-train.pkl | 349 roots | x summaries   | 0      | 0      | actor=287<br/>film=62                                                                                                                               |
| 5  | 2-val.pkl   | 75 roots  | x summaries   | 0      | 0      | actor=62<br/>film=13                                                                                                                                |
| 6  | 2-test.pkl  | 76 roots  | x summaries   | 0      | 0      | actor=62<br/>film=14                                                                                                                                |
| 7  | 3-train.pkl | 349 roots | x summaries   | 0      | 0      | sport=15<br/>journalist=11<br/>politician=87<br/>football=110<br/> actor=41<br/>writer=20<br/>painter=16<br/>singer=19<br/>player=18<br/>lawyer=13  |
| 8  | 3-val.pkl   | 75 roots  | x summaries   | 0      | 0      | sport=3<br/>journalist=2<br/>politician=19<br/>football=23<br/> actor=9<br/>writer=5<br/>painter=3<br/>singer=4<br/>player=4<br/>lawyer=3           |
| 9  | 3-test.pkl  | 76 roots  | x summaries   | 0      | 0      | port=3<br/>journalist=3<br/>politician=19<br/>football=24<br/> actor=8<br/>writer=4<br/>painter=4<br/>singer=4<br/>player=4<br/>lawyer=3            |
| 10 | 4-train.pkl | 349 roots | x summaries   | 0      | 0      | sport=14<br/>journalist=16<br/>politician=61<br/>football=18<br/> actor=99<br/>writer=35<br/>painter=16<br/>singer=48<br/>player=22<br/>athletic=20 |
| 11 | 4-val.pkl   | 75 roots  | x summaries   | 0      | 0      | sport=3<br/>journalist=4<br/>politician=13<br/>football=3<br/> actor=22<br/>writer=7<br/>painter=4<br/>singer=11<br/>player=5<br/>athletic=4        |
| 12 | 4-test.pkl  | 75 roots  | x summaries   | 0      | 0      | sport=3<br/>journalist=3<br/>politician=13<br/>football=4<br/> actor=21<br/>writer=8<br/>painter=3<br/>singer=10<br/>player=5<br/>athletic=4        |

- **NetworkX Graph Object**: For further graph analysis and manipulation.

```python
import pickle
import networkx as nx

with open('1.pkl', 'rb') as f:
    G = pickle.load(f)

print(next(iter(G.nodes(data=True))))
'''
('Q43416', data = {
    'is_root': True,
    'category': 'actor',
})
'''

print(next(iter(G.edges(data=True))))
'''
('Q43416', 'Q3820', data = {
    'predicate': 'P19',
    'summary_for': 'Q43416'
 }) # replacing the ids with the labels: (Keanu Reeves) - (place of birth) -> (Beirut)  
'''
print(next(iter(G.edges(data=True))))
'''
('Q43416', 'Q639669', data = {
    'predicate': 'P106',
 }) # replacing the ids with the labels: (Keanu Reeves) - (occupation) -> (musician)  
'''
```

## SQLite Database
Metadata info including labels, descriptions, abstracts, titles, and predicates.
- **Entities Table**:
  | column name | description |
  |-------------|-------------|
  | qid | Wikidata id |
  | wikipedia_id | Wikipedia id (nullable) |
  | wikipedia_title | Wikipedia title (nullable) |
  | wikipedia_page_abstract | abstract section of wikipedia page (nullable) |
  | wikidata_label | Wikidata label info (nullable) |
  | wikidata_desc | Wikidata description info (nullable) |
- **Predicates Table**:
  | column name | description |
  |-------------|-------------|
  | predicate_id | Wikidata predicate id |
  | label | Wikidata predicate label |
  | description | Wikidata predicate description |
  
- 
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
