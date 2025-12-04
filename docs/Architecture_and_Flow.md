# FinanceTools — Architecture & Main Flows

This document describes the high-level architecture, data model, and main request/user flows for the FinanceTools (banking) Django application. It includes mermaid diagrams you can preview in VS Code or at https://mermaid.live.

## Project layout (high level)

- `manage.py` — Django CLI
- `banking_project/` — Django project settings & URLs
- `bankapp/` — Main application containing models, views, forms, templates, and tests
- `templates/bankapp/` — HTML templates
- `ml/` — ML scripts and saved model artifact (`ml/outputs/model.joblib`)
- `finance_tools.py` — Shared finance calculator utilities used by views and tests

## Technologies

- Python 3.13, Django 5.x
- SQLite for development (configured by Django settings)
- scikit-learn, pandas, joblib for the loan prediction model
- Bootstrap 5 + Chart.js for UI and charts
- Dockerfile and docker-compose for containerization (optional)

## Data model (core)

- User (Django's auth User)
- Account
  - user (FK to User)
  - balance (Decimal)
  - created_at
- Transaction
  - account (FK to Account)
  - amount (Decimal)
  - type ("deposit" or "withdraw")
  - balance_after (Decimal)
  - timestamp

## Main components

- `bankapp/models.py` — Account and Transaction logic (deposit/withdraw are atomic and quantize decimals)
- `bankapp/forms.py` — Register, Deposit, Withdraw forms
- `bankapp/forms_loan.py` — LoanEstimateForm (used by ML prediction view)
- `bankapp/views.py` — Views for authentication, account operations, and 10 finance tools (EMI, SIP, FD, RD, retirement, home-loan, credit-card, tax, budget, net-worth). Also contains the loan-estimate view which loads `ml/outputs/model.joblib` if available.
- `finance_tools.py` — Pure-Python financial calculators (used by views and unit tests)
- `ml/generate_and_train.py` — Synthetic-data trainer that builds and saves a scikit-learn pipeline to `ml/outputs/model.joblib`.

## Security & auth

- Uses Django's built-in authentication with secure password hashing
- Views that manipulate user data or show account info are decorated with `@login_required`
- For production: move SECRET_KEY and DEBUG into environment variables; configure allowed hosts and use HTTPS behind a web server (Gunicorn + Nginx or ASGI server).

## Main request flows

### 1) Registration & Account creation

```mermaid
flowchart LR
  A[User -> Register page] --> B[POST register form]
  B --> C{Form valid?}
  C -- No --> A
  C -- Yes --> D[Create User]
  D --> E[Create Account with balance=0]
  E --> F[Login user and redirect to Dashboard]
```

### 2) Deposit / Withdraw

```mermaid
sequenceDiagram
  participant U as User (browser)
  participant S as Django app (views)
  participant DB as Database

  U->>S: POST /deposit/ with amount
  S->>DB: Update Account.deposit(amount) (atomic)
  DB-->>S: OK
  S->>DB: Create Transaction record
  S-->>U: Redirect to /dashboard/ (200)

  U->>S: POST /withdraw/ with amount
  S->>DB: Try Account.withdraw(amount)
  DB-->>S: Success or raise Exception (insufficient funds)
  S->>DB: Create Transaction record (if success)
  S-->>U: Redirect or show error
```

### 3) Loan prediction (ML model)

```mermaid
flowchart TD
  U[User] -->|Access form| S[Loan Estimate Page]
  S -->|POST form| V[View validates form]
  V -->|Model loaded?| M{CACHED_LOAN_MODEL}
  M -- Yes --> P[Create DataFrame and call MODEL.predict()]
  M -- No --> P2[Return model not available message]
  P --> R[Prediction returned to user]
```

## Deployment notes

- For local development, run via the project's virtualenv:

```powershell
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

- For production, containerize the app with the provided `Dockerfile` and run behind Gunicorn + Nginx, or deploy to AWS ECS Fargate using ECR for the image and RDS for the DB. Persist media/static files to S3. Store `ml/outputs/model.joblib` in S3 or bake it into the container image.

## Diagrams

Inline diagrams are available above. To render the mermaid diagrams, either use a Mermaid preview plugin in VS Code or paste the code into https://mermaid.live.

## Next improvements (suggested)

- Move loan model loading into `AppConfig.ready()` for deterministic startup and improved error reporting.
- Add CI smoke-tests that assert each tool URL returns 200 (prevents TemplateDoesNotExist regressions).
- Add client-side validation for tool forms to avoid empty submissions.
- Add logging and request tracing for ML predictions for auditability.

---

Document created by the assistant as requested. You can ask me to expand any section or produce PNG/SVG exports of the diagrams.