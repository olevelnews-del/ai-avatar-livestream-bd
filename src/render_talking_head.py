#!/usr/bin/env python3
"""Optional offline talking-head backend (SadTalker idea, pluggable).

Default backend is the animated avatar in web/index.html: free, real-time,
runs on a Core i3 with no GPU. This script is the upgrade path: pre-render
a realistic talking-head clip per script segment offline, then point the
product's "prerendered_video" in config/products.json at the clip and the
stage plays it beside the product card.

SadTalker (OpenTalker/SadTalker, Apache-2.0) turns one photo + audio into
a talking-head video. It wants a GPU; on CPU a short clip can take very
long, so render overnight or on a borrowed/cloud GPU, never live.
This repo does not bundle SadTalker or its model weights.

Usage:
    python src/render_talking_head.py --photo assets/avatar.jpg \
        --sadtalker-dir C:/tools/SadTalker
Without --sadtalker-dir it only reports what is missing.
"""
import argparse
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--photo", default="assets/avatar.jpg",
                    help="front-facing portrait photo (your own / licensed)")
    ap.add_argument("--sadtalker-dir", default="",
                    help="path to a local SadTalker clone")
    ap.add_argument("--audio-dir", default="audio")
    ap.add_argument("--out-dir", default="assets/prerendered")
    args = ap.parse_args()

    photo = ROOT / args.photo
    audios = sorted((ROOT / args.audio_dir).glob("*.mp3"))
    print(f"photo: {photo} ({'found' if photo.exists() else 'MISSING'})")
    print(f"voice clips ready: {len(audios)} (run src/generate_voice.py first)")
    if not args.sadtalker_dir:
        print("\nNo --sadtalker-dir given. To enable this backend:")
        print("  git clone https://github.com/OpenTalker/SadTalker")
        print("  follow its README (model weights + GPU strongly advised)")
        print("Then re-run with --sadtalker-dir <clone path>.")
        print("Until then the animated avatar backend is used; nothing breaks.")
        return
    sad = pathlib.Path(args.sadtalker_dir)
    inference = sad / "inference.py"
    if not inference.exists() or not photo.exists() or not audios:
        print("Missing SadTalker inference.py, photo, or audio clips. Aborting.")
        sys.exit(1)
    out = ROOT / args.out_dir
    out.mkdir(parents=True, exist_ok=True)
    for audio in audios:
        cmd = [sys.executable, str(inference), "--driven_audio", str(audio),
               "--source_image", str(photo), "--result_dir", str(out),
               "--still", "--preprocess", "full"]
        print("running:", " ".join(cmd))
        subprocess.run(cmd, cwd=str(sad), check=False)
    print(f"Clips in {out}. Set \"prerendered_video\" in config/products.json.")


if __name__ == "__main__":
    main()
