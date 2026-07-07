import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class KitchenGuidanceTests(unittest.TestCase):
    def test_default_kitchen_map_remembers_salt_location(self):
        import kitchen_guidance

        kitchen_map = kitchen_guidance.default_kitchen_map()

        self.assertEqual(kitchen_map["salt"]["area"], "左手边调料区")
        self.assertEqual(kitchen_map["salt"]["direction"], "left")

    def test_guidance_points_left_when_salt_not_in_view(self):
        import kitchen_guidance

        result = kitchen_guidance.guide_required_object(
            required_object="salt",
            current_objects=["pan", "spatula", "tomato"],
        )

        self.assertFalse(result["in_view"])
        self.assertEqual(result["direction"], "left")
        self.assertEqual(result["hud_text"], "盐在左边")
        self.assertEqual(result["tts_event_key"], "object.salt.left")

    def test_guidance_confirms_when_salt_is_in_view(self):
        import kitchen_guidance

        result = kitchen_guidance.guide_required_object(
            required_object="salt",
            current_objects=["salt", "soy_sauce"],
        )

        self.assertTrue(result["in_view"])
        self.assertEqual(result["hud_text"], "已找到盐")
        self.assertEqual(result["tts_event_key"], "object.salt.found")


if __name__ == "__main__":
    unittest.main()
