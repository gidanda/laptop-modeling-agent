from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .blender_scripts import LaptopSpec, build_laptop_scene_script


@dataclass(frozen=True)
class ArtifactPaths:
    script: Path
    render: Path
    blend: Path


@dataclass(frozen=True)
class ModelingPlan:
    title: str
    prompt: str
    steps: tuple[str, ...]

    def as_markdown(self) -> str:
        lines = [f"# {self.title}", "", f"Prompt: {self.prompt}", ""]
        lines.extend(f"{index}. {step}" for index, step in enumerate(self.steps, start=1))
        return "\n".join(lines) + "\n"


class CGModelingAgent:
    """Small deterministic agent core for Blender scene generation.

    The class intentionally avoids provider-specific LLM calls. The boundary is
    kept narrow so an LLM planner or MCP adapter can replace the deterministic
    template later without changing the CLI.
    """

    def plan_laptop_render(self, prompt: str, spec: LaptopSpec | None = None) -> ModelingPlan:
        laptop_spec = spec or LaptopSpec()
        return ModelingPlan(
            title="Floating Laptop Product Render",
            prompt=prompt,
            steps=(
                "Clear the scene and configure metric units.",
                f"Create a thin beveled {laptop_spec.body_color} base sized {laptop_spec.body_size} with a {laptop_spec.lid_tilt_degrees:g} degree display tilt.",
                f"Create display lid, black glass panel, hinge, {laptop_spec.key_color} keyboard, and trackpad.",
                "Assign metal, glass, rubber, and dark key materials.",
                f"Add area lights, a {laptop_spec.background_color} studio background, and a product-camera composition at {laptop_spec.camera_location}.",
                "Render a studio-background PNG and save the .blend file.",
            ),
        )

    def write_laptop_script(
        self,
        prompt: str,
        artifacts: ArtifactPaths,
        spec: LaptopSpec | None = None,
    ) -> ModelingPlan:
        artifacts.script.parent.mkdir(parents=True, exist_ok=True)
        artifacts.render.parent.mkdir(parents=True, exist_ok=True)
        artifacts.blend.parent.mkdir(parents=True, exist_ok=True)

        laptop_spec = spec or LaptopSpec()
        plan = self.plan_laptop_render(prompt, laptop_spec)
        script = build_laptop_scene_script(
            prompt=prompt,
            render_path=artifacts.render,
            blend_path=artifacts.blend,
            spec=laptop_spec,
        )
        artifacts.script.write_text(script, encoding="utf-8")
        return plan
