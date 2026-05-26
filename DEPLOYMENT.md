# Deployment Guide — Vercel (frontend) + Render (backend)

## Architecture

```
Browser
  │
  ├─ Static files (HTML/JS/CSS)
  │     └── Vercel CDN  (phases/p6_web_ui/)
  │
  └─ API calls (https://your-api.onrender.com/api/v1/...)
        └── Render Web Service  (FastAPI + SQLite)
                └── OpenAI / Groq  (external)
```

The frontend and backend are deployed independently. The Vite build bakes the
Render URL into the JS bundle via `VITE_API_URL`.

---

## Prerequisites

- GitHub account with this repo pushed to a repository
- [Render](https://render.com) account (free tier is fine)
- [Vercel](https://vercel.com) account (free tier is fine)
- An OpenAI API key (`sk-...`) **or** a Groq API key (`gsk_...`)

---

## Step 1 — Push to GitHub

```bash
cd /path/to/Project-Zomato

git init
git add .
git commit -m "Initial commit"
```

Create an empty repo on GitHub (do **not** tick "Add README"), then:

```bash
git remote add origin https://github.com/YOUR_USERNAME/project-zomato.git
git branch -M main
git push -u origin main
```

---

## Step 2 — Deploy the backend on Render

### 2a. Create a new Web Service

1. Go to [render.com/dashboard](https://dashboard.render.com) → **New +** → **Web Service**
2. Connect your GitHub account if prompted, then select the `project-zomato` repo
3. Fill in the form:

   | Field | Value |
   |-------|-------|
   | **Name** | `zomato-api` (or anything you like) |
   | **Region** | Oregon (US West) or closest to you |
   | **Branch** | `main` |
   | **Runtime** | **Docker** |
   | **Dockerfile path** | `./Dockerfile` |
   | **Instance type** | Free |

4. Click **Create Web Service** — the first build will take ~5 minutes.

### 2b. Set environment variables

In your Render service dashboard → **Environment** tab → **Add Environment Variable**:

| Key | Value |
|-----|-------|
| `LLM_PROVIDER` | `openai` (or `groq`) |
| `OPENAI_API_KEY` | your OpenAI key (or use `GROQ_API_KEY`) |
| `LLM_MODEL` | `gpt-4o-mini` (or `llama-3.3-70b-versatile` for Groq) |
| `CORS_ORIGINS` | `https://your-app.vercel.app` ← fill in after Step 3 |
| `LOG_LEVEL` | `INFO` |

> **Note:** `CORS_ORIGINS` can't be set until you know your Vercel URL.
> Set it to a placeholder for now and update it in Step 4.

### 2c. Note your Render URL

Once the build succeeds, Render shows your URL at the top of the dashboard:
```
https://zomato-api.onrender.com
```
Copy it — you'll need it in the next step.

### 2d. Verify the backend

```
https://zomato-api.onrender.com/api/v1/health
```
Should return:
```json
{"status": "ok", "phase": 5, ...}
```

---

## Step 3 — Deploy the frontend on Vercel

### 3a. Import the project

1. Go to [vercel.com/new](https://vercel.com/new) → **Import Git Repository**
2. Select the `project-zomato` repo

### 3b. Configure the project

| Field | Value |
|-------|-------|
| **Framework Preset** | Vite |
| **Root Directory** | `phases/p6_web_ui` |
| **Build Command** | `npm run build` |
| **Output Directory** | `dist` |

### 3c. Add environment variable

Under **Environment Variables** (before clicking Deploy):

| Key | Value |
|-----|-------|
| `VITE_API_URL` | `https://zomato-api.onrender.com` ← your Render URL from Step 2c |

### 3d. Deploy

Click **Deploy**. Vercel builds in ~1 minute and gives you a URL:
```
https://project-zomato.vercel.app
```

---

## Step 4 — Update CORS on Render

Now that you have your Vercel URL, go back to Render:

**Service → Environment → `CORS_ORIGINS`** → set to:
```
https://project-zomato.vercel.app
```

Click **Save Changes** — Render will redeploy automatically (~2 minutes).

Your app is now fully deployed. Test it end-to-end at your Vercel URL.

---

## Local Development

No environment variables needed for normal dev — Vite proxies API calls automatically.

```bash
# Terminal 1 — backend
cd /path/to/Project-Zomato
backend/venv/bin/uvicorn backend.app.main:app --port 8000 --reload

# Terminal 2 — frontend
cd phases/p6_web_ui
npm run dev
```

Open `http://localhost:5173`. The Vite proxy forwards `/api/*` to `:8000`.

If you want to use a real LLM during dev, create `backend/.env`:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
```

---

## Redeployment

| Trigger | What happens |
|---------|-------------|
| Push to `main` | Render rebuilds the Docker image; Vercel rebuilds the JS bundle |
| Change env var in Render | Render redeploys automatically |
| Change env var in Vercel | Vercel does **not** auto-redeploy — go to Deployments → Redeploy |

---

## Troubleshooting

**CORS error in browser console**
- Check `CORS_ORIGINS` in Render matches your exact Vercel URL (no trailing slash)
- After changing it, wait for Render to redeploy

**"No restaurants match" / 500 error**
- Check Render logs (dashboard → Logs tab)
- Verify `OPENAI_API_KEY` / `GROQ_API_KEY` is set and valid

**Render service cold-start (free tier)**
- The free tier spins down after 15 min of inactivity; first request takes ~30 seconds
- Upgrade to the Starter plan ($7/mo) to keep it always-on

**Vercel build fails**
- Make sure **Root Directory** is set to `phases/p6_web_ui` in Vercel project settings
- Make sure `VITE_API_URL` env var is set before building
