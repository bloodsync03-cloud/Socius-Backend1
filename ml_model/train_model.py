import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report
import joblib

print("1. Loading dataset...")
# Load the CSV file we just created
df = pd.read_csv('dataset.csv')

# 'text' is the comment, 'label' is 1 (Bullying) or 0 (Safe)
X = df['text']
y = df['label']

print("2. Splitting data into training and testing sets...")
# We use 80% of data to train, and 20% to test its accuracy
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("3. Applying TF-IDF Vectorization...")
# This converts the text into numerical features
vectorizer = TfidfVectorizer(lowercase=True, stop_words='english')
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

print("4. Training the Machine Learning Model (Linear SVC)...")
# LinearSVC is a fast and highly accurate algorithm for text classification
model = LinearSVC()
model.fit(X_train_tfidf, y_train)

print("5. Evaluating Accuracy...")
# Let's see how well it learned!
predictions = model.predict(X_test_tfidf)
accuracy = accuracy_score(y_test, predictions)
print(f"Model Accuracy: {accuracy * 100:.2f}%")

print("6. Saving the model and vectorizer for Django to use...")
# We save these as .pkl files so your views.py can load them instantly
joblib.dump(vectorizer, 'tfidf_vectorizer.pkl')
joblib.dump(model, 'cyberbullying_model.pkl')

print("Success! Model training complete. .pkl files generated.")