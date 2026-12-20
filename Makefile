.PHONY: setup test eval security all
PY ?= python3
VENV := .venv

setup:
	$(PY) -m venv $(VENV)
	$(VENV)/bin/pip install -q -r requirements-dev.txt

test: setup
	$(VENV)/bin/python -m pytest -q

# Needs GEMINI_API_KEY. Installs the full app requirements (large: sentence-transformers).
# Optional: LLM_MODEL to pick the model.
eval:
	$(PY) -m venv $(VENV)
	$(VENV)/bin/pip install -q -r requirements.txt
	$(VENV)/bin/python -m nftify_eval run

security:
	scripts/check_authors.sh
	gitleaks detect --source . --log-opts="--all" --redact --config .gitleaks.toml

all: test security
