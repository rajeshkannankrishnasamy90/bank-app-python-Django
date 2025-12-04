
# finance_tools.py
"""
A compact Python module providing 10 personal-finance calculator functions.
Each function performs input validation and returns values (no prints).

Functions:
- calculate_emi
- calculate_sip
- calculate_fd
- calculate_rd
- estimate_retirement_corpus
- estimate_home_loan_eligibility
- calculate_credit_card_balance
- calculate_taxable_income
- plan_budget
- calculate_net_worth

Assumptions:
- Interest rates can be provided as either decimals (e.g., 0.08) or percentages (e.g., 8). They are normalized to decimals.
- Monetary values are floats and assumed to be in the same currency.

Author: M365 Copilot
"""
from __future__ import annotations
from typing import Dict, Optional, Union

Number = Union[int, float]

# -----------------------------
# Helper validation/formatters
# -----------------------------
def _ensure_non_negative(name: str, value: Number, allow_zero: bool = True) -> float:
    if not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number.")
    if allow_zero:
        if value < 0:
            raise ValueError(f"{name} must be ≥ 0.")
    else:
        if value <= 0:
            raise ValueError(f"{name} must be > 0.")
    return float(value)

def _normalize_rate(name: str, rate: Number) -> float:
    """Normalize rate to a decimal. Accepts percentage (e.g., 8) or decimal (0.08)."""
    if not isinstance(rate, (int, float)):
        raise TypeError(f"{name} must be a number.")
    r = float(rate)
    if r < 0:
        raise ValueError(f"{name} cannot be negative.")
    # If rate >= 1, treat as % (e.g., 8 => 8%)
    if r >= 1:
        r = r / 100.0
    return r

def _ensure_positive_int(name: str, value: Number) -> int:
    if not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an integer.")
    iv = int(value)
    if iv != value:
        # allow floats that are whole numbers, otherwise raise
        if abs(iv - float(value)) > 1e-9:
            raise TypeError(f"{name} must be an integer.")
    if iv <= 0:
        raise ValueError(f"{name} must be > 0.")
    return iv

# -----------------------------
# 1) Equated Monthly Instalment (EMI)
# -----------------------------

def calculate_emi(principal: Number, annual_rate: Number, tenure_months: Number) -> Dict[str, float]:
    """
    Compute EMI, total payment, and interest for a loan.

    Returns dict: 'emi', 'total_payment', 'total_interest'
    """
    P = _ensure_non_negative("principal", principal, allow_zero=False)
    r_annual = _normalize_rate("annual_rate", annual_rate)
    n = _ensure_positive_int("tenure_months", tenure_months)

    r_month = r_annual / 12.0
    if r_month == 0:
        emi_unrounded = P / n
    else:
        emi_unrounded = P * r_month * (1 + r_month) ** n / ((1 + r_month) ** n - 1)

    # Round EMI to 2 decimals and derive totals from the rounded EMI (banking practice)
    emi = round(emi_unrounded, 2)
    total_payment = round(emi * n, 2)
    total_interest = round(total_payment - P, 2)

    return {
        "emi": emi,
        "total_payment": total_payment,
        "total_interest": total_interest,
    }


# -----------------------------
# 2) Systematic Investment Plan (SIP) future value
# -----------------------------
def calculate_sip(monthly_investment: Number, annual_rate: Number, months: Number, payment_at_begin: bool = False) -> Dict[str, float]:
    """
    Compute SIP future value using standard annuity formula.

    Parameters
    ----------
    monthly_investment : number (> 0)
    annual_rate : number (decimal or percent)
    months : int (> 0)
    payment_at_begin : bool
        If True, contributions are treated as beginning-of-period (annuity due).

    Returns
    -------
    dict: 'future_value', 'invested_amount', 'gain'
    """
    PMT = _ensure_non_negative("monthly_investment", monthly_investment, allow_zero=False)
    r_annual = _normalize_rate("annual_rate", annual_rate)
    n = _ensure_positive_int("months", months)

    i = r_annual / 12.0
    if i == 0:
        fv = PMT * n
    else:
        fv = PMT * (((1 + i) ** n - 1) / i)
        if payment_at_begin:
            fv *= (1 + i)
    invested = PMT * n
    gain = fv - invested
    return {"future_value": round(fv, 2), "invested_amount": round(invested, 2), "gain": round(gain, 2)}

# -----------------------------
# 3) Fixed Deposit (FD) maturity amount
# -----------------------------
def calculate_fd(principal: Number, annual_rate: Number, tenure_years: Number, compounding_frequency: Number = 4) -> Dict[str, float]:
    """
    Compute FD maturity value using compound interest.

    A = P * (1 + r/m)^(m*t)

    Parameters
    ----------
    principal : number (> 0)
    annual_rate : number (decimal or percent)
    tenure_years : number (> 0)
    compounding_frequency : int (> 0)
        Times interest is compounded per year (e.g., 1, 2, 4, 12).

    Returns
    -------
    dict: 'maturity_value', 'interest_earned', 'effective_annual_rate'
    """
    P = _ensure_non_negative("principal", principal, allow_zero=False)
    r = _normalize_rate("annual_rate", annual_rate)
    t = _ensure_non_negative("tenure_years", tenure_years, allow_zero=False)
    m = _ensure_positive_int("compounding_frequency", compounding_frequency)

    A = P * (1 + r / m) ** (m * t)
    interest = A - P
    effective_annual = (1 + r / m) ** m - 1
    return {
        "maturity_value": round(A, 2),
        "interest_earned": round(interest, 2),
        "effective_annual_rate": round(effective_annual, 6),
    }

# -----------------------------
# 4) Recurring Deposit (RD) maturity value
# -----------------------------
def calculate_rd(monthly_deposit: Number, annual_rate: Number, months: Number, payment_at_begin: bool = False) -> Dict[str, float]:
    """
    Compute RD maturity value by treating deposits as a monthly annuity.

    Parameters
    ----------
    monthly_deposit : number (> 0)
    annual_rate : number (decimal or percent)
    months : int (> 0)
    payment_at_begin : bool
        If True, deposits are beginning-of-month.

    Returns
    -------
    dict: 'maturity_value', 'total_deposits', 'interest_earned'
    """
    D = _ensure_non_negative("monthly_deposit", monthly_deposit, allow_zero=False)
    r_annual = _normalize_rate("annual_rate", annual_rate)
    n = _ensure_positive_int("months", months)

    i = r_annual / 12.0
    if i == 0:
        A = D * n
    else:
        A = D * (((1 + i) ** n - 1) / i)
        if payment_at_begin:
            A *= (1 + i)
    total_deposits = D * n
    interest = A - total_deposits
    return {"maturity_value": round(A, 2), "total_deposits": round(total_deposits, 2), "interest_earned": round(interest, 2)}

# -----------------------------
# 5) Retirement corpus estimation
# -----------------------------
def estimate_retirement_corpus(
    current_age: Number,
    retirement_age: Number,
    monthly_expense_today: Number,
    inflation_rate: Number,
    post_retirement_return: Number,
    life_expectancy_age: Number,
) -> Dict[str, float]:
    """
    Estimate corpus required at retirement to sustain monthly expenses until life expectancy.

    Uses real rate approach: real_rate = (1 + return) / (1 + inflation) - 1.
    Computes present value of a monthly annuity of inflated expenses.

    Parameters
    ----------
    current_age : number
    retirement_age : number (> current_age)
    monthly_expense_today : number (> 0)
    inflation_rate : number (decimal or percent)
    post_retirement_return : number (decimal or percent)
    life_expectancy_age : number (> retirement_age)

    Returns
    -------
    dict: 'required_corpus', 'monthly_expense_at_retirement', 'years_to_retirement', 'years_in_retirement', 'real_monthly_rate'
    """
    ca = _ensure_non_negative("current_age", current_age, allow_zero=False)
    ra = _ensure_non_negative("retirement_age", retirement_age, allow_zero=False)
    if ra <= ca:
        raise ValueError("retirement_age must be greater than current_age.")
    le = _ensure_non_negative("life_expectancy_age", life_expectancy_age, allow_zero=False)
    if le <= ra:
        raise ValueError("life_expectancy_age must be greater than retirement_age.")

    expense_today = _ensure_non_negative("monthly_expense_today", monthly_expense_today, allow_zero=False)
    infl = _normalize_rate("inflation_rate", inflation_rate)
    ret = _normalize_rate("post_retirement_return", post_retirement_return)

    years_to_retire = ra - ca
    months_in_retire = int((le - ra) * 12)

    # Expense at retirement inflated over years_to_retire
    expense_at_retire = expense_today * (1 + infl) ** years_to_retire

    # Real monthly rate
    real_annual = (1 + ret) / (1 + infl) - 1
    real_monthly = real_annual / 12.0

    if months_in_retire <= 0:
        raise ValueError("Computed months in retirement must be > 0.")

    if real_monthly == 0:
        required_corpus = expense_at_retire * months_in_retire
    else:
        # Present value of annuity (expenses) at retirement
        required_corpus = expense_at_retire * (1 - (1 + real_monthly) ** (-months_in_retire)) / real_monthly

    return {
        "required_corpus": round(required_corpus, 2),
        "monthly_expense_at_retirement": round(expense_at_retire, 2),
        "years_to_retirement": float(years_to_retire),
        "years_in_retirement": float(le - ra),
        "real_monthly_rate": round(real_monthly, 8),
    }

# -----------------------------
# 6) Home loan eligibility
# -----------------------------
def estimate_home_loan_eligibility(
    monthly_income: Number,
    existing_emi: Number,
    interest_rate: Number,
    tenure_years: Number,
    foir: Number = 0.4,
) -> Dict[str, float]:
    """
    Estimate eligible EMI and maximum loan principal based on FOIR.

    Parameters
    ----------
    monthly_income : number (> 0)
    existing_emi : number (≥ 0)
    interest_rate : number (decimal or percent)
    tenure_years : number (> 0)
    foir : number (0-1)
        Fixed Obligations to Income Ratio (default 0.4 i.e., 40%).

    Returns
    -------
    dict: 'eligible_emi', 'max_loan_principal'
    """
    income = _ensure_non_negative("monthly_income", monthly_income, allow_zero=False)
    obligations = _ensure_non_negative("existing_emi", existing_emi, allow_zero=True)
    r_annual = _normalize_rate("interest_rate", interest_rate)
    tenure = _ensure_non_negative("tenure_years", tenure_years, allow_zero=False)

    if not isinstance(foir, (int, float)):
        raise TypeError("foir must be a number.")
    foir_val = float(foir)
    if not (0 < foir_val <= 1):
        raise ValueError("foir must be within (0, 1].")

    eligible_emi = max(income * foir_val - obligations, 0.0)

    i = r_annual / 12.0
    n = int(tenure * 12)

    if eligible_emi == 0:
        principal = 0.0
    elif i == 0:
        principal = eligible_emi * n
    else:
        principal = eligible_emi * ((1 + i) ** n - 1) / (i * (1 + i) ** n)

    return {"eligible_emi": round(eligible_emi, 2), "max_loan_principal": round(principal, 2)}

# -----------------------------
# 7) Credit card balance projection/amortization
# -----------------------------
def calculate_credit_card_balance(
    balance: Number,
    annual_rate: Number,
    monthly_payment: Number,
    months: Optional[int] = None,
) -> Dict[str, float]:
    """
    Simulate credit card balance evolution with fixed monthly payments.

    Parameters
    ----------
    balance : number (> 0)
    annual_rate : number (decimal or percent)
    monthly_payment : number (> 0)
    months : int or None
        If provided, simulate for exactly this many months.
        If None, simulate until balance reaches 0 or up to 600 months (safety cap).

    Returns
    -------
    dict: 'ending_balance', 'total_interest_paid', 'months_elapsed', 'paid_off'
    """
    B = _ensure_non_negative("balance", balance, allow_zero=False)
    r = _normalize_rate("annual_rate", annual_rate)
    pay = _ensure_non_negative("monthly_payment", monthly_payment, allow_zero=False)

    i = r / 12.0
    if months is not None:
        m = _ensure_positive_int("months", months)
        cap = m
    else:
        cap = 600  # safety cap

    total_interest = 0.0
    months_elapsed = 0

    # Guard against negative amortization causing infinite loop
    if i > 0 and pay <= B * i and months is None:
        raise ValueError(
            "monthly_payment is too low to cover monthly interest; increase payment or specify months."
        )

    while months_elapsed < cap and B > 1e-8:
        interest = B * i
        total_interest += interest
        B = B + interest - pay
        # Prevent oscillations below zero
        if B < 0:
            B = 0.0
        months_elapsed += 1

    return {
        "ending_balance": round(B, 2),
        "total_interest_paid": round(total_interest, 2),
        "months_elapsed": float(months_elapsed),
        "paid_off": bool(B == 0.0),
    }

# -----------------------------
# 8) Taxable income
# -----------------------------
def calculate_taxable_income(gross_income: Number, deductions: Optional[Dict[str, Number]] = None, exemptions: Optional[Dict[str, Number]] = None) -> Dict[str, float]:
    """
    Compute taxable income given gross income, deductions, and exemptions.

    Parameters
    ----------
    gross_income : number (≥ 0)
    deductions : dict[str, number], optional
    exemptions : dict[str, number], optional

    Returns
    -------
    dict: 'taxable_income', 'total_deductions', 'total_exemptions'
    """
    gross = _ensure_non_negative("gross_income", gross_income, allow_zero=True)

    def _sum_map(name: str, m: Optional[Dict[str, Number]]) -> float:
        if m is None:
            return 0.0
        if not isinstance(m, dict):
            raise TypeError(f"{name} must be a dict of category -> amount.")
        total = 0.0
        for k, v in m.items():
            try:
                amt = _ensure_non_negative(f"{name}[{k}]", v, allow_zero=True)
            except Exception as e:
                raise e
            total += amt
        return total

    total_ded = _sum_map("deductions", deductions)
    total_exm = _sum_map("exemptions", exemptions)

    taxable = max(gross - total_ded - total_exm, 0.0)
    return {"taxable_income": round(taxable, 2), "total_deductions": round(total_ded, 2), "total_exemptions": round(total_exm, 2)}

# -----------------------------
# 9) Budget planning summary
# -----------------------------
def plan_budget(income: Number, expenses: Dict[str, Number], savings_goal: Optional[Number] = None) -> Dict[str, float]:
    """
    Summarize a monthly budget.

    Parameters
    ----------
    income : number (≥ 0)
    expenses : dict[str, number] (each ≥ 0)
    savings_goal : number (optional, ≥ 0)

    Returns
    -------
    dict: 'total_income', 'total_expenses', 'savings', 'savings_rate', 'goal_gap' (if goal given)
    """
    inc = _ensure_non_negative("income", income, allow_zero=True)
    if not isinstance(expenses, dict):
        raise TypeError("expenses must be a dict of category -> amount.")

    total_exp = 0.0
    for k, v in expenses.items():
        total_exp += _ensure_non_negative(f"expenses[{k}]", v, allow_zero=True)

    savings = inc - total_exp
    savings_rate = savings / inc if inc > 0 else 0.0

    result = {
        "total_income": round(inc, 2),
        "total_expenses": round(total_exp, 2),
        "savings": round(savings, 2),
        "savings_rate": round(savings_rate, 4),
    }

    if savings_goal is not None:
        goal = _ensure_non_negative("savings_goal", savings_goal, allow_zero=True)
        result["goal_gap"] = round(goal - savings, 2)

    return result

# -----------------------------
# 10) Net worth
# -----------------------------
def calculate_net_worth(assets: Dict[str, Number], liabilities: Dict[str, Number]) -> Dict[str, float]:
    """
    Compute net worth given assets and liabilities.

    Parameters
    ----------
    assets : dict[str, number] (each ≥ 0)
    liabilities : dict[str, number] (each ≥ 0)

    Returns
    -------
    dict: 'net_worth', 'total_assets', 'total_liabilities'
    """
    if not isinstance(assets, dict) or not isinstance(liabilities, dict):
        raise TypeError("assets and liabilities must be dicts of category -> amount.")

    total_assets = 0.0
    for k, v in assets.items():
        total_assets += _ensure_non_negative(f"assets[{k}]", v, allow_zero=True)

    total_liab = 0.0
    for k, v in liabilities.items():
        total_liab += _ensure_non_negative(f"liabilities[{k}]", v, allow_zero=True)

    net = total_assets - total_liab
    return {"net_worth": round(net, 2), "total_assets": round(total_assets, 2), "total_liabilities": round(total_liab, 2)}

if __name__ == "__main__":
    # The module is designed for import; no CLI/prints are provided as requested.
    pass
