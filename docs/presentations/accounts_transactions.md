% Accounts & Transactions — FinanceTools
% Team Demo

# Accounts & Transactions

## Overview

- `Account` model stores the user's balance and is created at registration
- `Transaction` records deposits and withdrawals with `balance_after`
- Deposits and withdrawals are atomic operations on the `Account` model

---

## Key files

- `bankapp/models.py` — `Account`, `Transaction`, `deposit()`, `withdraw()`
- `bankapp/views.py` — `deposit_view`, `withdraw_view`
- `templates/bankapp/deposit.html`, `withdraw.html`

---

## Demo steps

1. Login as a user
2. Navigate to `/deposit/`, submit deposit
3. Verify `Transaction` record and updated balance on `/dashboard/`
4. Try withdraw more than balance -> error handling

---

## Notes

- Ensure Decimal is used for monetary math
- Add stricter validation and limits for production
