
import unittest

import math

# Import the module under test
import finance_tools as ft

class TestFinanceTools(unittest.TestCase):
    # --- calculate_emi ---
    def test_calculate_emi_basic(self):
        res = ft.calculate_emi(principal=100000, annual_rate=12, tenure_months=12)
        self.assertIn('emi', res)
        self.assertAlmostEqual(res['total_payment'], round(res['emi'] * 12, 2))
        self.assertGreater(res['total_interest'], 0)

    def test_calculate_emi_zero_rate(self):
        res = ft.calculate_emi(principal=120000, annual_rate=0, tenure_months=12)
        self.assertEqual(res['emi'], 10000.00)
        self.assertEqual(res['total_interest'], 0.00)

    # --- calculate_sip ---
    def test_calculate_sip_annuity_due(self):
        res1 = ft.calculate_sip(1000, 12, 12, payment_at_begin=False)
        res2 = ft.calculate_sip(1000, 12, 12, payment_at_begin=True)
        self.assertGreater(res2['future_value'], res1['future_value'])

    # --- calculate_fd ---
    def test_calculate_fd_quarterly(self):
        res = ft.calculate_fd(principal=50000, annual_rate=7, tenure_years=2, compounding_frequency=4)
        self.assertGreater(res['maturity_value'], 50000)
        self.assertAlmostEqual(res['interest_earned'], res['maturity_value'] - 50000, places=2)

    # --- calculate_rd ---
    def test_calculate_rd_basic(self):
        res = ft.calculate_rd(monthly_deposit=2000, annual_rate=6, months=24)
        self.assertGreater(res['maturity_value'], res['total_deposits'])

    # --- estimate_retirement_corpus ---
    def test_estimate_retirement_corpus(self):
        res = ft.estimate_retirement_corpus(
            current_age=30,
            retirement_age=60,
            monthly_expense_today=40000,
            inflation_rate=6,
            post_retirement_return=8,
            life_expectancy_age=85,
        )
        self.assertIn('required_corpus', res)
        self.assertGreater(res['required_corpus'], 0)

    # --- estimate_home_loan_eligibility ---
    def test_home_loan_eligibility(self):
        res = ft.estimate_home_loan_eligibility(
            monthly_income=200000,
            existing_emi=15000,
            interest_rate=8.5,
            tenure_years=20,
            foir=0.45,
        )
        self.assertGreaterEqual(res['eligible_emi'], 0)
        self.assertGreaterEqual(res['max_loan_principal'], 0)

    # --- calculate_credit_card_balance ---
    def test_credit_card_balance_paid_off(self):
        res = ft.calculate_credit_card_balance(balance=100000, annual_rate=24, monthly_payment=10000)
        self.assertTrue(res['paid_off'])
        self.assertGreater(res['total_interest_paid'], 0)

    def test_credit_card_balance_low_payment_error(self):
        with self.assertRaises(ValueError):
            ft.calculate_credit_card_balance(balance=100000, annual_rate=24, monthly_payment=100, months=None)

    # --- calculate_taxable_income ---
    def test_calculate_taxable_income(self):
        res = ft.calculate_taxable_income(
            gross_income=1200000,
            deductions={"80C": 150000, "NPS": 50000},
            exemptions={"HRA": 100000},
        )
        self.assertEqual(res['taxable_income'], round(1200000 - 150000 - 50000 - 100000, 2))

    # --- plan_budget ---
    def test_plan_budget_with_goal(self):
        res = ft.plan_budget(
            income=200000,
            expenses={"rent": 40000, "food": 15000, "transport": 5000},
            savings_goal=70000,
        )
        self.assertIn('goal_gap', res)
        self.assertEqual(res['total_expenses'], 60000)
        self.assertEqual(res['savings'], 140000)
        self.assertAlmostEqual(res['savings_rate'], 0.7, places=4)

    # --- calculate_net_worth ---
    def test_calculate_net_worth(self):
        res = ft.calculate_net_worth(
            assets={"cash": 250000, "equity": 1500000, "pf": 800000},
            liabilities={"home_loan": 3000000, "car_loan": 300000},
        )
        self.assertAlmostEqual(
            res['net_worth'], (250000 + 1500000 + 800000) - (3000000 + 300000), places=2
        )

if __name__ == '__main__':
    unittest.main()
