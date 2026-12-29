from detection.detector import SuspiciousActivityDetector
from detection.risk_assessment import RiskAssessment
from reader.jsonl_reader import JSONReader
from pipeline.pipeline import EventPipeline
from reporting.reporter import Reporter

pipeline = EventPipeline(JSONReader().read())
detector = SuspiciousActivityDetector()
risk_assessment = RiskAssessment()
reporter = Reporter()

for event in pipeline.transform():
    reporter.record_event(event)
    detection = detector.detect(event)
    if detection is None:
        continue

    assessment = risk_assessment.assess(detection)
    reporter.record_detection(detection, assessment)

print(reporter.render())

