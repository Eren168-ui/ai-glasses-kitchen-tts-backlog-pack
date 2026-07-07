import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class VideoDemoApiTests(unittest.TestCase):
    def test_context_endpoint_accepts_screen_video_mode(self):
        import server

        client = server.app.test_client()
        res = client.post(
            "/api/v1/video_demo/context",
            json={
                "mode": "screen_video_test",
                "vision_note": "屏幕显示番茄炒蛋第一视角视频，未展示真实厨房食材",
            },
        )
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data["result"]["accepted"])
        self.assertEqual(data["result"]["source_type"], "screen_video")

    def test_runbook_endpoint_exposes_button_contract(self):
        import server

        client = server.app.test_client()
        res = client.get("/api/v1/video_demo/runbook")
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        self.assertEqual(data["button_mapping"]["single_press"], "capture_frame")
        self.assertEqual(data["event_contract"]["capture_frame"]["payload"]["mode"], "screen_video_test")


if __name__ == "__main__":
    unittest.main()
