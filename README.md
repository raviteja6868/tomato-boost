# Tomato Boost analysis and analyst

## Run
    docker build -t tomato . && docker run -p 8000:8000 -e ANTHROPIC_API_KEY=... tomato
The image downloads the dataset, builds the star schema and runs its tests. No data is stored in the repo.

Without Docker: `pip install -r requirements.txt && python fetch.py && python build.py && uvicorn app.main:app`

## Deploy (Render)
New Web Service, connect this repo, runtime Docker, add the secret ANTHROPIC_API_KEY. Optional: MODEL.

## Test the analyst
    python eval/run.py https://your-app-url
20 cases: 16 with gold SQL (1% tolerance), 4 that must be refused or queried back.
**LLM accuracy: not yet measured.** The 15 brief questions are served from semantic/verified.yml and are not part of these 20.

## Analysis
    python questions.py && python analysis.py && python rca.py && python sens.py && python readout.py && python memo.py
Definitions: docs/decisions.md, semantic/metrics.yml, docs/data_dictionary.md.

## Limits
No login: any visitor can see any restaurant's view, and /api/ask has no rate limit (set a spend cap on the API key).
Budget optimiser and forecast are not built. Alerts use a fixed 8% payment-failure threshold.
