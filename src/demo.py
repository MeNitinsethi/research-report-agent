"""Demo: build a report on a sample topic and print it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_agent import build_report, coverage  # noqa: E402

if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) or "machine learning in healthcare"
    print(build_report(topic))
    print("Coverage:", coverage(topic))
