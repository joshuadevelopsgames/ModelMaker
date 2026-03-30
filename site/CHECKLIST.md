# Pre-Deployment Checklist

## Before Running Locally

- [ ] Node.js 18+ installed (`node --version`)
- [ ] npm or pnpm available (`npm --version`)
- [ ] OpenRouter account created (https://openrouter.ai)
- [ ] OpenRouter API key available (starts with `sk-or-v1-`)

## Setup

- [ ] Read `SETUP_GUIDE.md` (5 min overview)
- [ ] Copy `.env.example` to `.env.local`
- [ ] Add `OPENROUTER_API_KEY=sk-or-v1-...` to `.env.local`
- [ ] Run `npm install` (30-60 sec)
- [ ] Verify no errors in terminal

## Testing Locally

- [ ] Run `npm run dev`
- [ ] Open http://localhost:3000 in browser
- [ ] See React app load with Tailwind styles
- [ ] Check browser console for errors (should be none)
- [ ] Run `./test-api.sh http://localhost:3000`
- [ ] All 5 API tests pass
- [ ] Try typing in UI → POST /api/plan works
- [ ] Review returned plan object (archetype, palette, entity_name)

## Code Review

- [ ] `public/index.html` line 13 has `window.__MODEL_MAKER_API__ = "";`
- [ ] `src/app/api/plan/route.ts` has OpenRouter call logic
- [ ] `src/app/api/library/route.ts` returns 15 gallery items
- [ ] `src/app/api/health/route.ts` is simple
- [ ] `src/app/api/generate/route.ts` is a stub (placeholder)
- [ ] TypeScript compiles without errors (`npm run build`)

## Deployment to Vercel

- [ ] Git initialized in site directory
- [ ] All files committed (`git status` shows clean)
- [ ] Pushed to GitHub (or GitLab, etc.)
- [ ] Vercel account created (https://vercel.com)
- [ ] Project imported from git repo
- [ ] Environment variable `OPENROUTER_API_KEY` added to Vercel
- [ ] Deployment succeeds (check Vercel dashboard)
- [ ] Site accessible at `https://YOUR_PROJECT.vercel.app`

## Production Testing

- [ ] Visit live site in browser
- [ ] See React app loads
- [ ] `GET /api/health` returns `{ ok: true }`
- [ ] `GET /api/library` returns gallery items
- [ ] `POST /api/plan` works with LLM (may take 1-3 seconds)
- [ ] Plan validation works (error on bad input)

## Monitoring

- [ ] Vercel dashboard shows deployments
- [ ] Environment variables secure (not visible in logs)
- [ ] No sensitive data in `.env.local` (kept local)
- [ ] `.gitignore` excludes `.env.local` ✓
- [ ] API calls logged (if desired, add logging to routes)

## Next Steps

- [ ] Plan backend integration (job queue + texture generation)
- [ ] Consider database (Supabase, Fauna, etc.) for user designs
- [ ] Add authentication (if needed)
- [ ] Set up monitoring (Vercel analytics, Sentry)
- [ ] Configure custom domain (if desired)

## Documentation

- [ ] README.md covers all APIs
- [ ] SETUP_GUIDE.md is clear and actionable
- [ ] ARCHITECTURE.md explains design
- [ ] FILES.txt is accurate
- [ ] DEPLOYMENT_SUMMARY.md at parent level
- [ ] This CHECKLIST.md included

## Final Steps Before Shipping

- [ ] All tests passing locally
- [ ] Build succeeds (`npm run build`)
- [ ] No console errors in browser (production)
- [ ] No console errors on Vercel
- [ ] API key works (test /api/plan with real prompt)
- [ ] Agree on OpenRouter pricing model (free tier / paid)
- [ ] Have runbook for troubleshooting

---

**Status**: Use this checklist before declaring "ready for production"
