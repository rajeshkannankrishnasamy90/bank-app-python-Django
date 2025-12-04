% Architecture — FinanceTools
% Team Demo

# Architecture

## Overview

- Django MVC (MTV) pattern: models, templates, views
- `finance_tools.py` contains stateless calculators used by tools
- ML model is stored under `ml/outputs/` and optionally loaded into memory at startup

---

## Components

- `bankapp` — app with models, views, templates
- `templates/bankapp` — UI
- `ml` — scripts and model artifacts

---

## Demo steps

- Walk through the codebase, pointing to models and views

---

## Notes

- Draw attention to how Chart.js is used in the dashboard and how transactions are converted to JSON
