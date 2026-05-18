import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score

from xgboost import XGBClassifier


# =========================
# 1️⃣ LOAD DATA
# =========================

df = pd.read_excel("transactions_cleaned.xlsx")

print("Dataset Shape:", df.shape)
print(df.head())


# =========================
# 2️⃣ DEFINE FEATURES
# =========================

X = df.drop("fraud_risk", axis=1)
y = df["fraud_risk"]


# =========================
# 3️⃣ DEFINE COLUMN TYPES
# =========================

categorical_cols = ["category", "states", "upi_number"]
numerical_cols = [
    "trans_hour",
    "trans_day",
    "trans_month",
    "trans_year",
    "age",
    "trans_amount",
    "zip"
]


# =========================
# 4️⃣ PREPROCESSOR
# =========================

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
        ("num", "passthrough", numerical_cols)
    ]
)


# =========================
# 5️⃣ XGBOOST MODEL
# =========================

model = XGBClassifier(
    n_estimators=150,
    max_depth=4,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    use_label_encoder=False,
    eval_metric="logloss"
)


# =========================
# 6️⃣ CREATE PIPELINE
# =========================

pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", model)
])


# =========================
# 7️⃣ TRAIN TEST SPLIT
# =========================

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# =========================
# 8️⃣ TRAIN MODEL
# =========================

pipeline.fit(X_train, y_train)


# =========================
# 9️⃣ EVALUATION
# =========================

y_pred = pipeline.predict(X_test)
y_proba = pipeline.predict_proba(X_test)[:, 1]

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nROC AUC Score:", roc_auc_score(y_test, y_proba))
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred))

print("Train Accuracy:", pipeline.score(X_train, y_train))
print("Test Accuracy:", pipeline.score(X_test, y_test))




# =========================
# 🔟 SAVE PIPELINE
# =========================

joblib.dump(pipeline, "ml_model/fraud_pipeline.pkl")

print("\n✅ Model saved as fraud_pipeline.pkl")
