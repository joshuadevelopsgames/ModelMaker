# Model Maker Site - Next.js Wrapper

A Next.js 16 site that wraps the existing `model_maker_preview.html` React app and provides API routes for Minecraft entity design powered by OpenRouter LLM planning.

## Architecture

- **Frontend**: Static React 18 app (`public/index.html`) served directly by Next.js, using CDN-loaded libraries (React, Three.js, Babel, Tailwind)
- **Backend**: TypeScript API routes that call OpenRouter for LLM planning and serve gallery data
- **Deployment**: Vercel-ready; Node.js 18+

## Files

```
.
├── public/
│   └── index.html              # Main React app (copied from model_maker_preview.html)
├── src/
│   └── app/
│       ├── layout.tsx          # Root layout
│       ├── page.tsx            # Redirects to /index.html
│       └── api/
│           ├── health/route.ts      # GET /api/health
│           ├── library/route.ts     # GET /api/library (gallery items)
│           ├── plan/route.ts        # POST /api/plan (LLM planning)
│           └── generate/route.ts    # POST /api/generate (validation + stub)
├── package.json                # Next.js + React deps
├── next.config.ts              # Minimal config
├── tsconfig.json               # TypeScript config
├── postcss.config.mjs          # Tailwind config
└── .env.example                # Environment template
```

## Setup

### Prerequisites
- Node.js 18+ and npm (or pnpm/yarn)
- OpenRouter API key (https://openrouter.ai)

### Installation

1. Copy `.env.example` to `.env.local` and add your OpenRouter API key:
   ```bash
   cp .env.example .env.local
   # Edit .env.local and set OPENROUTER_API_KEY
   ```

2. Install dependencies:
   ```bash
   npm install
   # or: pnpm install
   ```

3. Run the dev server:
   ```bash
   npm run dev
   ```

   Open http://localhost:3000 in your browser.

## API Endpoints

### `GET /api/health`
Simple health check.

**Response:**
```json
{ "ok": true }
```

---

### `GET /api/library`
Returns all gallery items (vanilla archetypes + concept remixes).

**Response:**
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
    "remix_hint": "Classic undead humanoid proportions..."
  },
  ...
]
```

---

### `POST /api/plan`
LLM-assisted planning: accepts a user description and returns a validated plan (archetype, palette, entity_name, optional palette_overrides).

**Request:**
```json
{
  "prompt": "A dark evil mage with purple robes",
  "library_id": "lib_evil_evoker",  // optional; locks archetype+palette
  "model": "openai/gpt-4o-mini"     // optional; defaults to gpt-4o-mini
}
```

**Response (success):**
```json
{
  "mode": "constrained",
  "library_id": "lib_evil_evoker",
  "archetype": "illager",
  "palette": "illager",
  "entity_name": "dark_mage",
  "palette_rgb_overrides": {
    "robe_dark": [64, 10, 80],
    "robe_light": [128, 30, 160]
  },
  "notes": "Purple recoloring of illager archetype for dark mage theme",
  "llm_model": "openai/gpt-4o-mini"
}
```

**Errors:**
- Missing prompt: 400
- Invalid JSON from LLM: 422
- Missing/unconfigured `OPENROUTER_API_KEY`: 500

---

### `POST /api/generate`
Accepts a validated plan and (in a real deployment) queues texture generation. Currently a stub due to serverless constraints.

**Request:**
```json
{
  "archetype": "illager",
  "palette": "illager",
  "entity_name": "dark_mage",
  "palette_rgb_overrides": { "robe_dark": [64, 10, 80] },
  "notes": "Dark mage variant"
}
```

**Response:**
```json
{
  "success": true,
  "entity_name": "dark_mage",
  "message": "Plan received...",
  "job_id": "job_dark_mage_1711234567890"
}
```

**Note**: Full generation pipeline (PIL, numpy, Three.js model generation) requires a backend task queue; this endpoint validates but does not generate.

---

## Frontend Integration

The React app (`public/index.html`) communicates with these API routes via `window.__MODEL_MAKER_API__` (set to `""` for relative paths).

Fetch calls from the app will use:
- `/api/library` → list gallery
- `/api/plan` → LLM planning
- `/api/generate` → queue generation
- `/api/health` → check status

---

## Deployment to Vercel

1. Push this directory to a Git repo (GitHub, GitLab, etc.)

2. Go to https://vercel.com and import your repository

3. In the **Environment Variables** section, add:
   - `OPENROUTER_API_KEY`: Your OpenRouter API key
   - (Optional) `OPENROUTER_MODEL`: Different model (defaults to `openai/gpt-4o-mini`)

4. Deploy! Vercel will auto-detect Next.js and build.

### Production Notes
- The `/api/generate` endpoint is a stub. For full texture generation on Vercel:
  - Use a separate backend (e.g., Python FastAPI on Railway, Heroku, or internal servers)
  - Have the Next.js site queue jobs and poll a job-status endpoint
  - Serve generated textures + geo files from a CDN or S3

---

## Development

### Building
```bash
npm run build
npm start
```

### Linting
```bash
npm run lint
```

### Environment Variables
Copy `.env.example` to `.env.local` (development) or set in Vercel dashboard (production).

---

## Notes

- **Static HTML**: The preview app is not a React server component; it's a CDN-loaded React 18 + Three.js + Babel app embedded in `public/index.html`. This allows instant loading without a build step.
- **API routes are TypeScript**: All routes use Next.js 16 API route handlers with full type safety.
- **Gallery is hardcoded**: Gallery items are baked into the TypeScript constant; no database required.
- **OpenRouter integration**: The `/api/plan` route calls OpenRouter directly (server-side), so your API key stays secure and is never sent to the client.

---

## Future Enhancements

- Backend job queue for texture generation
- S3/CDN for generated assets
- User accounts + saved designs
- Batch generation API
- Real-time generation preview (WebSocket)
