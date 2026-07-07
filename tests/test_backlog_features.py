import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class BacklogFeaturesTests(unittest.TestCase):
    def test_priority_features_use_human_readable_names(self):
        import backlog_features

        features = backlog_features.priority_features()

        self.assertEqual(features[0]["id"], "kitchen_map")
        self.assertEqual(features[0]["name"], "厨房地图")
        self.assertNotIn("proxy", " ".join(item["name"].lower() for item in features))
        self.assertNotIn("adapter", " ".join(item["name"].lower() for item in features))

    def test_step_status_detects_missing_salt_for_seasoning_step(self):
        import backlog_features

        result = backlog_features.analyze_step_status(
            recipe_step="加盐调味",
            current_objects=["pan", "tomato", "spatula"],
            elapsed_seconds=70,
        )

        self.assertEqual(result["current_status"], "需要找盐")
        self.assertEqual(result["required_object"], "salt")
        self.assertEqual(result["hud_text"], "盐在左边")
        self.assertEqual(result["tts_event_key"], "object.salt.left")

    def test_safety_check_warns_when_stir_fry_takes_too_long(self):
        import backlog_features

        result = backlog_features.safety_check(
            step_name="炒番茄",
            elapsed_seconds=130,
            visual_signals=["颜色变深", "锅底发干"],
        )

        self.assertEqual(result["level"], "safety")
        self.assertEqual(result["tts_event_key"], "safety.burn_risk")
        self.assertIn("翻炒", result["tts_text"])

    def test_recovery_prompt_mentions_previous_step_and_fire_check(self):
        import backlog_features

        result = backlog_features.recover_session(
            previous_step="炒番茄",
            elapsed_seconds=50,
            heat_level="中小火",
        )

        self.assertIn("炒番茄", result["tts_text"])
        self.assertIn("炉火", result["safety_note"])


if __name__ == "__main__":
    unittest.main()
