# Environment

Python environment for the checks in this package. CPU only, no network access needed after install.

On a fresh machine with uv installed:

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Without uv: `python3.13 -m venv .venv && .venv/bin/pip install --require-hashes -r requirements.lock.txt`.

Files: pyproject.toml (direct pins), uv.lock (full resolution), requirements.lock.txt (pip export with hashes). The .venv directory is local and not part of the package.
