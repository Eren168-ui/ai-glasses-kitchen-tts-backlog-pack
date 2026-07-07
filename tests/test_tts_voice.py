import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class TtsVoiceTests(unittest.TestCase):
    def test_boot_sequence_uses_school_branded_voice_copy(self):
        import tts_voice

        sequence = tts_voice.boot_sequence()

        self.assertEqual(
            [item["event_key"] for item in sequence],
            ["boot.ready", "network.ok", "agent.ready"],
        )
        self.assertEqual(sequence[0]["text"], "深圳北理莫斯科大学 AI 眼镜厨房助手已启动。")
        self.assertEqual(sequence[1]["text"], "网络连接正常，正在连接厨房智能体服务。")
        self.assertEqual(sequence[2]["text"], "厨房智能体已连接，可以开始做菜演示。")

    def test_missing_real_tts_command_returns_hardware_failure(self):
        import tts_voice

        result = tts_voice.play_tts(
            {
                "event_key": "object.salt.left",
                "text": "盐不在当前画面里，请往左手边调料区看。",
                "volume": 85,
                "force": False,
                "use_cache": True,
            },
            command_path="/definitely/missing/audio_play_example",
        )

        self.assertFalse(result["ok"])
        self.assertFalse(result["sent_to_glasses"])
        self.assertEqual(result["backend"], "ai_audio_unavailable")
        self.assertIn("audio_play_example_not_found", result["error"])

    def test_resolve_preset_rejects_unknown_key(self):
        import tts_voice

        with self.assertRaises(KeyError):
            tts_voice.resolve_preset("unknown.event")


if __name__ == "__main__":
    unittest.main()
