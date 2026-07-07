import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class BacklogApiTests(unittest.TestCase):
    def test_features_endpoint_lists_kitchen_map_first(self):
        import server

        client = server.app.test_client()
        res = client.get("/api/v1/backlog/features")
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["features"][0]["id"], "kitchen_map")

    def test_step_status_endpoint_returns_salt_guidance(self):
        import server

        client = server.app.test_client()
        res = client.post(
            "/api/v1/backlog/step_status",
            json={
                "recipe_step": "加盐调味",
                "current_objects": ["pan", "tomato", "spatula"],
                "elapsed_seconds": 70,
            },
        )
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["result"]["current_status"], "需要找盐")
        self.assertEqual(data["result"]["tts_event_key"], "object.salt.left")

    def test_safety_endpoint_returns_burn_risk(self):
        import server

        client = server.app.test_client()
        res = client.post(
            "/api/v1/backlog/safety_check",
            json={
                "step_name": "炒番茄",
                "elapsed_seconds": 130,
                "visual_signals": ["颜色变深", "锅底发干"],
            },
        )
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["result"]["level"], "safety")
        self.assertEqual(data["result"]["tts_event_key"], "safety.burn_risk")


if __name__ == "__main__":
    unittest.main()
