import { NextRequest, NextResponse } from "next/server";

/**
 * For Vercel (serverless), the /api/generate endpoint accepts a plan dict and returns it
 * along with placeholder texture info. The full Python generation pipeline cannot run
 * on Vercel due to PIL, numpy, etc. requirements.
 *
 * In production, you would:
 * 1. Accept the plan here
 * 2. Queue it to a backend job service
 * 3. Return a job ID
 * 4. Poll /api/jobs/{id} for status
 * 5. Once done, serve the texture and geo from /api/jobs/{id}/files/
 *
 * For now, this is a stub that validates the plan and returns success.
 */

interface GenerateRequest {
  archetype: string;
  palette: string;
  entity_name: string;
  palette_rgb_overrides?: Record<string, [number, number, number]>;
  notes?: string;
  mode?: string;
  library_id?: string;
}

interface GenerateResponse {
  success: boolean;
  entity_name: string;
  message: string;
  texture_url?: string;
  geo_url?: string;
  job_id?: string;
}

export async function POST(req: NextRequest) {
  try {
    const body: GenerateRequest = await req.json();
    const {
      archetype,
      palette,
      entity_name,
      palette_rgb_overrides,
      notes,
    } = body;

    // Minimal validation
    if (!archetype || !palette || !entity_name) {
      return NextResponse.json(
        {
          error:
            "Missing required fields: archetype, palette, entity_name",
        },
        { status: 400 }
      );
    }

    if (!/^[a-z][a-z0-9_]*$/.test(entity_name)) {
      return NextResponse.json(
        {
          error: `Invalid entity_name format: ${entity_name}`,
        },
        { status: 400 }
      );
    }

    // TODO: Queue to backend job service
    // For now, return success with a note that the full pipeline is offline
    const result: GenerateResponse = {
      success: true,
      entity_name,
      message:
        "Plan received. Full texture generation requires a backend job queue (not available on Vercel serverless).",
      job_id: `job_${entity_name}_${Date.now()}`,
    };

    return NextResponse.json(result);
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : "Unknown error";
    return NextResponse.json({ error: message }, { status: 500 });
  }
}
