# Avatar assets — put downloaded models here (not bundled)

Model files are **not** committed to this repo: most free avatar licences
allow use in your stream but not redistribution of the raw files, and the
files are large. Download from the source, accept its terms yourself, and
drop the files in the matching folder. Full collection with licences:
[docs/AVATAR-COLLECTION.md](../../docs/AVATAR-COLLECTION.md).
Run `python src/install_avatar_assets.py` to see what is installed/missing.

| Folder | What goes here | Source |
|---|---|---|
| `live2d/` | Live2D Cubism sample model (`.model3.json` + textures + motions) | live2d.com sample data pages |
| `vrm/` | VRoid/VRM avatar (`.vrm`) you made or a sample preset | VRoid Studio (free) |
| `rocketbox/` | Microsoft Rocketbox avatar (FBX/GLB) + its MIT licence file | github.com/microsoft/Microsoft-Rocketbox |
| `prerendered/` | SadTalker/MuseTalk rendered talking-head clips (`.mp4`) | rendered by you, offline |

Rules:

- Keep each model's licence/terms file next to the model.
- Live2D original characters: show the copyright notice Live2D requires
  (see docs/AVATAR-COLLECTION.md) in the stream description.
- Never commit model files to the public repo unless the licence clearly
  allows redistribution (Rocketbox MIT and CC0 VRM samples do; Live2D
  sample data and Ready Player Me avatars do not).
- The built-in animated SVG avatar needs none of this and runs on any PC.
