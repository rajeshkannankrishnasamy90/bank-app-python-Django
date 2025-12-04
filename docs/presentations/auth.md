% Authentication Module — FinanceTools
% Team Demo
% 
# Authentication Module

## Overview

- Uses Django's built-in auth system
- Register, Login, Logout flows
- Passwords hashed with Django's default password hasher
- Views protected with `@login_required`

---

## Data model

- User (Django's `auth.User`)
- `Account` created at registration and linked to `User`

---

## Key files

- `bankapp/forms.py` — `RegisterForm`
- `bankapp/views.py` — `register_view`, `login_view`, `logout_view`
- `templates/bankapp/register.html`, `login.html`

---

## Security notes

- Move `SECRET_KEY` and `DEBUG` to environment variables for production
- Use HTTPS and secure cookies
- Consider adding 2FA for production

---

## Demo steps

1. Visit `/register/` and create a user
2. Verify `Account` is created with balance 0
3. Login and access `/dashboard/`

---

## Talking points

- Why use Django auth? (battle-tested, pluggable)
- Extending user model vs profile pattern
