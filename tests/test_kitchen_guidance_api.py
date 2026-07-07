import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class KitchenGuidanceApiTests(unittest.TestCase):
    def test_kitchen_map_endpoint_returns_salt_area(self):
        import server

        client = server.app.test_client()
        res = client.get("/api/v1/kitchen/map")
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["kitchen_map"]["salt"]["area"], "左手边调料区")

    def test_object_guidance_endpoint_points_to_salt_on_left(self):
        import server

        client = server.app.test_client()
        res = client.post(
            "/api/v1/kitchen/object_guidance",
            json={"required_object": "salt", "current_objects": ["pan", "spatula", "tomato"]},
        )
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        self.assertFalse(data["guidance"]["in_view"])
        self.assertEqual(data["guidance"]["hud_text"], "盐在左边")
        self.assertEqual(data["guidance"]["tts_event_key"], "object.salt.left")


if __name__ == "__main__":
    unittest.main()
