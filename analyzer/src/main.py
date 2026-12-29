from detection.detector import SuspiciousActivityDetector
from reader.jsonl_reader import JSONReader
from pipeline.pipeline import EventPipeline


reader = JSONReader()
pipeline = EventPipeline(reader.read())
detector = SuspiciousActivityDetector()
for event in pipeline.transform():
    result = detector.detect(event)
    if result:
        print(result)

