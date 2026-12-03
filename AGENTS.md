# Repository Guidelines

## Project Structure

This repository is a small Python research assistant. `main.py` exposes the FastAPI `/ask` endpoint, `agent.py` configures the LangGraph agent and research tools, and `streamlit_app.py` contains the UI. Shared visual tokens live in `theme_tokens.py`; Streamlit settings are in `.streamlit/config.toml`. Dependencies are listed in `requirements.txt`. There is currently no dedicated test directory.

## Build, Test, and Development

Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set `GROQ_API_KEY` in a local `.env` file (keep it out of version control). Run the API and UI in separate terminals:

```powershell
uvicorn main:app --reload
streamlit run streamlit_app.py
```

The API docs are available at `http://localhost:8000/docs`. No build or automated test command is configured; when changing behavior, manually check the relevant endpoint or UI flow.

## Coding Style and Naming

Follow the existing Python style: four-space indentation, `snake_case` for modules, functions, and variables, and `PascalCase` for Pydantic models. Keep FastAPI request and response schemas in `main.py`, agent/tool logic in `agent.py`, and presentation logic in the Streamlit files. Add dependencies to `requirements.txt` when introducing them.

## Testing Guidelines

There is no established test framework or coverage requirement in this repository. For API changes, check valid and invalid `/ask` requests, including thread ID behavior where relevant. For UI changes, run Streamlit and verify the affected interaction. Add focused automated tests if introducing a test suite, using descriptive `test_*.py` names.

## Commits and Pull Requests

Recent commits use short, imperative subjects (for example, “Add conversational memory with MemorySaver and Pydantic validation”). Keep commits focused and describe the change in that style. Pull requests should explain the user-visible or API impact, list verification performed, link related issues when available, and include screenshots for UI changes.

## Security and Configuration

Never commit `.env`, API keys, or other credentials. Use `.env` for local secrets and update `.gitignore` if adding generated files or local configuration that should remain untracked.
