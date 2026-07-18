# AI Research Agent — Frontend

A React + TypeScript + Tailwind CSS dashboard for the AI Research Agent, talking to the
`backend_api` FastAPI service over REST. No mock data — every page (Research, History,
Analytics, Settings) is wired to the real backend.

## Stack

React 18 · Vite · TypeScript · Tailwind CSS · React Router · Framer Motion · React Icons ·
Axios · React Hook Form · Recharts · Zustand

## Setup

```bash
cd frontend
npm install
cp .env.example .env   # set VITE_API_BASE_URL if your backend isn't on localhost:8000
npm run dev
```

Open http://localhost:5173. Make sure `backend_api` is running first (see the root
`README.md` → "Running the Web App").

## Folder Structure

```
src/
├── components/
│   ├── layout/        Sidebar, Navbar, Footer, ThemeToggle, Layout shell
│   ├── research/       Hero, ResearchForm, LoadingIndicator, SearchResultCard,
│   │                    ReportViewer, StatsPanel
│   ├── history/         HistoryCard
│   ├── analytics/       ChartCard, AnalyticsCharts (Recharts), StatCard
│   └── ui/               Button, Card, Badge, Modal, Skeleton
├── pages/                ResearchPage, HistoryPage, HistoryDetailPage,
│                          AnalyticsPage, SettingsPage, AboutPage, HelpPage
├── hooks/                useResearch, useHistory, useAnalytics, useSettings
├── services/             api.ts (Axios client, typed per backend endpoint)
├── context/              ThemeContext, ToastContext, UIStore, PreferencesStore
├── types/                TypeScript interfaces mirroring backend_api/schemas.py
└── utils/                parseReport.ts (splits report body into sections)
```

## What's real vs. what's local-only

- **Research, History, Analytics, Settings (backend section)**: 100% live data from
  `backend_api` — no hardcoded/mock values anywhere.
- **Theme, animations toggle, default provider/model/temperature**: stored in the
  browser's `localStorage` (via Zustand's `persist`) since there's no user-account system
  in the backend. These only prefill the research form — the backend's `.env` is never
  modified from the browser.
- **User avatar / "Guest" profile icon**: static UI chrome only, since there's no
  authentication backend. No fake user data (name, email, etc.) is displayed.

## Build

```bash
npm run build      # outputs to dist/
npm run preview    # preview the production build locally
```

## Notes on scope

A few items from a typical "premium SaaS" checklist were intentionally left out rather
than faked:
- **Notifications** — no backend event stream exists to populate this meaningfully.
- **Bookmarks / Saved Reports (separate from History)** — the backend doesn't currently
  distinguish "saved" from "history"; every run is already saved, so History covers this.
- **Search depth / max tokens controls** — not exposed by `backend_api` yet (see
  `backend_api/schemas.py`'s `ResearchRequest`); only `provider`, `model_name`, and
  `temperature` are wired end-to-end today.

Adding real functionality for any of these is straightforward — extend
`backend_api/schemas.py` + `backend_api/service.py`, then wire the matching UI control.
