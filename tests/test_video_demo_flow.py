import sys
import unittest
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))


class VideoDemoFlowTests(unittest.TestCase):
    def test_video_mode_accepts_screen_video_as_valid_test_source(self):
        import video_demo_flow

        result = video_demo_flow.classify_capture_context(
            mode="screen_video_test",
            vision_note="屏幕显示番茄炒蛋第一视角视频，未展示真实厨房食材",
        )

        self.assertTrue(result["accepted"])
        self.assertEqual(result["source_type"], "screen_video")
        self.assertIn("按视频里的做菜画面判断步骤", result["model_instruction"])
        self.assertNotIn("无法确认真实环境", result["user_message"])

    def test_real_kitchen_mode_keeps_real_environment_boundary(self):
        import video_demo_flow

        result = video_demo_flow.classify_capture_context(
            mode="real_kitchen",
            vision_note="屏幕显示番茄炒蛋视频，未展示真实厨房食材",
        )

        self.assertFalse(result["accepted"])
        self.assertEqual(result["source_type"], "screen_video")
        self.assertIn("当前是真实厨房模式", result["user_message"])

    def test_button_mapping_avoids_fullscreen_web_console_dependency(self):
        import video_demo_flow

        mapping = video_demo_flow.hardware_button_mapping()

        self.assertEqual(mapping["single_press"], "capture_frame")
        self.assertEqual(mapping["double_press"], "confirm_or_next")
        self.assertEqual(mapping["long_press"], "repeat_tts")
        self.assertIn("不用在全屏视频时点网页按钮", mapping["operator_note"])

    def test_demo_script_separates_operator_console_from_glasses_controls(self):
        import video_demo_flow

        steps = video_demo_flow.video_test_runbook()

        self.assertEqual(steps[0]["actor"], "控制台")
        self.assertEqual(steps[2]["actor"], "眼镜佩戴者")
        self.assertIn("按一下眼镜触碰键", steps[2]["action"])


if __name__ == "__main__":
    unittest.main()
