import { NextRequest, NextResponse } from "next/server";

const OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions";

interface PlanRequest {
  prompt: string;
  library_id?: string;
  model?: string;
}

interface PlanResponse {
  mode: string;
  library_id?: string;
  archetype: string;
  palette: string;
  entity_name: string;
  palette_rgb_overrides?: Record<string, [number, number, number]>;
  notes: string;
  llm_model: string;
}

// Gallery items for lookups
const GALLERY_ITEMS: Record<string, any> = {
  zombie: {
    id: "zombie",
    name: "Zombie",
    archetype: "zombie",
    palette: "zombie",
    remix_hint:
      "Classic undead humanoid proportions; good for rotting variants and husks.",
  },
  skeleton: {
    id: "skeleton",
    name: "Skeleton",
    archetype: "skeleton",
    palette: "skeleton",
    remix_hint:
      "Thin 2px limbs; ideal for wraiths, strays, and bone-themed mobs.",
  },
  creeper: {
    id: "creeper",
    name: "Creeper",
    archetype: "creeper",
    palette: "creeper",
    remix_hint:
      "Four short legs, no arms; use for spore beasts or small quadruped bombers.",
  },
  villager: {
    id: "villager",
    name: "Villager",
    archetype: "villager",
    palette: "villager",
    remix_hint: "Big head, nose, crossed arms; traders, cultists, civilians.",
  },
  iron_golem: {
    id: "iron_golem",
    name: "Iron Golem",
    archetype: "iron_golem",
    palette: "iron_golem",
    remix_hint: "Huge body, long arms; golems, constructs, bosses.",
  },
  phantom: {
    id: "phantom",
    name: "Phantom",
    archetype: "phantom",
    palette: "phantom",
    remix_hint: "Membrane wings + tail; flying horrors and sky mobs.",
  },
  lib_evil_evoker: {
    id: "lib_evil_evoker",
    name: "Evil Evoker",
    archetype: "illager",
    palette: "illager",
    remix_hint:
      "Dark-robed spellcaster with ominous palette; variant illager boss vibes.",
  },
};

// Palette override keys by archetype (from Python MOB_PAINTERS)
const PALETTE_KEYS_BY_ARCHETYPE: Record<string, string[]> = {
  zombie: [
    "skin_light",
    "skin_mid",
    "skin_dark",
    "skin_shadow",
    "shirt_light",
    "shirt_mid",
    "shirt_dark",
    "pants_light",
    "pants_mid",
    "pants_dark",
  ],
  skeleton: [
    "bone_light",
    "bone_mid",
    "bone_dark",
    "joint",
    "eye_dark",
    "mouth_dark",
  ],
  creeper: [
    "skin_light",
    "skin_mid",
    "skin_dark",
    "spot_light",
    "spot_mid",
    "spot_dark",
    "belly_light",
    "belly_mid",
    "eye_black",
    "mouth_dark",
  ],
  illager: [
    "skin_light",
    "skin_mid",
    "skin_dark",
    "skin_shadow",
    "robe_light",
    "robe_mid",
    "robe_dark",
    "robe_shadow",
    "cloth_light",
    "cloth_mid",
    "cloth_dark",
    "accent",
    "accent_dark",
  ],
};

function extractJsonObject(text: string): Record<string, any> {
  const text_stripped = text.trim();
  const jsonMatch = text_stripped.match(/```(?:json)?\s*([\s\S]*?)```/);
  let jsonText = jsonMatch ? jsonMatch[1].trim() : text_stripped;

  const start = jsonText.indexOf("{");
  const end = jsonText.lastIndexOf("}");
  if (start === -1 || end <= start) {
    throw new Error("No JSON object found in response");
  }
  return JSON.parse(jsonText.substring(start, end + 1));
}

function normalizeRgbOverrides(
  raw: Record<string, any> | undefined
): Record<string, [number, number, number]> | undefined {
  if (!raw) return undefined;
  const out: Record<string, [number, number, number]> = {};
  for (const [k, v] of Object.entries(raw)) {
    const key = String(k).trim().replace(/ /g, "_").replace(/-/g, "_");
    if (!key) continue;
    if (
      Array.isArray(v) &&
      v.length === 3 &&
      v.every((x) => typeof x === "number")
    ) {
      const rgb = v.map((x) => Math.max(0, Math.min(255, Math.floor(x)))) as [
        number,
        number,
        number
      ];
      out[key] = rgb;
    }
  }
  return Object.keys(out).length > 0 ? out : undefined;
}

function overrideKeyHints(archetype: string): string {
  const keys = PALETTE_KEYS_BY_ARCHETYPE[archetype] || [];
  return keys.length > 0 ? keys.join(", ") : "(use empty object {})";
}

async function callOpenRouter(
  messages: Array<{ role: string; content: string }>,
  model: string
): Promise<string> {
  const apiKey = process.env.OPENROUTER_API_KEY;
  if (!apiKey) {
    throw new Error("OPENROUTER_API_KEY is not configured");
  }

  const response = await fetch(OPENROUTER_CHAT_URL, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
      "HTTP-Referer": "https://github.com/local/model-maker",
      "X-Title": "Model Maker",
    },
    body: JSON.stringify({
      model,
      messages,
    }),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(
      `OpenRouter HTTP ${response.status}: ${errorText.substring(0, 500)}`
    );
  }

  const data = await response.json();
  const content = data?.choices?.[0]?.message?.content;
  if (!content) {
    throw new Error("No response text from OpenRouter");
  }
  return content;
}

export async function POST(req: NextRequest) {
  try {
    const body: PlanRequest = await req.json();
    const { prompt, library_id, model } = body;

    if (!prompt || !prompt.trim()) {
      return NextResponse.json(
        { error: "prompt is required" },
        { status: 400 }
      );
    }

    const modelToUse = model || "openai/gpt-4o-mini";

    let systemPrompt: string;
    let userBlock: string;
    let locked: Record<string, string> = {};

    if (library_id) {
      const item = GALLERY_ITEMS[library_id];
      if (!item) {
        return NextResponse.json(
          { error: `Unknown library_id: ${library_id}` },
          { status: 400 }
        );
      }
      locked.archetype = item.archetype;
      locked.palette = item.palette;
      const hint = item.remix_hint || "";

      userBlock = `Library base (FIXED — do not change archetype or palette):
- id: ${library_id}
- name: ${item.name}
- archetype: ${locked.archetype}
- palette: ${locked.palette}
- remix_hint: ${hint}

Important: This tool only recolors existing procedural patterns — it cannot add geometry (hoods, hats, robes, extra limbs, particles). If the user asks for those, pick tasteful palette_overrides only and say in notes that geometry must be edited by hand in the Editor / geo.json.

Prefer ≤5 overrides; change related keys together (same hue family), not random rainbow fills.

User request:
${prompt.trim()}

Respond with JSON only (no markdown), exactly this shape:
{
  "entity_name": "snake_case_identifier",
  "palette_overrides": {},
  "notes": "short summary"
}
palette_overrides: optional; at most 4–5 keys unless the user explicitly wants extreme stylization.
Valid keys for this base: ${overrideKeyHints(locked.archetype)}`;
    } else {
      // Free mode
      userBlock = `User request for a Minecraft Java entity (NeoForge + GeckoLib), procedural texture.

User request:
${prompt.trim()}

Choose archetype and palette for the pipeline. Procedural output cannot add new cubes; palette_overrides only tint existing UV patterns.

Archetypes: zombie, skeleton, creeper, villager, iron_golem, phantom, illager, standard, slim, large

Palettes: zombie, skeleton, creeper, villager, iron_golem, phantom, illager, knight, dark_knight, default

Respond with JSON only (no markdown), exactly this shape:
{
  "archetype": "...",
  "palette": "...",
  "entity_name": "snake_case_identifier",
  "palette_overrides": {},
  "notes": "short summary"
}`;
    }

    systemPrompt = `You are a technical planner for a Minecraft mod asset generator.
Output a single valid JSON object only. No markdown fences. All RGB values integers 0-255.
entity_name: lowercase snake_case, start with a letter, alphanumeric+underscore only.
palette_overrides: subtle recoloring of procedural templates — not full art direction. Avoid neon pink/magenta fills unless the user explicitly requests them. Fewer keys is usually better.`;

    const responseText = await callOpenRouter(
      [
        { role: "system", content: systemPrompt },
        { role: "user", content: userBlock },
      ],
      modelToUse
    );

    let data: Record<string, any>;
    try {
      data = extractJsonObject(responseText);
    } catch (e: any) {
      return NextResponse.json(
        {
          error: `LLM did not return valid JSON: ${e.message}`,
          raw: responseText.substring(0, 1200),
        },
        { status: 422 }
      );
    }

    const notes = String(data.notes || "").trim();
    const overrides = normalizeRgbOverrides(data.palette_overrides);

    let archetype: string;
    let palette: string;
    let entity_name: string;

    if (library_id) {
      archetype = locked.archetype;
      palette = locked.palette;
      const en = data.entity_name;
      if (!en || !String(en).trim()) {
        return NextResponse.json(
          { error: "LLM must return entity_name" },
          { status: 422 }
        );
      }
      entity_name = String(en).trim().toLowerCase();
      if (!/^[a-z][a-z0-9_]*$/.test(entity_name)) {
        return NextResponse.json(
          { error: `Invalid entity_name: ${entity_name}` },
          { status: 422 }
        );
      }
    } else {
      archetype = String(data.archetype || "").trim().toLowerCase();
      palette = String(data.palette || "").trim().toLowerCase();
      const en = data.entity_name;

      if (!archetype) {
        return NextResponse.json(
          { error: "LLM must return archetype" },
          { status: 422 }
        );
      }
      if (!palette) {
        return NextResponse.json(
          { error: "LLM must return palette" },
          { status: 422 }
        );
      }
      if (!en) {
        return NextResponse.json(
          { error: "LLM must return entity_name" },
          { status: 422 }
        );
      }

      entity_name = String(en).trim().toLowerCase();
      if (!/^[a-z0-9_]*$/.test(entity_name)) {
        return NextResponse.json(
          { error: `Invalid entity_name: ${entity_name}` },
          { status: 422 }
        );
      }
      if (entity_name.length === 0 || !/^[a-z]/.test(entity_name)) {
        entity_name = "m_" + entity_name;
      }
    }

    const result: PlanResponse = {
      mode: library_id ? "constrained" : "free",
      ...(library_id && { library_id }),
      archetype,
      palette,
      entity_name,
      ...(overrides && { palette_rgb_overrides: overrides }),
      notes,
      llm_model: modelToUse,
    };

    return NextResponse.json(result);
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : "Unknown error";
    return NextResponse.json({ error: message }, { status: 500 });
  }
}
