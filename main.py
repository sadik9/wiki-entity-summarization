from commons.wiki_entity import WikiEntity
from commons.wiki_mapping import WikiMapping

target_entity = WikiEntity(WikiMapping(wikidata_id='Q43416'))
print(target_entity.wikidata_id)
for summary in target_entity.get_detailed_summaries():
    print(summary)
