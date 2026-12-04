# Repository Guidelines

## Project Structure

This repository is a Python research assistant. `main.py` exposes the FastAPI `/ask` and `/literature-review` endpoints and serves the static browser frontend in `static/`. `agent.py` configures the LangGraph agent and shared research tools. Dependencies are listed in `requirements.txt`; tests are in `tests/`.

## Build, Test, and Development

Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set `GROQ_API_KEY` in a local `.env` file (keep it out of version control). Run the application:

```powershell
uvicorn main:app --reload
```

The browser UI is available at `http://localhost:8000`, and API docs at `http://localhost:8000/docs`. Run Python tests with `python -m unittest discover -s tests` and browser-logic tests with `node --test tests/*.js`. For UI changes, run FastAPI and verify the affected interaction in a browser.

## Coding Style and Naming

Follow the existing Python style: four-space indentation, `snake_case` for modules, functions, and variables, and `PascalCase` for Pydantic models. Keep FastAPI request and response schemas in `main.py`, agent/tool logic in `agent.py`, and browser presentation logic in `static/`. Add dependencies to `requirements.txt` when introducing them.

## Testing Guidelines

For API changes, check valid and invalid `/ask` requests and the affected `/literature-review` behavior, including thread ID behavior where relevant. For UI changes, run FastAPI and verify the affected browser interaction. Add focused automated tests using descriptive `test_*.py` or `test_*.js` names.

## Commits and Pull Requests

Recent commits use short, imperative subjects (for example, “Add conversational memory with MemorySaver and Pydantic validation”). Keep commits focused and describe the change in that style. Pull requests should explain the user-visible or API impact, list verification performed, link related issues when available, and include screenshots for UI changes.

## Security and Configuration

Never commit `.env`, API keys, or other credentials. Use `.env` for local secrets and update `.gitignore` if adding generated files or local configuration that should remain untracked.
