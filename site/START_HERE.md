# Start Here

Welcome! You now have a complete Next.js 16 site ready for deployment.

## What You Have

A Minecraft entity design tool with:
- Static React app (public/index.html) - no build needed
- TypeScript API routes for planning & gallery
- LLM integration via OpenRouter
- Vercel deployment ready

**Location**: `/sessions/peaceful-charming-thompson/mnt/ModelMaker/site/`

## First: Read This (2 minutes)

1. Read **SITE_READY.txt** at parent level (`../SITE_READY.txt`) for overview
2. This explains what was built + how it works

## Second: Setup (5 minutes)

```bash
cd /sessions/peaceful-charming-thompson/mnt/ModelMaker/site

# 1. Install dependencies
npm install

# 2. Configure environment
cp .env.example .env.local
# Edit .env.local and add your OpenRouter API key (from https://openrouter.ai)

# 3. Run dev server
npm run dev

# 4. Open browser
# http://localhost:3000
```

## Third: Test (2 minutes)

In another terminal:
```bash
./test-api.sh http://localhost:3000
```

All 5 tests should pass.

## Fourth: Deploy (10 minutes)

1. Push to GitHub
2. Connect to Vercel
3. Add OPENROUTER_API_KEY environment variable
4. Deploy!

## Documentation

### Quick Reference
- **SETUP_GUIDE.md** — Quick start + examples
- **README.md** — Full API documentation
- **CHECKLIST.md** — Pre-deployment checklist

### Deep Dive
- **ARCHITECTURE.md** — Design decisions + data flows
- **FILES.txt** — File structure reference

### For Testing
- **test-api.sh** — Automated endpoint tests

## API Endpoints

```
GET /api/health
  Simple health check

GET /api/library
  15 gallery items (vanilla + concept remixes)

POST /api/plan
  LLM-powered planning (free or constrained mode)
  Input: { prompt, library_id?, model? }
  Output: { archetype, palette, entity_name, palette_rgb_overrides?, notes }

POST /api/generate
  Validation stub (placeholder for job queue)
```

## Key Configuration

**public/index.html** line 13:
```javascript
window.__MODEL_MAKER_API__ = "";  // Uses relative paths (/api/*)
```

This is already set correctly. The React app will call `/api/plan`, `/api/library`, etc.

## OpenRouter API Key

1. Sign up at https://openrouter.ai (free)
2. Get your API key (starts with `sk-or-v1-`)
3. Add to `.env.local`:
   ```
   OPENROUTER_API_KEY=sk-or-v1-YOUR_KEY_HERE
   ```
4. Never commit `.env.local` to git (it's in .gitignore)

## Quick Verify

```bash
# Check all files exist
ls -la public/index.html src/app/api/*/route.ts

# Check API base is set correctly
grep "window.__MODEL_MAKER_API__" public/index.html

# Verify dependencies
cat package.json | grep -A 5 dependencies
```

## Troubleshooting

**"OPENROUTER_API_KEY not configured"**
- Check .env.local exists
- Check OPENROUTER_API_KEY is set
- Key format: sk-or-v1-...

**"React app not loading"**
- Check public/index.html exists
- Check browser console (F12) for errors
- Try clearing cache (Ctrl+Shift+Delete)

**"npm install fails"**
- Ensure Node 18+ (node --version)
- Try: rm -rf node_modules && npm install

## What's Next?

1. **Now**: npm install && npm run dev (try it locally)
2. **Soon**: Push to GitHub → connect Vercel → add API key → deploy
3. **Future**: Add job queue for full texture generation

## Need Help?

- **Setup issues?** → SETUP_GUIDE.md
- **How does it work?** → ARCHITECTURE.md
- **API details?** → README.md
- **Before deploy?** → CHECKLIST.md

---

**Ready?** Run `npm install` and then `npm run dev` !

