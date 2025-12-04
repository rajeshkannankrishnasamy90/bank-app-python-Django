# FinanceTools Django App

This repository contains a minimal Django app providing:

- User registration and login (Django auth)
- Account model with deposit/withdraw and transaction history
- A dashboard and 10 personal finance tools wired to `finance_tools.py`
- Unit tests for core functionality

Quick start (local, recommended using virtualenv)

1. Create and activate a venv (PowerShell):

   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2. Install deps:

   pip install -r requirements.txt

3. Migrate and run:

   python manage.py migrate
   python manage.py runserver

Docker
------
To build and run the app with Docker locally:

1. Build the image:

   docker build -t financetools:dev .

2. Run the container:

   docker run --rm -p 8000:8000 financetools:dev

Or using docker-compose (recommended for development with bind mount):

   docker-compose up --build
