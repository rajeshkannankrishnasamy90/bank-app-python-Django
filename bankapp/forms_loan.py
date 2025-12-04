from django import forms

class LoanEstimateForm(forms.Form):
    age = forms.IntegerField(min_value=18, max_value=100, initial=30)
    monthly_income = forms.FloatField(min_value=0, initial=50000)
    credit_score = forms.IntegerField(min_value=300, max_value=850, initial=700)
    tenure_years = forms.IntegerField(min_value=1, max_value=30, initial=10)
    existing_loan = forms.FloatField(min_value=0, initial=0)
    dependents = forms.IntegerField(min_value=0, max_value=10, initial=0)
