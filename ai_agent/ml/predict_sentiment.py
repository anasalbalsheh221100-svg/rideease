import joblib
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(BASE_DIR, "sentiment_model.pkl"))
vectorizer = joblib.load(os.path.join(BASE_DIR, "vectorizer.pkl"))

text = input("Enter a feedback: ")
X = vectorizer.transform([text])
pred = model.predict(X)[0]
print(f"🧠 Predicted sentiment: {pred}")
