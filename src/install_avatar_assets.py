#!/usr/bin/env python3
"""Check / guide avatar asset installation (no silent downloads).

Avatar model licences usually require YOU to accept the terms on the
source site, so this helper does not scrape model files. It reports what
is already in assets/avatar/ and prints the exact download steps for the
free options collected in docs/AVATAR-COLLECTION.md.

Usage: python src/install_avatar_assets.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
AVATAR = ROOT / "assets" / "avatar"

SOURCES = [
    ("live2d", "Live2D Cubism sample model (2D, best for low-end PC)",
     "https://www.live2d.com/en/learn/sample/koharu-haruto/",
     "Accept the Free Material License + Sample Data terms, download the "
     "sample zip, unzip into assets/avatar/live2d/. Small-scale/commercial "
     "use allowed for general users; keep the required copyright notice."),
    ("vrm", "VRoid Studio avatar (3D VRM, make your own character)",
     "https://vroid.com/en/studio/guidelines",
     "Install free VRoid Studio, create or open a VRoidPreset sample, "
     "export .vrm into assets/avatar/vrm/. Commercial streaming allowed; "
     "do not resell the raw sample files."),
    ("rocketbox", "Microsoft Rocketbox realistic avatar (MIT)",
     "https://github.com/microsoft/Microsoft-Rocketbox",
     "Download one avatar (FBX) + keep the MIT licence file beside it in "
     "assets/avatar/rocketbox/. Redistribution allowed with the notice."),
    ("prerendered", "SadTalker/MuseTalk talking-head clips (offline render)",
     "https://github.com/OpenTalker/SadTalker",
     "Render on a GPU/Colab, save .mp4 into assets/avatar/prerendered/, "
     "then set prerendered_video per product in config/products.json."),
]


def installed(folder):
    path = AVATAR / folder
    if not path.exists():
        return []
    return [p.name for p in sorted(path.iterdir())
            if p.is_file() and p.name != ".gitkeep"]


def main():
    print("Avatar asset check (built-in SVG avatar always works, no download)\n")
    for folder, title, url, steps in SOURCES:
        files = installed(folder)
        status = f"INSTALLED: {', '.join(files[:5])}" if files else "not installed"
        print(f"[{folder}] {title}\n  {status}\n  {url}\n  {steps}\n")
    print("Licences and hardware notes: docs/AVATAR-COLLECTION.md")


if __name__ == "__main__":
    main()
