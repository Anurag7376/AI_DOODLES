# Pharma AI Agent

A two-tier system for evidence-based pharma research. The FastAPI backend orchestrates multiple domain agents (claims extraction, validation, conflicts, safety, clinical trials, mechanisms, composition inference) and returns explainable scores. The Next.js frontend visualizes those scores, mechanisms, compositions, and explanations with a guided pipeline UI.

## Features

- Scientific signal extraction: detects enzyme inhibition, pathways, therapeutic effects, and clinical references from PubMed abstracts.
- Evidence-weighted scoring: efficacy, safety, and clinical scores combine into a final score with missing-data penalties and confidence calculation.
- Mechanism + composition: infers plausible mechanisms (e.g., COX inhibition) and likely compound/class for known queries.
- Safety + clinical context: pulls adverse events (OpenFDA) and clinical phase signals (ClinicalTrials.gov) for confidence adjustments.
- Explainability: returns structured reasons, warnings, and sources (“Why this result?” panel in UI).
- Frontend dashboard: pipeline view, score cards, mechanisms, composition block, and warnings for low-confidence/missing data.

## Project structure

- `backend/`: FastAPI app, agents, services, SQLite persistence.
- `frontend/`: Next.js 16 app with Tailwind 4, Zustand store, dashboard components.
- `shared/`: placeholder for shared assets.

## Backend setup (FastAPI)

1. **Python version**: use Python 3.11+ (project venv `pharma_env/` is present; you can reuse or create a new venv).
2. **Install deps**
   ```bash
   cd backend
   python -m venv .venv  # optional if you prefer a fresh env
   .venv/Scripts/activate  # or source .venv/bin/activate on macOS/Linux
   pip install -r requirements.txt
   ```
3. **Run API**
   ```bash
   uvicorn app.main:app --reload
   ```
   FastAPI docs available at http://127.0.0.1:8000/docs.
4. **Key endpoints**
   - `POST /research`: `{ "query": "aspirin" }` → returns claims, conflicts, safety, clinical_trials, mechanisms, composition, scores, confidence, explanation.
   - `POST /run-test-agent`: legacy demo endpoint.
5. **Data/storage**
   - SQLite DB: `backend/pharma.db` (auto-created).
   - Memory cache: `backend/memory_store.json` stores recent runs (ignored by git).

## Backend logic highlights

- **Extraction** (`app/services/extraction_service.py`): pattern-based signals (mechanism, enzyme, pathway, effect, clinical) with evidence hints and per-claim confidence.
- **Validation** (`app/agents/validation_agent.py`): scores claims and splits valid vs weak.
- **Conflicts** (`app/agents/conflict_agent.py`): simple contradiction detection.
- **Safety** (`app/agents/safety_agent.py` / `side_effect_agent.py`): OpenFDA adverse events → risk score and severity.
- **Clinical** (`app/agents/clinical_agent.py`): ClinicalTrials.gov phases → evidence score.
- **Mechanism** (`app/services/mechanism_analyzer.py`): infers pathways (e.g., COX, prostaglandin, NF-kB, kinase).
- **Composition** (`app/agents/composition_agent.py`): infers compound/class from query + claims (aspirin → acetylsalicylic acid / NSAID / COX inhibitor).
- **Scoring** (`app/agents/research_agent.py`):
  - `efficacy_score` via mechanistic/clinical terms.
  - `safety_score = 1 - risk_score` (risk from OpenFDA).
  - `clinical_score` from trial evidence.
  - Final score blends efficacy (0.45), clinical (0.35), safety (0.20) with penalties for missing clinical data.
  - Confidence = min(1.0, len(valid_claims)*0.2 + clinical_score*0.4 + (1 - risk_score)\*0.4) with penalties for missing clinical/safety data.
  - Explanation includes reasons, warnings, and sources.

## Frontend setup (Next.js)

1. **Node**: use Node 18+.
2. **Install deps**
   ```bash
   cd frontend
   npm install
   ```
3. **Run dev server**
   ```bash
   npm run dev
   ```
   App serves at http://localhost:3000 and calls backend at http://127.0.0.1:8000.
4. **Build/production**
   ```bash
   npm run build
   npm start
   ```

## Frontend highlights

- Components: dashboard cards for efficacy/safety/clinical, mechanism chips, composition block, confidence badge, and warning banner when data is insufficient.
- Explainability tab: shows reasons (`explanation.why`), sources (`based_on`), warnings, mechanisms, and composition.
- Pipeline UI: simulates node progression while backend executes single request.

## Environment and configuration

- CORS is open by default (`allow_origins=['*']`). Adjust in `app/main.py` for production.
- Backend database URL is set to SQLite in `app/core/config.py`. For Postgres, update `DATABASE_URL` and `engine` connect args.
- API base URL in frontend: `frontend/src/lib/api.ts` (default `http://127.0.0.1:8000`).

## Testing / checks

- Backend: add pytest for agent services (not included yet). Minimal smoke test: POST /research with a known drug and verify non-zero scores and explanations.
- Frontend: `npm run lint`.

## Deployment notes

- Keep `backend/pharma.db` and `backend/memory_store.json` out of version control (see `.gitignore`).
- For containerization, add a root Dockerfile/docker-compose tying uvicorn service and Next.js. Not provided yet.

## Troubleshooting

- If `npm run dev` fails, ensure Node 18+ and reinstall deps.
- If `uvicorn` fails on missing packages, reinstall with `pip install -r requirements.txt` and verify the virtual environment is active.
- If scores return zero, verify OpenFDA/ClinicalTrials connectivity and that the query has PubMed hits.
