import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

OUT_DIR = os.path.join(os.path.dirname(__file__), 'outputs')
os.makedirs(OUT_DIR, exist_ok=True)

def generate_synthetic(n=5000, random_state=42):
    rs = np.random.RandomState(random_state)
    age = rs.randint(21, 65, size=n)
    monthly_income = rs.normal(50000, 25000, size=n).clip(5000, 500000)
    credit_score = rs.randint(300, 851, size=n)
    tenure_years = rs.randint(1, 30, size=n)
    existing_loan = rs.normal(200000, 150000, size=n).clip(0, 2000000)
    dependents = rs.randint(0, 5, size=n)

    # Make a synthetic target: higher income & credit -> higher loan; existing loan reduces eligibility
    base = monthly_income * 10
    credit_factor = (credit_score - 300) / 550
    tenure_factor = tenure_years / 30
    dep_penalty = dependents * 50000
    existing_penalty = existing_loan * 0.5

    noise = rs.normal(0, 50000, size=n)
    loan_amount = (base * credit_factor * (0.5 + tenure_factor)) - dep_penalty - existing_penalty + noise
    loan_amount = np.maximum(0, loan_amount).astype(int)

    df = pd.DataFrame({
        'age': age,
        'monthly_income': monthly_income,
        'credit_score': credit_score,
        'tenure_years': tenure_years,
        'existing_loan': existing_loan,
        'dependents': dependents,
        'loan_amount': loan_amount,
    })
    return df

def do_eda(df):
    sns.set(style='whitegrid')
    plt.figure(figsize=(8,6))
    sns.histplot(df['loan_amount'], bins=50)
    plt.title('Distribution of Loan Amount')
    plt.savefig(os.path.join(OUT_DIR, 'loan_amount_hist.png'))
    plt.close()

    plt.figure(figsize=(8,6))
    sns.scatterplot(x='monthly_income', y='loan_amount', data=df.sample(1000))
    plt.title('Loan vs Income (sample)')
    plt.savefig(os.path.join(OUT_DIR, 'loan_vs_income.png'))
    plt.close()

    corr = df.corr()
    plt.figure(figsize=(8,6))
    sns.heatmap(corr, annot=True, fmt='.2f')
    plt.title('Feature Correlation')
    plt.savefig(os.path.join(OUT_DIR, 'corr.png'))
    plt.close()

def train_and_save(df):
    X = df[['age','monthly_income','credit_score','tenure_years','existing_loan','dependents']]
    y = df['loan_amount']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Convert to numpy arrays to avoid saving pandas feature names in the pipeline
    X_train = X_train.to_numpy()
    X_test = X_test.to_numpy()
    y_train = y_train.to_numpy()
    y_test = y_test.to_numpy()

    pipe = Pipeline([
        ('scaler', StandardScaler()),
        ('model', RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1))
    ])
    pipe.fit(X_train, y_train)

    preds = pipe.predict(X_test)
    mse = mean_squared_error(y_test, preds)
    r2 = r2_score(y_test, preds)
    print('MSE:', mse, 'R2:', r2)

    # Save pipeline
    model_path = os.path.join(OUT_DIR, 'model.joblib')
    joblib.dump(pipe, model_path)
    print('Model saved to', model_path)

    metrics = {'mse': mse, 'r2': r2}
    pd.DataFrame([metrics]).to_csv(os.path.join(OUT_DIR, 'metrics.csv'), index=False)

def main():
    df = generate_synthetic(8000)
    df.to_csv(os.path.join(OUT_DIR, 'synthetic.csv'), index=False)
    do_eda(df)
    train_and_save(df)

if __name__ == '__main__':
    main()
