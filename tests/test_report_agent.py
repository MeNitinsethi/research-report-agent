import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from report_agent import (  # noqa: E402
    DEFAULT_CORPUS, build_report, coverage, make_outline, retrieve, tokenize,
)


class TestReportAgent(unittest.TestCase):
    def test_tokenize_removes_stopwords(self):
        self.assertEqual(tokenize("The ML in Healthcare"), ["ml", "healthcare"])

    def test_retrieve_ranks_relevant_first(self):
        results = retrieve("machine learning in healthcare", DEFAULT_CORPUS)
        self.assertTrue(results)
        self.assertIn("Healthcare", results[0][0].title)

    def test_retrieve_empty_topic_raises(self):
        with self.assertRaises(ValueError):
            retrieve("   ")

    def test_outline_has_sections(self):
        outline = make_outline("ml", retrieve("machine learning"))
        self.assertIn("Background", outline)
        self.assertGreaterEqual(len(outline), 4)

    def test_report_has_references_and_citations(self):
        report = build_report("machine learning in healthcare")
        self.assertIn("## References", report)
        self.assertIn("[1]", report)
        self.assertIn("# Research Report:", report)

    def test_report_is_deterministic(self):
        self.assertEqual(build_report("explainable ai"), build_report("explainable ai"))

    def test_unknown_topic_reports_no_sources(self):
        report = build_report("quantum chromodynamics lattice")
        self.assertIn("No matching local sources", report)

    def test_coverage_numbers(self):
        stats = coverage("machine learning")
        self.assertGreater(stats["sources_used"], 0)
        self.assertGreater(stats["report_words"], 50)


if __name__ == "__main__":
    unittest.main()
