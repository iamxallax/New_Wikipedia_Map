import wikipediaapi
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

def get_relations(name, wiki_wiki):
        links_raw = list(wiki_wiki.page(name).links.keys())
        links = [links_raw[i] for i in range(len(links_raw)) if not ":" in links_raw[i]] 
        return links

def main(center):
    wiki_wiki = wikipediaapi.Wikipedia(user_agent='Wikipedia Map', language='en')
    links = get_relations(center, wiki_wiki)

    schema = pa.schema([
        ('Page', pa.string()),
        ('Relations', pa.list_(pa.string()))
    ])


    with pq.ParquetWriter('wikipedia_map_stream.parquet', schema) as writer:
        buffer_data = {"Page": [], "Relations": []}
        buffer_data["Page"].append(center)
        buffer_data["Relations"].append(links)
        chunk_size = 1000
        
        #number of iterations out from center... 1 means that we onlt look at pages directly connected to center.
        for k in range(1):
            for page_name in links: 
                found_links = get_relations(page_name, wiki_wiki)

                buffer_data["Page"].append(page_name)
                buffer_data["Relations"].append(found_links)
                
                if len(buffer_data["Page"]) >= chunk_size:
                    chunk_table = pa.Table.from_pydict(buffer_data, schema=schema)
                    writer.write_table(chunk_table)
                    
                    buffer_data = {"Page": [], "Relations": []}
                    
            if buffer_data["Page"]:
                chunk_table = pa.Table.from_pydict(buffer_data, schema=schema)
                writer.write_table(chunk_table)

if __name__ == '__main__':
    main("Mammal")