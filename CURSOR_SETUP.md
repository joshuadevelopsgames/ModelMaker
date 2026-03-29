# Kingdom SMP MCP Server — Cursor Setup

## What's Inside

This MCP server bundles **two engines** into one:

- **Model Maker** — Generate complete NeoForge + Geckolib mob entities (models, textures, Java, animations)
- **Particle Maker** — Design magic spell effects with 23 formation shapes, 63 vanilla particles, and 10 spell elements

## Prerequisites

1. **Python 3.10+** with these packages installed:
   ```bash
   pip install mcp Pillow
   ```

2. The `Model-Maker Minecraft` folder on your machine (this repo).

## Configure Cursor

Open Cursor Settings → Features → MCP Servers, or create/edit the file:

**macOS/Linux:** `~/.cursor/mcp.json`
**Windows:** `%USERPROFILE%\.cursor\mcp.json`

Add this entry (adjust the path to where this repo lives on your machine):

```json
{
  "mcpServers": {
    "minecraft-model-maker": {
      "command": "python3",
      "args": ["/FULL/PATH/TO/Model-Maker Minecraft/mcp_server.py"],
      "env": {}
    }
  }
}
```

> **Windows users:** Use `"python"` instead of `"python3"` and backslashes in the path.

## Restart Cursor

After saving `mcp.json`, restart Cursor (or reload the window). You should see "minecraft-model-maker" appear in the MCP panel with a green dot.

## Available Tools

Once connected, Cursor's AI can call these tools:

### Model Maker (mm_)

| Tool | What it does |
|---|---|
| `mm_list_archetypes` | List all mob archetypes (zombie, creeper, villager…) and texture palettes |
| `mm_generate_mob` | Generate **everything** — .geo.json, animations, texture, Java classes, resources |
| `mm_generate_texture` | Generate just a texture PNG for a given archetype + palette |
| `mm_get_uv_guide` | Get exact pixel UV coordinates for every face of every bone |
| `mm_generate_geo_model` | Generate just the GeckoLib `.geo.json` (+ optional animations) |
| `mm_generate_java` | Generate just the NeoForge + Geckolib Java source files |

### Particle Maker (pm_)

| Tool | What it does |
|---|---|
| `pm_list_particles` | List vanilla particles, spell elements, formations, and texture styles |
| `pm_describe_spell` | Describe a spell in plain English → get particle + formation recommendations |
| `pm_generate_spell` | Generate Java spell effect class with tick-driven animated layers |
| `pm_generate_particle_type` | Generate custom particle type (Java class + sprite textures + JSON) |
| `pm_preview_formation` | Preview a formation's 3D point distribution |

## Example Prompts for Cursor

Once the MCP server is connected, you can ask Cursor things like:

**Model Maker:**
- *"Generate a complete frost_zombie entity using the zombie archetype"*
- *"Create a villager-type NPC called merchant_bob with 40 health"*
- *"What are the UV coordinates for the iron golem model?"*

**Particle Maker:**
- *"I want a fire explosion spell with an expanding shockwave and rune circle"*
- *"Create a custom glowing particle called soul_wisp, cyan with purple fade"*
- *"Show me what a vortex formation looks like with 50 particles"*
- *"Generate a frost nova spell: ice burst, expanding ring, pentagram on ground"*
- *"What vanilla particles glow? Which ones accept custom colors?"*

The AI will call the appropriate MCP tool(s) and write the output files into your project.

## Defaults

The server defaults to:
- **mod_id:** `kingdom20`
- **package:** `kingdom.smp`
- **output:** `./output/<entity_name>/`

Override any of these per-call via the tool parameters.

## Troubleshooting

**"Server not connecting"** — Make sure the path in `mcp.json` is absolute and points to `mcp_server.py`. Run `python3 /path/to/mcp_server.py` manually; it should hang waiting for stdio input (that's normal).

**"Module not found"** — Install dependencies: `pip install mcp Pillow`

**"Unknown archetype"** — Call `mm_list_archetypes` first to see valid names.
