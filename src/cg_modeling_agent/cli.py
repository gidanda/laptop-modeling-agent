from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agent import ArtifactPaths, CGModelingAgent
from .blender_scripts import BACKGROUND_COLOR_PRESETS, BODY_COLOR_PRESETS, KEY_COLOR_PRESETS, LaptopSpec
from .blender_runner import BlenderNotFoundError, run_blender_script
from .planner import plan_laptop_spec


def parse_float_triplet(value: str, label: str) -> tuple[float, float, float]:
    parts = value.split(",")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError(f"Expected {label} as x,y,z.")
    try:
        return tuple(float(part.strip()) for part in parts)  # type: ignore[return-value]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{label.capitalize()} values must be numbers.") from exc


def parse_camera_location(value: str) -> tuple[float, float, float]:
    return parse_float_triplet(value, "camera location")


def parse_body_size(value: str) -> tuple[float, float, float]:
    size = parse_float_triplet(value, "body size")
    if any(dimension <= 0 for dimension in size):
        raise argparse.ArgumentTypeError("Body size values must be positive.")
    return size


def parse_resolution(value: str) -> tuple[int, int]:
    separator = "x" if "x" in value else ","
    parts = value.split(separator)
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("Expected resolution as WIDTHxHEIGHT, for example 1600x1000.")
    try:
        width, height = (int(part.strip()) for part in parts)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Resolution values must be integers.") from exc
    if width <= 0 or height <= 0:
        raise argparse.ArgumentTypeError("Resolution values must be positive.")
    return width, height


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cg-agent",
        description="Generate and optionally run Blender scenes from CG modeling prompts.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    laptop = subparsers.add_parser("laptop", help="Generate a floating laptop product-render scene.")
    laptop.add_argument("prompt", help="Natural language direction for the scene.")
    laptop.add_argument("--script-out", default="outputs/laptop_scene.py", help="Path for generated Blender Python.")
    laptop.add_argument("--render-out", default="outputs/laptop_render.png", help="Path for rendered PNG.")
    laptop.add_argument("--blend-out", default="outputs/laptop_scene.blend", help="Path for saved .blend file.")
    laptop.add_argument("--plan-out", default="outputs/plan.md", help="Path for the generated plan.")
    laptop.add_argument(
        "--auto",
        action="store_true",
        help="Infer LaptopSpec values from the prompt before applying explicit CLI overrides.",
    )
    laptop.add_argument(
        "--body-color",
        default=None,
        choices=sorted(BODY_COLOR_PRESETS),
        help="Laptop body color preset.",
    )
    laptop.add_argument(
        "--key-color",
        default=None,
        choices=sorted(KEY_COLOR_PRESETS),
        help="Keyboard color preset.",
    )
    laptop.add_argument(
        "--background-color",
        default=None,
        choices=sorted(BACKGROUND_COLOR_PRESETS),
        help="Studio background color preset.",
    )
    laptop.add_argument(
        "--body-size",
        type=parse_body_size,
        default=None,
        help="Laptop body size as width,depth,thickness.",
    )
    laptop.add_argument("--lid-angle", type=float, default=None, help="Display tilt angle in degrees.")
    laptop.add_argument(
        "--camera-location",
        type=parse_camera_location,
        default=None,
        help="Camera location as x,y,z.",
    )
    laptop.add_argument("--camera-lens", type=float, default=None, help="Camera lens length in millimeters.")
    laptop.add_argument(
        "--resolution",
        type=parse_resolution,
        default=None,
        help="Render resolution as WIDTHxHEIGHT.",
    )
    laptop.add_argument("--samples", type=int, default=None, help="Cycles sample count.")
    laptop.add_argument("--run", action="store_true", help="Run Blender in background after script generation.")
    laptop.add_argument("--blender", default=None, help="Explicit path to the Blender executable.")

    return parser


def laptop_command(args: argparse.Namespace) -> int:
    artifacts = ArtifactPaths(
        script=Path(args.script_out),
        render=Path(args.render_out),
        blend=Path(args.blend_out),
    )
    spec = plan_laptop_spec(args.prompt) if args.auto else LaptopSpec()
    spec = LaptopSpec(
        body_color=args.body_color if args.body_color is not None else spec.body_color,
        key_color=args.key_color if args.key_color is not None else spec.key_color,
        background_color=args.background_color if args.background_color is not None else spec.background_color,
        body_size=args.body_size if args.body_size is not None else spec.body_size,
        lid_tilt_degrees=args.lid_angle if args.lid_angle is not None else spec.lid_tilt_degrees,
        camera_location=args.camera_location if args.camera_location is not None else spec.camera_location,
        camera_lens_mm=args.camera_lens if args.camera_lens is not None else spec.camera_lens_mm,
        resolution=args.resolution if args.resolution is not None else spec.resolution,
        samples=args.samples if args.samples is not None else spec.samples,
    )
    agent = CGModelingAgent()
    plan = agent.write_laptop_script(args.prompt, artifacts, spec=spec)

    plan_path = Path(args.plan_out)
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path.write_text(plan.as_markdown(), encoding="utf-8")

    print(f"Wrote plan: {plan_path}")
    print(f"Wrote Blender script: {artifacts.script}")

    if not args.run:
        print("Skipped Blender run. Pass --run to render.")
        return 0

    try:
        result = run_blender_script(artifacts.script, blender_path=args.blender)
    except BlenderNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    print(result.stdout)
    if result.returncode != 0:
        print(f"Blender failed with exit code {result.returncode}", file=sys.stderr)
        return result.returncode

    print(f"Wrote render: {artifacts.render}")
    print(f"Wrote blend: {artifacts.blend}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "laptop":
        return laptop_command(args)

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
