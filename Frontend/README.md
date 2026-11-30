# AI Interview Prep

A responsive React + Vite interview-practice app with a landing page, interview setup, one-question-at-a-time practice, answer feedback, session results, and interview history. Interview questions and answer evaluations are requested from the FastAPI backend.

## Run locally

```bash
npm install
npm run dev
```

Set the backend URL in `.env.local` before starting Vite:

```env
VITE_API_URL=https://your-backend.onrender.com
```

Copy `.env.example` to `.env.local` and set `VITE_API_URL` to your local or deployed FastAPI base URL. Restart the Vite dev server after changing the environment file.

## Validate

```bash
npm run lint
npm run build
```
