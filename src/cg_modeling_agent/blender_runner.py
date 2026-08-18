from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


class BlenderNotFoundError(RuntimeError):
    pass


def find_blender(explicit_path: str | None = None) -> str:
    if explicit_path:
        return explicit_path

    path = shutil.which("blender")
    if path:
        return path

    macos_path = "/Applications/Blender.app/Contents/MacOS/Blender"
    if Path(macos_path).exists():
        return macos_path

    raise BlenderNotFoundError(
        "Blender executable was not found. Install Blender or pass --blender /path/to/blender."
    )


def run_blender_script(script_path: Path, blender_path: str | None = None) -> subprocess.CompletedProcess[str]:
    executable = find_blender(blender_path)
    return subprocess.run(
        [executable, "--background", "--python", str(script_path)],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
