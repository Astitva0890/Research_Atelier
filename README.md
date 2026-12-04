# ResearchOS

ResearchOS is a source-grounded research assistant for discovering literature, asking research questions, and following the evidence. FastAPI serves the browser interface from `static/` and exposes the research API.

## Run locally

Create a virtual environment, install dependencies, and add a Groq API key to `.env`:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GROQ_API_KEY` in `.env`, then start the application:

```powershell
uvicorn main:app --reload
```

Open `http://localhost:8000`. FastAPI serves the static ResearchOS interface and API from the same application. API documentation is at `http://localhost:8000/docs`; health is at `/health`.

## Research features

- **Research chat (`POST /ask`)** searches the web, GitHub, and arXiv as needed, returns source links, and keeps conversational context per `thread_id`.
- **Evidence Field Atlas (`POST /literature-review`)** retrieves and ranks up to five arXiv records by topic overlap in their titles and abstracts. The review separates abstract evidence from interpretation, labels sample limits, lists GitHub topic-search results separately, and can be downloaded as Markdown.
- The landing-page paper fan is illustrative artwork. Its document layouts are not retrieved sources or research results.

The literature review is based on abstracts and metadata, not full-text analysis. The sample is small and search-dependent. GitHub results are related topic-search repositories unless a direct paper-to-repository relationship is established.

## Tests

Run the Python and browser-logic test suites with:

```powershell
python -m unittest discover -s tests
node --test tests/*.js
```

## Deployment

`render.yaml` installs `requirements.txt`, runs `uvicorn main:app`, and checks `/health`. The same FastAPI service hosts the static frontend and API.
