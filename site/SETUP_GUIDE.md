# Quick Start Guide

## What Was Built

A complete Next.js 16 site at `/sessions/peaceful-charming-thompson/mnt/ModelMaker/site/` that:

1. **Serves the preview app** as a static HTML file (`public/index.html`)
2. **Provides API routes** for:
   - Health checks (`/api/health`)
   - Gallery data (`/api/library`)
   - LLM-powered planning (`/api/plan`) via OpenRouter
   - Generation stub (`/api/generate`)

## Files Created

```
site/
├── package.json                      # Next.js 16 + React 19
├── next.config.ts                    # Minimal Next.js config
├── tsconfig.json                     # TypeScript config
├── postcss.config.mjs                # Tailwind CSS config
├── .gitignore                        # Git ignore rules
├── .env.example                      # Template for environment variables
├── README.md                         # Full documentation
├── public/
│   └── index.html                    # Modified model_maker_preview.html
│                                      # (API base set to "" for relative paths)
└── src/app/
    ├── layout.tsx                    # Root layout
    ├── page.tsx                      # Redirects to /index.html
    └── api/
        ├── health/route.ts           # GET /api/health
        ├── library/route.ts          # GET /api/library
        ├── plan/route.ts             # POST /api/plan (calls OpenRouter)
        └── generate/route.ts         # POST /api/generate
```

## Installation & Running

### 1. Install Dependencies
```bash
cd /sessions/peaceful-charming-thompson/mnt/ModelMaker/site
npm install
```

### 2. Configure Environment
```bash
cp .env.example .env.local
```

Then edit `.env.local` and add your OpenRouter API key:
```
OPENROUTER_API_KEY=sk-or-v1-YOUR_KEY_HERE
```

Get a free API key at https://openrouter.ai/

### 3. Run Dev Server
```bash
npm run dev
```

Open http://localhost:3000 in your browser.

The preview app will load and can call:
- `GET /api/health` → simple check
- `GET /api/library` → gallery items (hardcoded JSON)
- `POST /api/plan` → LLM planning via OpenRouter
- `POST /api/generate` → validation stub (full pipeline requires backend)

## How It Works

### Frontend
- **What**: Static React 18 + Three.js + Babel app
- **Where**: `/public/index.html` (unchanged, except API base modified)
- **How**: Served directly by Next.js as static content
- **No build needed**: All libraries loaded from CDN

### Backend
- **Health check**: Always succeeds
- **Library**: Returns hardcoded gallery items (extracted from Python `gallery_library.py`)
- **Plan endpoint**:
  1. Accepts user prompt + optional library_id
  2. Sends system + user prompt to OpenRouter (via `OPENROUTER_API_KEY`)
  3. Extracts JSON from response
  4. Validates archetype, palette, entity_name
  5. Returns plan object
- **Generate endpoint**: Validates plan, returns success (full pipeline not on Vercel)

## Deployment to Vercel

### Steps

1. **Create a git repo** from `/site/`:
   ```bash
   cd /sessions/peaceful-charming-thompson/mnt/ModelMaker/site
   git init
   git add .
   git commit -m "Initial commit: Next.js Model Maker site"
   git remote add origin https://github.com/YOUR_USERNAME/modelmaker-site.git
   git push -u origin main
   ```

2. **Connect to Vercel**:
   - Go to https://vercel.com/new
   - Select "Import Git Repository"
   - Paste your repo URL
   - Click Import

3. **Add Environment Variables**:
   - In Vercel, go to project Settings → Environment Variables
   - Add:
     - **Name**: `OPENROUTER_API_KEY`
     - **Value**: Your OpenRouter API key
   - Click Save

4. **Deploy**:
   - Vercel auto-detects Next.js and builds
   - Site will be live at `https://YOUR_PROJECT.vercel.app`

## API Examples

### Health Check
```bash
curl http://localhost:3000/api/health
# { "ok": true }
```

### List Gallery
```bash
curl http://localhost:3000/api/library | jq . | head -20
```

### Plan a Mob (Free Mode)
```bash
curl -X POST http://localhost:3000/api/plan \
  -H "Content-Type: application/json" \
  -d '{"prompt": "A dark evil mage with purple robes"}'
```

Response:
```json
{
  "mode": "free",
  "archetype": "illager",
  "palette": "illager",
  "entity_name": "dark_mage",
  "palette_rgb_overrides": {
    "robe_dark": [64, 10, 80]
  },
  "notes": "Purple recoloring...",
  "llm_model": "openai/gpt-4o-mini"
}
```

### Plan a Remix (Constrained Mode)
```bash
curl -X POST http://localhost:3000/api/plan \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Make it look more ominous", "library_id": "lib_evil_evoker"}'
```

## Key Implementation Details

### API Base Path
- Modified `public/index.html` line 13: `window.__MODEL_MAKER_API__ = "";`
- This makes the React app use relative URLs (e.g., `/api/plan` instead of `http://127.0.0.1:8788/api/plan`)

### Gallery Data
- Hardcoded in `src/app/api/library/route.ts` (extracted from Python `gallery_library.py`)
- 6 vanilla archetypes + 9 concept remixes
- Each item has id, name, category, archetype, palette, bones, remix_hint

### LLM Planning
- Calls OpenRouter (not local LLM) via `/api/plan`
- Server-side API key (secure; client never sees it)
- Returns validated JSON with archetype, palette, entity_name, optional overrides
- Supports two modes:
  - **Free**: LLM chooses archetype + palette
  - **Constrained**: LLM only proposes entity_name + overrides (for remixing)

### Why Stub Generate?
- Vercel serverless can't run PIL/numpy/Three.js generation
- Real deployment would:
  1. Queue job to backend (e.g., Python on Railway)
  2. Poll `/api/jobs/{id}` for status
  3. Serve generated texture + geo from CDN/S3

## Troubleshooting

### OpenRouter API Key Not Working
- Verify key format: `sk-or-v1-...`
- Check Vercel environment variables (if deployed)
- Test via curl: `curl -H "Authorization: Bearer YOUR_KEY" https://openrouter.ai/api/v1/chat/completions`

### Build Failures
- Ensure Node.js 18+: `node --version`
- Delete `node_modules` and `.next`, then `npm install && npm run build`

### HTML Not Loading
- Check `public/index.html` exists
- Verify `window.__MODEL_MAKER_API__ = ""` on line 13
- Browser console should show React mounting to `<div id="root">`

## What's Next?

1. **Test locally**: Run `npm run dev` and try the UI
2. **Deploy**: Follow Vercel steps above
3. **Integrate textures**: Point `/api/generate` to a job queue + backend
4. **Add auth**: If needed, use Supabase or Auth0
5. **Add UI routes**: Additional pages for docs, gallery showcase, etc.

## File Locations

- **Source**: `/sessions/peaceful-charming-thompson/mnt/ModelMaker/site/`
- **Python reference**: `/sessions/peaceful-charming-thompson/mnt/ModelMaker/model_maker/`
  - `gallery_library.py` → gallery items
  - `llm_planner.py` → planning logic
  - `openrouter.py` → API client pattern
- **Backup site**: `/sessions/peaceful-charming-thompson/mnt/ModelMaker/site_backup/` (reference only)

---

**Ready to go!** After `npm install`, run `npm run dev` and open http://localhost:3000
