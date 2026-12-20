import sys
from pathlib import Path
import unittest
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from discourse_observatory.pipeline import clean_text, validate_input, detect_frames, match_events

class PipelineTests(unittest.TestCase):
    def test_clean_text_removes_urls_and_normalizes_spaces(self):
        self.assertEqual(clean_text("Climate  https://example.org  risk"), "Climate risk")

    def test_frame_detection_english(self):
        hits = detect_frames("Biodiversity loss and habitat loss threaten species", "en")
        self.assertIn("biodiversity_loss", hits)

    def test_frame_detection_german(self):
        hits = detect_frames("Die Hitzewelle und Dürre verschärfen die Klimakrise", "de")
        self.assertIn("climate_urgency", hits)

    def test_validation_deduplicates_article_ids(self):
        df = pd.DataFrame([
            {"article_id":"a","date":"2024-01-01","language":"en","title":"A","text":"text"},
            {"article_id":"a","date":"2024-01-02","language":"en","title":"B","text":"text"},
        ])
        result = validate_input(df)
        self.assertEqual(len(result), 1)

    def test_event_match_requires_date_and_keyword(self):
        articles = pd.DataFrame([{
            "article_id":"a", "date":pd.Timestamp("2021-07-15"),
            "document":"Ahr flood and heavy rain"
        }])
        events = pd.DataFrame([{
            "event_id":"E1", "event_name":"Flood", "event_date":pd.Timestamp("2021-07-14"),
            "keywords":"Ahr|flood"
        }])
        self.assertEqual(len(match_events(articles, events, 30)), 1)
        self.assertEqual(len(match_events(articles, events, 0)), 0)

if __name__ == "__main__":
    unittest.main()
