from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path

from cg_modeling_agent.agent import ArtifactPaths, CGModelingAgent
from cg_modeling_agent.blender_scripts import LaptopSpec
from cg_modeling_agent.cli import main, parse_body_size, parse_camera_location, parse_resolution
from cg_modeling_agent.planner import plan_laptop_spec


class GenerationTests(unittest.TestCase):
    def test_laptop_script_generation_is_valid_python(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            tmp_path = Path(directory)
            artifacts = ArtifactPaths(
                script=tmp_path / "scene.py",
                render=tmp_path / "render.png",
                blend=tmp_path / "scene.blend",
            )

            spec = LaptopSpec(
                body_color="black",
                key_color="white",
                background_color="dark",
                body_size=(3.6, 2.4, 0.18),
                lid_tilt_degrees=34.0,
                camera_location=(2.0, -4.0, 1.8),
                camera_lens_mm=55.0,
                resolution=(1200, 800),
                samples=32,
            )
            plan = CGModelingAgent().write_laptop_script("floating aluminum laptop", artifacts, spec=spec)
            script = artifacts.script.read_text(encoding="utf-8")

            ast.parse(script)
            self.assertIn("create_keyboard", script)
            self.assertIn(str(artifacts.render.resolve()), script)
            self.assertIn(str(artifacts.blend.resolve()), script)
            self.assertIn("BODY_COLOR = (0.02, 0.022, 0.024, 1.0)", script)
            self.assertIn("KEY_COLOR = (0.86, 0.86, 0.82, 1.0)", script)
            self.assertIn("BACKGROUND_COLOR = (0.08, 0.085, 0.09, 1.0)", script)
            self.assertIn("BODY_SIZE = (3.6, 2.4, 0.18)", script)
            self.assertIn("LID_ROTATION_DEGREES = -34.0", script)
            self.assertIn("CAMERA_LOCATION = (2.0, -4.0, 1.8)", script)
            self.assertIn("CAMERA_LENS_MM = 55.0", script)
            self.assertIn("RESOLUTION = (1200, 800)", script)
            self.assertIn("SAMPLES = 32", script)
            self.assertIn("Floating Laptop Product Render", plan.as_markdown())

    def test_cli_value_parsers(self) -> None:
        self.assertEqual(parse_body_size("3.6,2.4,0.18"), (3.6, 2.4, 0.18))
        self.assertEqual(parse_camera_location("1,-2.5,3"), (1.0, -2.5, 3.0))
        self.assertEqual(parse_resolution("640x480"), (640, 480))
        self.assertEqual(parse_resolution("640,480"), (640, 480))

    def test_rule_based_planner_infers_laptop_spec_from_prompt(self) -> None:
        spec = plan_laptop_spec("黒いゲーミングノートを暗い背景で白いキーにして、寄りで高品質")

        self.assertEqual(spec.body_color, "black")
        self.assertEqual(spec.key_color, "white")
        self.assertEqual(spec.background_color, "dark")
        self.assertEqual(spec.body_size, (3.6, 2.4, 0.18))
        self.assertEqual(spec.camera_location, (2.3, -3.0, 1.7))
        self.assertEqual(spec.camera_lens_mm, 65.0)
        self.assertEqual(spec.resolution, (1600, 1000))
        self.assertEqual(spec.samples, 128)

    def test_cli_auto_generates_script_from_prompt_and_allows_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            tmp_path = Path(directory)
            script_path = tmp_path / "scene.py"
            plan_path = tmp_path / "plan.md"
            render_path = tmp_path / "render.png"
            blend_path = tmp_path / "scene.blend"

            result = main(
                [
                    "laptop",
                    "黒いゲーミングノートを暗い背景で白いキーにして",
                    "--auto",
                    "--key-color",
                    "gray",
                    "--script-out",
                    str(script_path),
                    "--plan-out",
                    str(plan_path),
                    "--render-out",
                    str(render_path),
                    "--blend-out",
                    str(blend_path),
                ]
            )

            script = script_path.read_text(encoding="utf-8")
            plan = plan_path.read_text(encoding="utf-8")

            self.assertEqual(result, 0)
            self.assertIn("BODY_COLOR = (0.02, 0.022, 0.024, 1.0)", script)
            self.assertIn("KEY_COLOR = (0.24, 0.24, 0.25, 1.0)", script)
            self.assertIn("BACKGROUND_COLOR = (0.08, 0.085, 0.09, 1.0)", script)
            self.assertIn("BODY_SIZE = (3.6, 2.4, 0.18)", script)
            self.assertIn("gray keyboard", plan)


if __name__ == "__main__":
    unittest.main()
