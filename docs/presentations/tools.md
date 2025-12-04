% Finance Tools Module — FinanceTools
% Team Demo

# Finance Tools

## Overview

- Ten calculators exposed via simple web forms:
  - EMI, SIP, FD, RD, Retirement, Home Loan Eligibility, Credit Card, Taxable Income, Budget Planner, Net Worth
- Implemented in `finance_tools.py` and used by views in `bankapp/views.py`

---

## Key files

- `finance_tools.py` — pure Python calculators
- `bankapp/views.py` — tool_* views, parsing and results
- `templates/bankapp/tool_*.html` — per-tool UI

---

## Demo steps

1. From Tools menu, pick a calculator (e.g., EMI)
2. Fill the form and submit
3. Observe results and charts on the tool page

---

## Notes

- Add client-side validation for better UX
- Add per-tool unit tests for edge cases
