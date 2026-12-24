from reader.jsonl_reader import JSONReader


reader = JSONReader()
for event in reader.read():
    print(event)