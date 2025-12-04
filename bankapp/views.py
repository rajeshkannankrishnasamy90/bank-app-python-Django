from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms_loan import LoanEstimateForm
from django.contrib import messages
from .forms import RegisterForm, DepositForm, WithdrawForm
from .models import Account, Transaction
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import user_passes_test

import os
import sys
# Ensure finance_tools module is importable (it's at project root)
import joblib
from django.conf import settings
import pandas as pd
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
from finance_tools import (
    calculate_emi,
    calculate_sip,
    calculate_fd,
    calculate_rd,
    estimate_retirement_corpus,
    estimate_home_loan_eligibility,
    calculate_credit_card_balance,
    calculate_taxable_income,
    plan_budget,
    calculate_net_worth,
)


def home(request):
    return render(request, 'bankapp/home.html')


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # create account
            Account.objects.create(user=user, balance=0.0)
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'bankapp/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'bankapp/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    acct, _ = Account.objects.get_or_create(user=request.user)
    txs = acct.transactions.all().order_by('timestamp')

    # Prepare chart data: time series of balance after each transaction
    # Use pandas if available for convenience, otherwise build lists
    try:
        import pandas as pd
        data = []
        for tx in txs:
            data.append({'timestamp': tx.timestamp, 'balance': float(tx.balance_after), 'type': tx.type, 'amount': float(tx.amount)})
        if data:
            df = pd.DataFrame(data)
            # convert timestamps to iso strings for JS
            labels = df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S').tolist()
            balances = df['balance'].tolist()
            deposits = df[df['type'] == 'deposit']['amount'].sum() if 'type' in df else 0.0
            withdraws = df[df['type'] == 'withdraw']['amount'].sum() if 'type' in df else 0.0
        else:
            labels, balances, deposits, withdraws = [], [], 0.0, 0.0
    except Exception:
        # fallback without pandas
        labels = [tx.timestamp.strftime('%Y-%m-%d %H:%M:%S') for tx in txs]
        balances = [float(tx.balance_after) for tx in txs]
        deposits = sum(float(tx.amount) for tx in txs if tx.type == 'deposit')
        withdraws = sum(float(tx.amount) for tx in txs if tx.type == 'withdraw')

    chart_data = {
        'labels': labels,
        'balances': balances,
        'deposits': round(deposits, 2),
        'withdraws': round(withdraws, 2),
    }

    # JSON-serializable chart payload
    try:
        import json
        chart_json = json.dumps(chart_data)
    except Exception:
        chart_json = '{}'

    # pass latest 20 transactions (reverse chronological) for display
    recent = acct.transactions.all()[:20]
    return render(request, 'bankapp/dashboard.html', {'account': acct, 'transactions': recent, 'chart_data': chart_data, 'chart_json': chart_json})


@login_required
def deposit_view(request):
    acct = Account.objects.get(user=request.user)
    if request.method == 'POST':
        form = DepositForm(request.POST)
        if form.is_valid():
            amt = float(form.cleaned_data['amount'])
            acct.deposit(amt)
            Transaction.objects.create(account=acct, amount=amt, type='deposit', balance_after=acct.balance)
            messages.success(request, 'Deposit successful')
            return redirect('dashboard')
    else:
        form = DepositForm()
    return render(request, 'bankapp/deposit.html', {'form': form, 'account': acct})


@login_required
def withdraw_view(request):
    acct = Account.objects.get(user=request.user)
    if request.method == 'POST':
        form = WithdrawForm(request.POST)
        if form.is_valid():
            amt = float(form.cleaned_data['amount'])
            try:
                acct.withdraw(amt)
                Transaction.objects.create(account=acct, amount=amt, type='withdraw', balance_after=acct.balance)
                messages.success(request, 'Withdrawal successful')
                return redirect('dashboard')
            except Exception as e:
                messages.error(request, str(e))
    else:
        form = WithdrawForm()
    return render(request, 'bankapp/withdraw.html', {'form': form, 'account': acct})


@login_required
def tools_menu(request):
    # simple listing
    tools = [
        ('emi', 'EMI Calculator'),
        ('sip', 'SIP Calculator'),
        ('fd', 'FD Calculator'),
        ('rd', 'RD Calculator'),
        ('retire', 'Retirement Estimator'),
        ('home_loan', 'Home Loan Eligibility'),
        ('cc', 'Credit Card Calculator'),
        ('tax', 'Taxable Income Calculator'),
        ('budget', 'Budget Planner'),
        ('networth', 'Net Worth Calculator'),
    ]
    return render(request, 'bankapp/tools_menu.html', {'tools': tools})


@login_required
def tool_loan_estimate(request):
    # Attempt to use a cached model loaded at import-time; prefer bankapp/model.joblib (copied at startup)
    MODEL = None
    model_in_app = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model.joblib')
    model_in_ml = os.path.join(settings.BASE_DIR, 'ml', 'outputs', 'model.joblib')

    # Try to load once and cache on module if possible
    if 'CACHED_LOAN_MODEL' not in globals():
        loaded = None
        for path in (model_in_app, model_in_ml):
            try:
                if os.path.exists(path):
                    loaded = joblib.load(path)
                    break
            except Exception:
                # try next path
                loaded = None
        globals()['CACHED_LOAN_MODEL'] = loaded

    MODEL = globals().get('CACHED_LOAN_MODEL')

    form = LoanEstimateForm(request.POST or None)
    prediction = None
    if request.method == 'POST' and form.is_valid():
        if MODEL is not None:
            # Build a DataFrame with column names matching training features to avoid feature-name warnings
            cols = ['age','monthly_income','credit_score','tenure_years','existing_loan','dependents']
            Xdf = pd.DataFrame([[
                form.cleaned_data['age'],
                form.cleaned_data['monthly_income'],
                form.cleaned_data['credit_score'],
                form.cleaned_data['tenure_years'],
                form.cleaned_data['existing_loan'],
                form.cleaned_data['dependents'],
            ]], columns=cols)
            pred = MODEL.predict(Xdf)[0]
            prediction = max(0, float(pred))
        else:
            prediction = None

    return render(request, 'bankapp/tool_loan_estimate.html', {
        'form': form,
        'prediction': prediction,
        'model_exists': MODEL is not None,
    })

@login_required
def tool_emi(request):
    result = None
    if request.method == 'POST':
        p = float(request.POST.get('principal', 0))
        r = float(request.POST.get('annual_rate', 0))
        n = int(request.POST.get('tenure_months', 0))
        result = calculate_emi(p, r, n)
    return render(request, 'bankapp/tool_emi.html', {'result': result})


@login_required
def tool_sip(request):
    result = None
    if request.method == 'POST':
        p = float(request.POST.get('monthly_investment', 0))
        r = float(request.POST.get('annual_rate', 0))
        n = int(request.POST.get('months', 0))
        begin = bool(request.POST.get('payment_at_begin', False))
        result = calculate_sip(p, r, n, payment_at_begin=begin)
    return render(request, 'bankapp/tool_sip.html', {'result': result})


@login_required
def tool_fd(request):
    result = None
    if request.method == 'POST':
        p = float(request.POST.get('principal', 0))
        r = float(request.POST.get('annual_rate', 0))
        t = float(request.POST.get('tenure_years', 0))
        m = int(request.POST.get('compounding_frequency', 4))
        result = calculate_fd(p, r, t, m)
    return render(request, 'bankapp/tool_fd.html', {'result': result})


@login_required
def tool_rd(request):
    result = None
    if request.method == 'POST':
        d = float(request.POST.get('monthly_deposit', 0))
        r = float(request.POST.get('annual_rate', 0))
        n = int(request.POST.get('months', 0))
        begin = bool(request.POST.get('payment_at_begin', False))
        result = calculate_rd(d, r, n, payment_at_begin=begin)
    return render(request, 'bankapp/tool_rd.html', {'result': result})


@login_required
def tool_retire(request):
    result = None
    if request.method == 'POST':
        def safe_float(key, default=0.0):
            v = request.POST.get(key)
            try:
                return float(v) if v not in (None, '') else default
            except Exception:
                return default

        ca = safe_float('current_age')
        ra = safe_float('retirement_age')
        exp = safe_float('monthly_expense_today')
        infl = safe_float('inflation_rate')
        ret = safe_float('post_retirement_return')
        le = safe_float('life_expectancy_age')
        result = estimate_retirement_corpus(ca, ra, exp, infl, ret, le)
    return render(request, 'bankapp/tool_retire.html', {'result': result})


@login_required
def tool_home_loan(request):
    result = None
    if request.method == 'POST':
        def _safe_float(val, default=0.0):
            try:
                if val is None or val == '':
                    return default
                return float(val)
            except Exception:
                return default

        inc = _safe_float(request.POST.get('monthly_income'), 0.0)
        ex = _safe_float(request.POST.get('existing_emi'), 0.0)
        r = _safe_float(request.POST.get('interest_rate'), 0.0)
        t = _safe_float(request.POST.get('tenure_years'), 0.0)
        foir = _safe_float(request.POST.get('foir'), 0.4)
        result = estimate_home_loan_eligibility(inc, ex, r, t, foir)
    return render(request, 'bankapp/tool_home_loan.html', {'result': result})


@login_required
def tool_cc(request):
    result = None
    if request.method == 'POST':
        bal = float(request.POST.get('balance'))
        r = float(request.POST.get('annual_rate'))
        pay = float(request.POST.get('monthly_payment'))
        months = request.POST.get('months')
        months = int(months) if months else None
        result = calculate_credit_card_balance(bal, r, pay, months)
    return render(request, 'bankapp/tool_cc.html', {'result': result})


@login_required
def tool_tax(request):
    result = None
    if request.method == 'POST':
        gross = float(request.POST.get('gross_income', 0))
        # simple: read deductions as key:value lines
        def parse_map(text: str):
            if not text:
                return None
            d = {}
            for line in text.splitlines():
                if ':' in line:
                    k, v = line.split(':', 1)
                    d[k.strip()] = float(v.strip())
            return d

        ded = parse_map(request.POST.get('deductions', ''))
        exm = parse_map(request.POST.get('exemptions', ''))
        result = calculate_taxable_income(gross, ded, exm)
    return render(request, 'bankapp/tool_tax.html', {'result': result})


@login_required
def tool_budget(request):
    result = None
    if request.method == 'POST':
        def safe_float(key, default=0.0):
            v = request.POST.get(key)
            try:
                return float(v) if v not in (None, '') else default
            except Exception:
                return default

        income = safe_float('income', 0)
        # parse expenses lines
        def parse_map(text: str):
            if not text:
                return {}
            d = {}
            for line in text.splitlines():
                if ':' in line:
                    k, v = line.split(':', 1)
                    d[k.strip()] = float(v.strip())
            return d

        expenses = parse_map(request.POST.get('expenses', ''))
        goal = request.POST.get('savings_goal')
        goal = float(goal) if goal else None
        result = plan_budget(income, expenses, goal)
    return render(request, 'bankapp/tool_budget.html', {'result': result})


@login_required
def tool_networth(request):
    result = None
    if request.method == 'POST':
        def parse_map(text: str):
            if not text:
                return {}
            d = {}
            for line in text.splitlines():
                if ':' in line:
                    k, v = line.split(':', 1)
                    d[k.strip()] = float(v.strip())
            return d

        assets = parse_map(request.POST.get('assets', ''))
        liabilities = parse_map(request.POST.get('liabilities', ''))
        result = calculate_net_worth(assets, liabilities)
    return render(request, 'bankapp/tool_networth.html', {'result': result})


@user_passes_test(lambda u: u.is_staff)
def train_model_view(request):
    """Run the ML training script to (re)train and save the loan model. Staff-only."""
    status = {'started': False, 'message': ''}
    try:
        import ml.generate_and_train as trainer
        status['started'] = True
        # generate data and train
        df = trainer.generate_synthetic(8000)
        trainer.do_eda(df)
        trainer.train_and_save(df)

        # ensure model is copied into bankapp for deterministic loading
        app_model = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model.joblib')
        out_model = os.path.join(settings.BASE_DIR, 'ml', 'outputs', 'model.joblib')
        try:
            if os.path.exists(out_model):
                import shutil
                shutil.copyfile(out_model, app_model)
                status['message'] = 'Model trained and copied to app.'
            else:
                status['message'] = 'Model trained but output file not found.'
        except Exception as e:
            status['message'] = f'Model trained but copy failed: {e}'
    except Exception as e:
        status['message'] = f'Error during training: {e}'

    return render(request, 'bankapp/train_model.html', {'status': status})
