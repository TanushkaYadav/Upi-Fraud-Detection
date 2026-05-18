import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

# -----------------------------
# 1. LOAD CSV
# -----------------------------
# CSV_PATH = os.path.join("..", "UPI Fraud Data - Sheet1.csv")  # UPDATE name if needed
CSV_PATH = "UPI Fraud Data - Sheet1.csv"


df = pd.read_csv(CSV_PATH)

print("CSV loaded successfully")
print(df.head())

# -----------------------------
# 2. BASIC CLEANING
# -----------------------------
df = df.dropna()

# -----------------------------
# 3. ENCODE CATEGORICAL COLUMNS
# -----------------------------
label_encoders = {}

categorical_cols = ["category", "states"]

for col in categorical_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    label_encoders[col] = le

# -----------------------------
# 4. FEATURES & TARGET
# -----------------------------
X = df[
    [
        "trans_hour",
        "trans_day",
        "trans_month",
        "trans_year",
        "category",
        "age",
        "trans_amount",
        "states",
        "zip"
    ]
]

y = df["fraud_risk"]  # 0 or 1

# -----------------------------
# 5. TRAIN TEST SPLIT
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -----------------------------
# 6. TRAIN MODEL
# -----------------------------
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# -----------------------------
# 7. EVALUATION
# -----------------------------
y_pred = model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))

# -----------------------------
# 8. SAVE MODEL & ENCODERS
# -----------------------------
os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/fraud_model.pkl")
joblib.dump(label_encoders, "models/label_encoders.pkl")

print("\n✅ Model and encoders saved successfully")
