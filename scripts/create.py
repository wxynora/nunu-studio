"""Render standalone Nunu recipes, preserving existing project files."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="从 JSON 配方生成努努布偶")
    parser.add_argument("design", nargs="?", type=Path, default=Path("design.json"),
                        help="配方文件，默认为当前目录下的 design.json")
    parser.add_argument("-o", "--output-dir", type=Path, default=Path.cwd(),
                        help="成品目录，默认为当前目录")
    args = parser.parse_args()
    recipe = json.loads(args.design.read_text(encoding="utf-8-sig"))
    steps = recipe if isinstance(recipe, list) else [recipe]
    if not steps:
        parser.error("配方为空，请至少填写一只娃的设计")
    import nunu

    root = args.output_dir.resolve()
    jobs = {}
    for index, step in enumerate(steps, 1):
        if not isinstance(step, dict) or step.get("kind", "nunu") != "nunu":
            parser.error(f"第 {index} 步需要一份 nunu 设计")
        spec = step.copy()
        spec.pop("kind", None)
        out = spec.pop("out", None)
        if not isinstance(out, str) or Path(out).is_absolute():
            parser.error(f"第 {index} 步请填写相对输出文件名 out")
        path = (root / out).resolve()
        if not path.is_relative_to(root) or path.suffix not in (".png", ".gif", ".html"):
            parser.error(f"第 {index} 步请使用输出目录内的 .png、.gif 或 .html 文件")
        if path in jobs or path.exists():
            parser.error(f"输出重名，请换个文件名或输出目录 {out}")
        preset = spec.pop("preset", "berry")
        if preset not in nunu.PRESETS:
            parser.error(f"第 {index} 步可用的预设有 berry 和 silver")
        base = {"preset": preset} if "pair" in spec else nunu.PRESETS[preset]
        jobs[path] = base | spec

    for path, design in jobs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        nunu.render(path, **design)
        print(path)


if __name__ == "__main__":
    main()
