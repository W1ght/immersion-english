"""用种子色生成 Material 3 配色，输出到 theme/palette.css。

用法: python tools/gen_palette.py "#3F7A5A" "#8A7A3A"
      第一个是主色种子，第二个是强调卡片（暖色）种子
依赖: pip install materialyoucolor
"""
import sys
from pathlib import Path

from materialyoucolor.dynamiccolor.material_dynamic_colors import MaterialDynamicColors
from materialyoucolor.hct import Hct
from materialyoucolor.scheme.scheme_tonal_spot import SchemeTonalSpot

ROLES = [
    "primary", "on_primary", "primary_container", "on_primary_container",
    "secondary", "on_secondary", "secondary_container", "on_secondary_container",
    "tertiary", "on_tertiary", "tertiary_container", "on_tertiary_container",
    "error", "error_container", "on_error_container",
    "surface", "on_surface", "on_surface_variant",
    "surface_container_lowest", "surface_container_low", "surface_container",
    "surface_container_high", "surface_container_highest",
    "outline", "outline_variant", "inverse_surface", "inverse_on_surface",
]


def to_hex(argb: int) -> str:
    return "#%06x" % (argb & 0xFFFFFF)


SPEC = "2021"


def block(selector: str, dark: bool, seed: int, accent: int) -> str:
    scheme = SchemeTonalSpot(Hct.from_int(seed), dark, 0.0, spec_version=SPEC)
    mdc = MaterialDynamicColors(spec=SPEC)
    acc = SchemeTonalSpot(Hct.from_int(accent), dark, 0.0, spec_version=SPEC)
    lines = [f"{selector} {{", f"  color-scheme: {'dark' if dark else 'light'};"]
    for role in ROLES:
        lines.append(f"  --md-{role.replace('_', '-')}: {to_hex(getattr(mdc, role).get_argb(scheme))};")
    for role, src in [("accent", "primary"), ("accent_container", "primary_container"), ("on_accent_container", "on_primary_container")]:
        lines.append(f"  --md-{role.replace('_', '-')}: {to_hex(getattr(mdc, src).get_argb(acc))};")
    lines.append("}")
    return "\n".join(lines)


def main() -> None:
    seed_hex = sys.argv[1] if len(sys.argv) > 1 else "#3F7A5A"
    accent_hex = sys.argv[2] if len(sys.argv) > 2 else "#8A7A3A"
    seed = 0xFF000000 | int(seed_hex.lstrip("#"), 16)
    accent = 0xFF000000 | int(accent_hex.lstrip("#"), 16)
    out = Path(__file__).resolve().parent.parent / "theme" / "palette.css"
    out.parent.mkdir(exist_ok=True)
    out.write_text(
        f"/* 由 tools/gen_palette.py 生成，种子色 {seed_hex} / 强调 {accent_hex}，请勿手改 */\n"
        + block(':root, [data-theme="light"]', False, seed, accent) + "\n\n"
        + block('[data-theme="dark"]', True, seed, accent) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
