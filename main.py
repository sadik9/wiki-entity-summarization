from commons.wiki_entity import WikiEntity
from commons.wiki_mapping import WikiMapping
from graph_generator.config import Config

if __name__ == '__main__':
    config = Config()
    print(WikiEntity(WikiMapping(wikidata_id='Q76')).get_detailed_summaries())
