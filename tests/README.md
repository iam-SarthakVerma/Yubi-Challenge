# Automated tests

The actual project test modules live in this directory. They cover API behavior,
adversarial transcripts, risk scoring, contextual interpretation, and safety invariants.

Run from the repository root:

```powershell
python -m pip install -r src/backend/requirements.txt
python -m pytest -q
```

The root `pyproject.toml` configures pytest to import the backend package from
`src/backend` and discover tests from this directory.

Run the suite inside the running backend container:

```powershell
docker compose exec backend pytest -q
```
