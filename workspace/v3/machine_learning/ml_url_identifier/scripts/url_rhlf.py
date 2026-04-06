import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Load feedback data
with open('x:/Journeyman_Jobs/v3/machine_learning/data/feedback_data.json') as f:
    feedback_data = json.load(f)

# Filter out entries with empty or missing labels
feedback_data = [item for item in feedback_data if item['correct_classification']]

# Extract URLs and labels from feedback data
urls = [item['input'].replace('* ', '').replace('<', '').replace('>', '') for item in feedback_data]
labels = [item['correct_classification'] for item in feedback_data]

# Vectorize the URLs
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(urls)

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, labels, test_size=0.2, random_state=42)

# Train the classifier
classifier = LogisticRegression()
classifier.fit(X_train, y_train)

# Evaluate the classifier
predictions = classifier.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
report = classification_report(y_test, predictions)

# Log the accuracy and classification report
with open('model_log.txt', 'w') as log_file:
    log_file.write(f'Accuracy: {accuracy}\n')
    log_file.write(f'Classification Report:\n{report}\n')

print(f'Accuracy: {accuracy}')
print(f'Classification Report:\n{report}')

# You can now use the classifier to classify new URLs
new_urls = ['http://example.com', 'http://example.org']
new_X = vectorizer.transform(new_urls)
new_predictions = classifier.predict(new_X)
print(new_predictions)