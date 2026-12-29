from reader.jsonl_reader import JSONReader
from pipeline.pipeline import EventPipeline


reader = JSONReader()
pipeline = EventPipeline(reader.read())
for event in pipeline.transform():
    print(event)

