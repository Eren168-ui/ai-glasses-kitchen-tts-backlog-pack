import os
import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class TtsApiTests(unittest.TestCase):
    def setUp(self):
        os.environ["GLASSES_TTS_COMMAND"] = "/definitely/missing/audio_play_example"

    def test_tts_endpoint_reports_missing_real_glasses_backend(self):
        import server

        client = server.app.test_client()
        res = client.post(
            "/api/v1/glasses/tts",
            json={"event_key": "boot.ready", "device_id": "real_glasses_001"},
        )
        data = res.get_json()

        self.assertEqual(res.status_code, 503)
        self.assertFalse(data["ok"])
        self.assertFalse(data["sent_to_glasses"])
        self.assertEqual(data["event_key"], "boot.ready")
        self.assertIn("audio_play_example_not_found", data["error"])

    def test_tts_presets_endpoint_exposes_salt_left_prompt(self):
        import server

        client = server.app.test_client()
        res = client.get("/api/v1/glasses/tts/presets")
        data = res.get_json()

        self.assertEqual(res.status_code, 200)
        keys = [item["event_key"] for item in data["presets"]]
        self.assertIn("object.salt.left", keys)


if __name__ == "__main__":
    unittest.main()
