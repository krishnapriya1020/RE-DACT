import pandas as pd
from sklearn.preprocessing import LabelEncoder
import joblib

# Load saved model
model = joblib.load("outputs/redact_model.pkl")

features = [
    "File_Type",
    "Reviewer",
    "PII_Count",
    "Processing_Time_sec",
    "Accuracy_Percentage"
]

print("\n--- Enter Document Details ---")

file_type = input("File Type (PDF / Word / Excel / Text): ")
reviewer = input("Reviewer (Human / Auto): ")
pii = int(input("PII Count: "))
time_taken = float(input("Processing Time (seconds): "))
accuracy = float(input("Accuracy Percentage: "))

data = pd.DataFrame([[file_type, reviewer, pii, time_taken, accuracy]], columns=features)

# Encode categorical inputs
le = LabelEncoder()
for col in ["File_Type", "Reviewer"]:
    data[col] = le.fit_transform(data[col])

prediction = model.predict(data)[0]

status_map = {0: "Completed", 1: "Pending", 2: "Error"}

print("\nPredicted Redaction Status:", status_map.get(prediction, prediction))
