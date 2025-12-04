import os
import joblib
from django.test import TestCase


class ModelIntegrationTests(TestCase):
    def test_model_predicts_non_negative(self):
        model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ml', 'outputs', 'model.joblib')
        # support previous location used by training script
        if not os.path.exists(model_path):
            # fallback to ml/outputs relative to project root
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'ml', 'outputs', 'model.joblib')
            model_path = os.path.normpath(model_path)

        self.assertTrue(os.path.exists(model_path), f"Model file not found at {model_path}")

        model = joblib.load(model_path)

        # sample input: age, monthly_income, credit_score, tenure_years, existing_loan, dependents
        X = [[30, 50000.0, 700, 10, 0.0, 1]]
        pred = model.predict(X)
        self.assertEqual(len(pred.shape), 1)
        val = float(pred[0])
        self.assertGreaterEqual(val, 0.0)
