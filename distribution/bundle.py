"""Package the two public model cards with their local media, without weights."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("assets/MoBack-horizontal.webp", "assets/moback-preview.webp")


def bundle(hub):
    source = ROOT / "distribution" / hub
    output = ROOT / "results" / "brand" / f"{hub}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    card = (source / "README.md").read_text(encoding="utf-8")
    for path in ASSETS:
        card = card.replace(f"../../{path}", f"./{path}")
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("README.md", card)
        archive.write(source / "comfyui/README.md", "comfyui/README.md")
        for path in ASSETS:
            archive.write(ROOT / path, path)
    print(output)


if __name__ == "__main__":
    for platform in ("huggingface", "modelscope"):
        bundle(platform)
