# Deployment Guide

This project has two parts that get deployed separately:

- **Backend** (FastAPI / Python, in `backend/`) → deployed to **Render**
- **Frontend** (React + Vite, in `frontend/`) → deployed to **Vercel**

Deploy the **backend first**, because the frontend needs the backend's public URL.

---

## Step 0 — Push your code to GitHub

Both Render and Vercel deploy from a Git repository.

1. Create a new repository on GitHub.
2. From the project root, push your code:
   ```bash
   git init
   git add .
   git commit -m "Prepare for deployment"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```

> Note: `frontend/.env` is intentionally **not** committed (it's in `.gitignore`).
> That's fine — production reads its URL from the Vercel dashboard instead.

---

## Step 1 — Deploy the backend to Render

1. Go to <https://render.com> and sign in with GitHub.
2. Click **New +** → **Web Service** and pick your repository.
3. Fill in the settings:

   | Setting             | Value                                              |
   | ------------------- | -------------------------------------------------- |
   | **Root Directory**  | `backend`                                          |
   | **Runtime**         | `Python 3`                                         |
   | **Build Command**   | `pip install -r requirements.txt`                  |
   | **Start Command**   | `uvicorn api:app --host 0.0.0.0 --port $PORT`      |
   | **Instance Type**   | `Free` (fine for a demo)                           |

   - `Root Directory = backend` tells Render the Python app lives in the `backend` folder.
   - `$PORT` is a port number Render provides automatically — don't hardcode it.

4. Click **Create Web Service** and wait for the build to finish (a few minutes).
5. When it's live, Render gives you a URL like:
   ```
   https://your-app.onrender.com
   ```
   Open it in a browser — you should see:
   ```json
   { "message": "Quantum Crypto System API is running" }
   ```
   **Copy this URL** — you'll need it for the frontend.

> Heads up: on Render's free tier the backend "sleeps" after inactivity, so the
> first request after a while can take ~30 seconds to wake up. That's normal.

---

## Step 2 — Deploy the frontend to Vercel

1. Go to <https://vercel.com> and sign in with GitHub.
2. Click **Add New… → Project** and import your repository.
3. Configure the project:

   | Setting              | Value      |
   | -------------------- | ---------- |
   | **Root Directory**   | `frontend` |
   | **Framework Preset** | `Vite`     |
   | **Build Command**    | `npm run build` (default) |
   | **Output Directory** | `dist` (default) |

4. Expand **Environment Variables** and add:

   | Name            | Value                              |
   | --------------- | ---------------------------------- |
   | `VITE_API_URL`  | `https://your-app.onrender.com`    |

   Use the exact Render URL from Step 1 (no trailing slash).

5. Click **Deploy**. After it finishes, Vercel gives you a URL like
   `https://your-project.vercel.app` — that's your live app. 🎉

> If you ever change the backend URL, update `VITE_API_URL` in Vercel and
> **redeploy** the frontend (environment variables are baked in at build time).

---

## Environment variables at a glance

| Where               | Variable        | Value                              |
| ------------------- | --------------- | ---------------------------------- |
| Local (`frontend/.env`) | `VITE_API_URL` | `http://127.0.0.1:8000`         |
| Vercel (production) | `VITE_API_URL`  | `https://your-app.onrender.com`    |

---

## Running locally (unchanged)

Local development still works exactly as before.

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn api:app --reload
```
Runs on <http://127.0.0.1:8000>.

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```
Runs on <http://localhost:5173> and talks to the local backend via `frontend/.env`.

---

## Troubleshooting

- **Frontend loads but every card shows a server error** → `VITE_API_URL` is
  wrong or missing on Vercel, or the Render backend is still waking up. Check the
  URL and try again after ~30 seconds.
- **CORS error in the browser console** → the backend already allows all origins
  (`allow_origins=["*"]` in `backend/api.py`), so this usually means the frontend
  is pointing at the wrong URL.
- **Render build fails** → confirm **Root Directory** is `backend` so it can find
  `requirements.txt`.
