import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

# -------- STEP 1: Load Dataset --------
df = pd.read_excel("data/NEXORA_cleaned.xlsx")
print("Dataset loaded successfully")
print("Rows & Columns:", df.shape)

# -------- STEP 2: Select Features & Target --------
target = "Redaction_Status"

features = [
    "File_Type",
    "Reviewer",
    "PII_Count",
    "Processing_Time_sec",
    "Accuracy_Percentage"
]

df = df[features + [target]].dropna()

# -------- STEP 3: Encode Categorical Columns --------
le = LabelEncoder()
for col in ["File_Type", "Reviewer", target]:
    df[col] = le.fit_transform(df[col])

# -------- STEP 4: Split Data --------
X = df[features]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -------- STEP 5: Train Model --------
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# -------- STEP 6: Evaluate Model --------
y_pred = model.predict(X_test)

print("\nModel Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred))

print("\n🎯 Model training completed successfully!")

# -------- STEP 7: Feature Importance Graph --------
import matplotlib.pyplot as plt

importance = model.feature_importances_

plt.bar(features, importance)
plt.xticks(rotation=45)
plt.title("Feature Importance - RE-DACT Model")
plt.ylabel("Importance Score")
plt.tight_layout()

# Show graph but don't freeze execution
plt.show(block=False)
plt.pause(3)
plt.close()

# -------- STEP 8: Save Model (Auto-create folder) --------
import os
os.makedirs("outputs", exist_ok=True)

import joblib
save_path = os.path.abspath("outputs/redact_model.pkl")
joblib.dump(model, save_path)

print("\n🎯 Model saved successfully at:")
print(save_path)
