# MMX — Production Deployment Guide

## 1. Backend Deployment (FastAPI + SQLite)
Host `backend/` on a Python 3.11+ service (Render, Railway, Fly.io, or Docker/VM with persistent disk for `data/mmx_sessions.db`):

1. Copy `backend/.env.example` to `backend/.env` (or configure environment variables in your host):
   - `MMX_AUTH_SECRET`: 64-character random hex secret for JWT signing.
   - `MMX_ALLOWED_ORIGINS`: Comma-separated production frontend origins (e.g. `https://mmx-rehab.vercel.app`).
   - `SUPABASE_URL` & `SUPABASE_PUBLISHABLE_KEY`: From your Supabase project settings.
2. Start Uvicorn behind HTTPS reverse proxy:
   ```bash
   uvicorn backend.api.main:app --host 0.0.0.0 --port 8000
   ```
3. **Security & Headers:** `backend/api/main.py` automatically loads `backend/.env`, enforces sliding-window rate limiting, and adds `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Cache-Control: no-store` on `/auth/*`, and `Strict-Transport-Security` over HTTPS.

## 2. Frontend Deployment (React + Vite)
Host `frontend/` on Vercel, Netlify, or Cloudflare Pages:

1. Build command: `npm run build` (outputs to `frontend/dist`).
2. Configure environment variables (see `frontend/.env.example`):
   - `VITE_API_BASE_URL`: Your HTTPS FastAPI backend URL (e.g. `https://api.mmx-rehab.com`).
   - `VITE_SUPABASE_URL`: Your Supabase project URL.
   - `VITE_SUPABASE_PUBLISHABLE_KEY`: Your Supabase publishable/anon key.

## 3. Supabase Auth Production Configuration
Before opening the hosted link to users:
1. **Authentication → URL Configuration:**
   - Set **Site URL** to your production frontend URL (e.g. `https://mmx-rehab.vercel.app`).
   - Add your production URL (`https://mmx-rehab.vercel.app/**`) to **Redirect URLs**.
2. **Authentication → SMTP Settings & Templates:**
   - Keep your Gmail Custom SMTP enabled and `{{ .Token }}` in **Confirm signup** so 6-digit OTP verification works reliably without hitting the 2/hour default mailer cap.
