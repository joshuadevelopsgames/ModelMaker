# Architecture & Design Decisions

## Overview

This is a **hybrid Next.js site**: a static React frontend combined with TypeScript API routes. It wraps the existing `model_maker_preview.html` and provides serverless-friendly endpoints for Vercel deployment.

## Design Rationale

### Why This Approach?

1. **Zero Frontend Build**: The React app doesn't need a build step. It's served as static HTML with CDN-loaded libraries.
   - Keeps deployment simple
   - Matches original standalone preview structure
   - No bundle size concerns

2. **API Routes on Vercel**: Serverless functions are ideal for:
   - Health checks (stateless)
   - Gallery data (small JSON blob)
   - OpenRouter LLM calls (quick RPC)
   - Cannot run: PIL, numpy, full Three.js generation

3. **Separation of Concerns**:
   - Frontend: User experience (React, Three.js, Tailwind)
   - Backend: Planning (LLM via OpenRouter)
   - Generation: Separate job queue (not on Vercel)

## Component Breakdown

### Frontend (public/index.html)

**What it does:**
- 2545-line React + Three.js app
- Provides UI for:
  - Browsing gallery items
  - Describing entities (prompts)
  - Previewing 3D models
  - Managing textures
  - Exporting assets

**How it works:**
- Loads React, Three.js, Babel from CDN (no build)
- Makes fetch calls to `/api/*` endpoints
- Uses `window.__MODEL_MAKER_API__` (set to `""` for relative paths)
- Entirely client-side; all state in React component

**Why CDN?**
- Keeps the app standalone + portable
- Works offline with local development server
- No build process needed
- Single HTML file to deploy

### Backend: Health (GET /api/health)

**Code:** `src/app/api/health/route.ts`

Simple liveness probe. Returns `{ ok: true }`.

Used by Vercel health checks + monitoring.

### Backend: Gallery (GET /api/library)

**Code:** `src/app/api/library/route.ts`

**Data source:** Extracted from Python `gallery_library.py`
- 6 vanilla archetypes (zombie, skeleton, creeper, villager, iron_golem, phantom)
- 9 concept remixes (evil_evoker, armored_zombie, iron_sentinel, etc.)

**Response format:**
```json
[
  {
    "id": "zombie",
    "kind": "vanilla",
    "name": "Zombie",
    "category": "Humanoid",
    "archetype": "zombie",
    "palette": "zombie",
    "bones": 7,
    "silhouette_key": "zombie",
    "remix_hint": "..."
  },
  ...
]
```

**Why hardcoded?**
- No database needed
- Fast + deterministic
- Easy to version in git
- Matches Python gallery exactly

### Backend: Planning (POST /api/plan)

**Code:** `src/app/api/plan/route.ts`

**Flow:**
1. Client sends `{ prompt, library_id?, model? }`
2. Server builds system + user prompt
3. Server calls OpenRouter API (server-side, secure API key)
4. Parse JSON response from LLM
5. Validate fields (entity_name, archetype, palette, overrides)
6. Return plan dict

**Two modes:**

**Free Mode** (no library_id):
- LLM chooses archetype + palette from available options
- Returns: archetype, palette, entity_name, overrides, notes
- Use case: Creating entirely new entities

**Constrained Mode** (with library_id):
- Archetype + palette locked to library item
- LLM proposes: entity_name, overrides, notes
- Use case: Remixing existing vanilla/concept bases

**Palette Overrides:**
- Keys vary by archetype (e.g., zombie has skin_*, shirt_*, pants_*)
- Validated against allowed keys for the chosen painter
- Optional; LLM may return empty `{}`
- RGB values clamped to 0-255

**Error Handling:**
- Missing prompt → 400
- Invalid JSON from LLM → 422
- Bad entity_name format → 422
- Missing API key → 500

**Why OpenRouter?**
- No local LLM needed
- Access to multiple models (Claude, GPT-4o, Llama, etc.)
- Fast (< 1s for planning)
- Server-side key = secure (client never sees it)

### Backend: Generate (POST /api/generate)

**Code:** `src/app/api/generate/route.ts`

**Current:** Validation stub (no-op)

**What it does:**
1. Accepts validated plan from `/api/plan`
2. Validates archetype, palette, entity_name
3. Returns `{ success: true, job_id: "..." }`

**What it doesn't do (yet):**
- Generate textures (requires PIL)
- Generate 3D model (requires Three.js + complex logic)
- Queue to background job
- Write to S3/CDN

**Why stub?**
- Vercel serverless can't run PIL (image generation)
- Vercel serverless can't run heavy Python deps (numpy, Pillow, GeckoLib export)
- Full generation needs:
  - Persistent storage (S3)
  - Background job queue (Celery, Bull, Temporal)
  - Long timeout (> 30s Vercel limit)

**Future Integration:**
```
Client → /api/generate → {success, job_id}
         ↓ (background)
      Backend Service (/job-queue)
         ↓ (generation)
      S3 (/textures, /models)
      ↓ (fetch from client)
  Client ← /api/jobs/{id}/files/{path}
```

## Data Flows

### Gallery Browse
```
Client → GET /api/library → [gallery items] → UI renders selector
```

### Plan a New Entity
```
Client → POST /api/plan (free mode)
       → LLM prompt builder
       → OpenRouter API call
       → JSON parse + validate
       → Plan dict
       → UI → User reviews
```

### Remix a Gallery Item
```
Client → POST /api/plan (constrained mode + library_id)
       → LLM gets archetype + palette locked
       → LLM proposes name + overrides
       → Validate + return
       → UI shows remix preview
```

### Generate (future)
```
Client → POST /api/generate
       → Stub returns job_id
       → Polling /api/jobs/{id} (future)
       → Backend generates texture + geo
       → Files in S3
       → Client downloads
```

## Key Design Decisions

### 1. Static HTML Frontend
**Decision:** Serve React from `public/index.html` as-is

**Alternatives Considered:**
- Port to Next.js page.tsx (adds complexity)
- Build with Webpack (adds build step)

**Chosen:** Static HTML
- Keeps the original app intact
- No build step needed
- Vercel serves static files instantly

### 2. Gallery as TypeScript Constant
**Decision:** Hardcode gallery in `src/app/api/library/route.ts`

**Alternatives:**
- Fetch from JSON file
- Database (Supabase, Firebase)

**Chosen:** Constant
- Fast (no I/O)
- Versioned in git
- Type-safe
- Matches Python exactly

### 3. OpenRouter, Not Local LLM
**Decision:** Server calls OpenRouter API

**Alternatives:**
- Ollama (local, free but slow)
- Anthropic API (direct; better models)
- LLaMA (open, slow)

**Chosen:** OpenRouter
- Access to multiple providers (Claude, GPT-4o, Llama, etc.)
- Pay-per-token (affordable)
- Fast (< 1s)
- Handles auth/billing

### 4. API Routes, Not Separate Backend
**Decision:** Use Next.js API routes for all endpoints

**Alternatives:**
- Separate FastAPI server
- AWS Lambda functions
- Separate Node.js Express app

**Chosen:** Next.js routes
- All in one repo
- Simple deployment to Vercel
- TypeScript across stack
- Automatic cold-start handling

### 5. Generate Endpoint as Stub
**Decision:** Validate plan, don't generate

**Alternatives:**
- Full generation on Vercel (impossible)
- Queue job immediately (needs backend)

**Chosen:** Stub
- Placeholder for future backend integration
- Validates input schema
- Returns job_id structure ready for polling

## Deployment Architecture

### Vercel (Now)
```
vercel.app/
├── public/* (static files)
├── /api/health
├── /api/library
├── /api/plan (calls OpenRouter)
└── /api/generate (stub)

Environment variables:
- OPENROUTER_API_KEY (secret)
- OPENROUTER_MODEL (optional)
```

### Vercel + Backend (Future)
```
Vercel:
├── /api/health
├── /api/library
├── /api/plan
├── /api/generate (queues job)
└── /api/jobs/{id} (polls)

Backend (separate):
├── Job queue (Celery, Bull, Temporal)
├── Model Maker Python pipeline
└── S3 for artifacts
```

## Type Safety

All API routes use TypeScript:
- Request interfaces (PlanRequest, GenerateRequest)
- Response interfaces (PlanResponse, GenerateResponse)
- Validation before returning
- No any types; strict mode enabled

## Security

### API Key Handling
- `OPENROUTER_API_KEY` stored in Vercel secrets (not in repo)
- Used server-side only in `/api/plan`
- Never sent to client
- Vercel automatically injects at build/runtime

### Input Validation
- entity_name: regex check (`/^[a-z][a-z0-9_]*$/`)
- archetype: not validated (ported from Python validation)
- palette: not validated (ported from Python validation)
- RGB overrides: clamped to 0-255

### CORS
- Next.js API routes allow same-origin by default
- public/index.html makes same-origin calls (no CORS issues)
- Future: Add explicit CORS headers if external clients needed

## Performance

### Load Time
- **Static HTML**: ~2s (CDN libs load in parallel)
- **Gallery fetch**: ~50ms (small JSON)
- **Plan LLM call**: ~1-3s (OpenRouter)
- **Total**: ~3-5s end-to-end

### Optimizations Made
- No unused deps in package.json
- API routes are stateless (scales horizontally)
- Gallery is tiny (< 10KB)
- LLM call async (doesn't block other requests)

### Potential Improvements
- Gallery: Cache in Next.js headers (immutable)
- Plan: Add response caching (with TTL)
- Frontend: Lazy-load Three.js (already CDN)
- Plan: Add timeout + retry logic

## Testing

See `test-api.sh` for manual endpoint testing:
```bash
./test-api.sh http://localhost:3000
```

Tests:
1. Health check
2. Gallery fetch
3. Plan (free mode)
4. Plan (constrained mode)
5. Generate (stub)

## Troubleshooting

### "OPENROUTER_API_KEY is not configured"
- Dev: Check `.env.local` exists with key
- Vercel: Check Environment Variables in project Settings
- Key format: `sk-or-v1-...`

### LLM Returns Invalid JSON
- Check OpenRouter status (openrouter.ai)
- Try a different model: `"model": "openai/gpt-4o"`
- Add retries + timeout to `/api/plan` (future)

### Frontend Not Loading
- Check `public/index.html` exists
- Verify line 13: `window.__MODEL_MAKER_API__ = "";`
- Browser console for React errors
- Check for CORS issues (shouldn't be any same-origin)

### Vercel Deployment Fails
- Ensure Node.js 18+
- Check tsconfig/next.config for errors
- Verify `package.json` has no missing deps
- Check build logs in Vercel dashboard

## Future Enhancements

1. **Persistent Storage**
   - Supabase for user accounts + saved designs
   - S3 for generated textures + models

2. **Job Queue**
   - Bull (Redis-backed) or Temporal
   - Backend generates textures in parallel

3. **WebSocket**
   - Real-time generation progress
   - Live 3D preview updates

4. **Multiple Backends**
   - Choose between fast/cheap vs quality
   - Different painters (mob, smart, flat)

5. **Advanced Features**
   - Batch generation API
   - Custom palette editor
   - Animation generator
   - Model exporter (FBX, GLTF)
