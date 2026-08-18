from __future__ import annotations

from dataclasses import replace

from .blender_scripts import LaptopSpec


def _has_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword in text for keyword in keywords)


def plan_laptop_spec(prompt: str, base: LaptopSpec | None = None) -> LaptopSpec:
    """Infer a LaptopSpec from a prompt using conservative keyword rules."""
    spec = base or LaptopSpec()
    text = prompt.casefold()

    if _has_any(text, ("black", "黒", "ブラック")):
        spec = replace(spec, body_color="black")
    elif _has_any(text, ("space gray", "space-gray", "スペースグレイ", "スペースグレー", "gray", "グレー")):
        spec = replace(spec, body_color="space-gray")
    elif _has_any(text, ("silver", "シルバー", "銀")):
        spec = replace(spec, body_color="silver")

    if _has_any(text, ("white key", "white keyboard", "白いキー", "白キーボード")):
        spec = replace(spec, key_color="white")
    elif _has_any(text, ("gray key", "gray keyboard", "グレーキー", "グレーのキー")):
        spec = replace(spec, key_color="gray")
    elif _has_any(text, ("black key", "black keyboard", "黒いキー", "黒キーボード")):
        spec = replace(spec, key_color="black")

    if _has_any(text, ("dark background", "dark studio", "暗い背景", "暗め", "ダーク")):
        spec = replace(spec, background_color="dark")
    elif _has_any(text, ("light background", "bright background", "明るい背景", "白背景")):
        spec = replace(spec, background_color="light")
    elif _has_any(text, ("warm gray", "warm-gray", "暖色", "ウォームグレー")):
        spec = replace(spec, background_color="warm-gray")

    if _has_any(text, ("gaming", "ゲーミング", "分厚い", "厚め", "powerful")):
        spec = replace(
            spec,
            body_size=(3.6, 2.4, 0.18),
            lid_tilt_degrees=34.0,
            camera_location=(2.8, -4.2, 2.0),
            camera_lens_mm=55.0,
        )
    elif _has_any(text, ("thin", "slim", "薄い", "薄型", "macbook")):
        spec = replace(
            spec,
            body_size=(3.2, 2.05, 0.09),
            lid_tilt_degrees=28.0,
            camera_location=(3.4, -3.6, 2.0),
            camera_lens_mm=45.0,
        )
    elif _has_any(text, ("wide", "large", "大きい", "大型", "ワイド")):
        spec = replace(spec, body_size=(3.7, 2.45, 0.14))

    if _has_any(text, ("close up", "close-up", "寄り", "アップ")):
        spec = replace(spec, camera_location=(2.3, -3.0, 1.7), camera_lens_mm=65.0)
    elif _has_any(text, ("low angle", "ローアングル", "低いカメラ")):
        spec = replace(spec, camera_location=(3.0, -4.0, 1.25), camera_lens_mm=50.0)
    elif _has_any(text, ("front", "正面")):
        spec = replace(spec, camera_location=(0.0, -4.2, 1.85), camera_lens_mm=50.0)

    if _has_any(text, ("quick", "draft", "速く", "低品質")):
        spec = replace(spec, samples=32, resolution=(1000, 625))
    elif _has_any(text, ("high quality", "高品質", "きれい", "綺麗")):
        spec = replace(spec, samples=128, resolution=(1600, 1000))

    return spec
