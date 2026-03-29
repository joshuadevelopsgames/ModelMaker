# Minecraft Model Maker

A Python toolkit for generating **Minecraft Java Edition** mod entity assets: NeoForge + GeckoLib models, textures, and Java boilerplate. Vanilla **Java** mob proportions and UV layouts are the reference; Bedrock Edition is out of scope for docs and previews.

## What it generates

For any custom mob, this toolkit produces:

- **GeckoLib `.geo.json` model** — JSON geometry (GeckoLib 4.x on NeoForge; same schema as many tools use for box-mapped cubes)
- **UV texture template** — Labeled PNG showing exactly where to paint each body part
- **Base texture** — Programmatically generated starter texture with proper UV layout
- **Java classes** — Entity, Model, and Renderer boilerplate for NeoForge 1.21+
- **Resource files** — Item definitions, spawn egg, lang entries, loot tables

## Usage

```bash
pip install Pillow --break-system-packages
python generate_mob.py
```

## 3D Preview

Browser Three.js viewers use **Java-style** box UV and entity axes (+Z back). Serve the repo root so textures load.

- **`mob_gallery_preview.html`** — Six vanilla mobs (React + Three); regenerate from `mob_gallery_3d.jsx` after edits.
- **`base_models/mob_preview.html`** — Static grid over `base_models/*/texture.png`.

```bash
cd /path/to/ModelMaker && python3 -m http.server 8765
```

Then open `http://127.0.0.1:8765/mob_gallery_preview.html` or `.../base_models/mob_preview.html`.

**Adding geometry to the gallery:** duplicate cube data in `mob_gallery_3d.jsx` (inline `MOBS`) or extend `base_models/<mob>/geometry.geo.json` for the static preview. Pipeline output for a custom mob is under `output/<entity_name>/`.

---

## Architecture

```
model_maker/
├── knowledge/          # UV specs, bone hierarchies, model templates
│   ├── humanoid.py     # Humanoid entity specs (player-like, zombie-like)
│   ├── quadruped.py    # Four-legged entities (future)
│   └── entity_types.py # Registry of all supported archetypes
├── generators/
│   ├── geo_model.py    # .geo.json generator
│   ├── uv_template.py  # UV template PNG generator
│   ├── texture.py      # Base texture generator
│   ├── java_code.py    # NeoForge Java class generator
│   └── resources.py    # Resource JSON generator
├── pipeline.py         # Main pipeline orchestrator
└── __init__.py
```
