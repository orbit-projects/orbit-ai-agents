# Contributing to Orbit AI Agents

Read the [project overview](README.md) and [architecture guide](docs/architecture.md) before changing public behavior. Keep changes within this repository's ownership boundary.

## Development

Follow the [development and release guide](docs/development.md) for supported Python versions,
quality gates, dispatch security expectations, and release evidence. From the workspace root,
install the sibling contracts package and this package's development tools:

```bash
python -m pip install -e ./orbit-ai -e ./orbit-ai-security -e './orbit-ai-agents[dev]'
```

Then run from this repository:

```bash
python -m pytest
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy
python -m build
pip-audit --skip-editable --progress-spinner off
```

Default tests must use deterministic fakes and local clients. Tests that need credentials, external providers, large model downloads, or paid services must be opt-in and documented.

## Pull requests

Explain the affected contract, security and operational implications, and exact checks run. Update the changelog and nearest user guide when behavior changes. Never include credentials, private prompts, customer data, or generated model files.
