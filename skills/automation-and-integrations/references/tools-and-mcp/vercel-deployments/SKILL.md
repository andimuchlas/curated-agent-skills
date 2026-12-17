---
name: vercel-deployments
description: Deploys and operates projects on Vercel with the CLI (link, env pull, preview and production deploys, promote, rollback), vercel.json configuration, per-environment env vars, custom domains, and build/function troubleshooting. Use when asked to "deploy to Vercel", "set up vercel.json", "add an env var for preview/production", "roll back production", "promote a preview", "connect a custom domain", "deploy from CI", or when a Vercel build or function fails.
---

# Vercel Deployments

## Contents
- Overview
- When to Use / NOT
- Workflow
- CI Deploys
- vercel.json Essentials
- Environment Variables
- Domains
- Functions: Limits Awareness
- Build Troubleshooting
- Checklist
- Pitfalls

## Overview
Every push or `vercel` run creates an immutable deployment with its own URL. "Production" is just the deployment currently assigned to the production domains, which is why promote and rollback are instant: they reassign domains, they do not rebuild.

## When to Use / NOT
Use for frontend frameworks (Next.js, Astro, SvelteKit, Vite SPA), static sites, and light API routes/cron.

Do NOT use (or flag the trade-off) for long-running workers, WebSocket servers, heavy CPU jobs, or stateful processes; put those on a container/VM platform and call them from Vercel.

## Workflow
1. Install and authenticate: `npm i -g vercel`, `vercel login`.
2. Link the directory to a project: `vercel link` (writes `.vercel/project.json`; keep `.vercel` in `.gitignore`). In monorepos, link from the app directory and set the Root Directory in project settings.
3. Pull env for local work: `vercel env pull .env.local` (development env by default). Run locally with your framework's dev server or `vercel dev`.
4. Preview deploy: `vercel` (or push a non-production branch when Git is connected). Share the printed URL for QA.
5. Production deploy: `vercel --prod` (or merge to the production branch).
6. Verify: `vercel inspect <url>` for status/metadata, `vercel inspect <url> --logs` for build logs, `vercel logs --deployment <url>` for runtime logs (CLI v64+ queries a time window: add `--since 1h`, `--query 'level:error'`; the old positional deployment argument and `--follow` streaming are deprecated).
7. Recover: `vercel rollback` (previous production) or `vercel rollback <url>`; re-promote a good deployment with `vercel promote <url>`. Hobby can roll back only to the immediately previous production deployment; Pro/Enterprise can pick any deployment that was ever aliased to production (and not yet deleted by retention).

Staged production release: `vercel --prod --skip-domain` builds with production env but does not take traffic; smoke-test its URL, then `vercel promote <url>`.

After an Instant Rollback, new production deployments are not auto-assigned to the domains until you undo the rollback by promoting a deployment (`vercel promote <url>` or the Manage button on the production tile), which re-enables auto-assignment. Check the dashboard if a fresh deploy "did not go live".

## CI Deploys
Use a token and the prebuilt flow so the CI build is exactly what ships:
```bash
# env: VERCEL_TOKEN, VERCEL_ORG_ID, VERCEL_PROJECT_ID (from .vercel/project.json)
vercel pull --yes --environment=production --token "$VERCEL_TOKEN"
vercel build --prod --token "$VERCEL_TOKEN"
vercel deploy --prebuilt --prod --token "$VERCEL_TOKEN"
```
For previews drop `--prod` and use `--environment=preview`. Do not combine CI deploys with Git-integration auto-deploys for the same branch unless you want two builds; disable one.

## vercel.json Essentials
Only add what the framework does not already handle.
```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "cleanUrls": true,
  "trailingSlash": false,
  "redirects": [
    { "source": "/old-blog/:slug", "destination": "/blog/:slug", "permanent": true }
  ],
  "rewrites": [
    { "source": "/api/:path*", "destination": "https://api.example.com/:path*" },
    { "source": "/(.*)", "destination": "/index.html" }
  ],
  "headers": [
    {
      "source": "/assets/(.*)",
      "headers": [{ "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }]
    }
  ],
  "functions": {
    "api/**/*.ts": { "memory": 1024, "maxDuration": 30 }
  },
  "regions": ["iad1"],
  "crons": [{ "path": "/api/cron/daily", "schedule": "0 6 * * *" }]
}
```
- The SPA catch-all rewrite is for plain Vite/CRA builds only; never add it to Next.js.
- Pin `regions` near your database; a far-away region adds latency to every query.
- `buildCommand`, `installCommand`, `outputDirectory`, and `framework` override project settings when auto-detection is wrong.
- Cron routes are plain GET endpoints; verify a secret (e.g. compare `Authorization` with `CRON_SECRET`) so the public can't trigger them.

## Environment Variables
Three environments: Production, Preview, Development. Each var is set per environment.
```bash
vercel env add DATABASE_URL production      # prompts for the value
vercel env add DATABASE_URL preview         # optionally append a git branch to scope it
vercel env ls
vercel env rm DATABASE_URL preview
vercel env pull .env.local --environment=preview
```
- Env changes apply only to new deployments; redeploy after changing them.
- Client-exposed vars (`NEXT_PUBLIC_*`, `VITE_*`) are inlined at build time, so they are baked into that deployment.
- Use system vars for environment-aware code: `VERCEL_ENV` (`production`/`preview`/`development`), `VERCEL_URL` (deployment host, no protocol), `VERCEL_GIT_COMMIT_SHA`.
- Previews should point to non-production databases and test API keys.

## Domains
1. `vercel domains add example.com` (or add it in Project -> Settings -> Domains).
2. Set the DNS records the dashboard shows: typically an A record for the apex and a CNAME for `www`/subdomains. Use the exact values displayed for the project.
3. Choose a canonical host and redirect the other (apex <-> www).
4. Certificates are issued automatically once DNS resolves; propagation can take time.
5. `vercel alias set <deployment-url> <custom-domain>` pins a specific deployment to a domain (useful for staging hosts).

Preview deployments may sit behind Deployment Protection. For automated tests use the "Protection Bypass for Automation" secret sent as the `x-vercel-protection-bypass` header.

## Functions: Limits Awareness
Limits depend on plan and change over time; confirm in the current docs before designing around them.
- Request/response body for functions is capped (about 4.5 MB): upload large files directly to storage (signed URLs), not through a function.
- `maxDuration` is plan-capped; long jobs belong in a queue/background worker.
- Prefer the Node.js runtime: Vercel now recommends migrating functions from Edge to Node.js (both run on Fluid compute), and Next.js 16.3 deprecates `runtime = 'edge'`. If you keep Edge: Web APIs only, no `fs`, no native Node modules, smaller bundle limits.
- Functions are stateless: no in-memory sessions, no writing to the deployment filesystem except `/tmp` scratch.
- Bundle size: avoid importing whole SDKs into every route; check function size in build output.

## Build Troubleshooting
Read the build log first (`vercel inspect <url> --logs`). Common causes:

| Symptom | Likely fix |
| --- | --- |
| "No Output Directory named ... found" | Set `outputDirectory` / framework preset to what the build actually emits (`dist`, `build`, `out`) |
| Works locally, module not found on Vercel | Case-sensitive import paths on Linux, or a package used but never added to `package.json` |
| Wrong Node version | Set `engines.node` in `package.json` or project Node.js setting |
| Lockfile/package manager mismatch | Commit exactly one lockfile; Vercel picks the manager from it |
| Monorepo builds wrong app | Set Root Directory; link from the app folder |
| Build needs secret that is undefined | Var not set for that environment (Preview vs Production) |
| 404 on refresh in SPA | Missing catch-all rewrite to `/index.html` |

Reproduce locally with `vercel build` (uses pulled project settings) before guessing.

## Checklist
- [ ] `.vercel/` and `.env*` ignored by git.
- [ ] Env vars set for every environment that needs them; previews use non-prod resources.
- [ ] Framework preset, root, and output directory correct.
- [ ] Function region near data; durations and payloads within plan limits.
- [ ] Cron and webhook routes authenticate callers.
- [ ] Production rollback target known (`vercel ls` shows recent deployments).
- [ ] Custom domain canonical host and redirect configured.

## Pitfalls
- Changing an env var and expecting the live site to change without redeploying.
- Using `VERCEL_URL` as the public canonical URL; it is the per-deployment host. Configure your own site URL var for production.
- Treating preview URLs as private; they are reachable unless protection is enabled.
- Large catch-all rewrites shadowing `/api` routes; order rules from specific to general.
- Caching personalized responses with `s-maxage`; only cache responses identical for every user.
