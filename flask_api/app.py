from flask import Flask, request, jsonify
import joblib
import re
from urllib.parse import urlparse
import scipy.sparse as sp
import numpy as np

app = Flask(__name__)

# Load the model, vectorizer, and scaler
model = joblib.load('flask_api/phishing_model.pkl')
vectorizer = joblib.load('flask_api/vectorizer.pkl')
scaler = joblib.load('flask_api/scaler.pkl')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get the data from the POST request
        data = request.get_json()

        # Validate input data
        if 'text' not in data:
            return jsonify({'error': 'Missing text field in the request'}), 400

        text = data['text']
        print(f"Received text: {text}")

        # Extract and process features from the input data
        urls = extract_urls(text)
        url_features_list = url_features(urls)
        clean_text, _ = clean_text_and_extract_features(text)

        print(f"Clean text: {clean_text}")
        print(f"URL features: {url_features_list}")

        # Vectorize the text
        text_vector = vectorizer.transform([clean_text])

        # Ensure URL features match the expected length
        expected_length = 1404  # Assuming 1404 is the expected length
        url_features_padded = pad_features(url_features_list, expected_length)
        print(f"Padded URL features length: {len(url_features_padded)}")

        # Scale the URL features
        url_features_scaled = scaler.transform([url_features_padded])
        print(f"Scaled URL features shape: {url_features_scaled.shape}")

        # Combine text vectors with URL features
        text_vector = sp.csr_matrix(text_vector)
        url_features_vector = sp.csr_matrix(url_features_scaled)
        combined_vector = sp.hstack((text_vector, url_features_vector))

        # Make the prediction
        prediction = model.predict(combined_vector)
        
        # Ensure the prediction is converted to a standard Python type
        prediction_result = int(prediction[0])

        # Return the result as JSON
        return jsonify({'prediction': prediction_result})
    except Exception as e:
        # Handle exceptions and return an error message
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Utility functions
def extract_urls(text):
    if not isinstance(text, str):
        return []
    urls = re.findall(r'http\S+', text)
    return urls

def url_features(urls):
    features = []
    for url in urls:
        try:
            parsed_url = urlparse(url)
            features.append(len(parsed_url.netloc))  
            features.append(len(parsed_url.path))  
            features.append(parsed_url.netloc.count('.'))  
        except ValueError as ve:
            print(f"Value error parsing URL: {url}, {ve}")
            features.extend([0, 0, 0])  
        except Exception as e:
            print(f"General error parsing URL: {url}, {e}")
            features.extend([0, 0, 0])  
    return features

def pad_features(features, expected_length):
    """Pad the features list to match the expected number of features."""
    current_length = len(features)
    if current_length < expected_length:
        features += [0] * (expected_length - current_length)
    return features

def clean_text_and_extract_features(text):
    urls = extract_urls(text)
    features = url_features(urls)
    text = re.sub(r'http\S+', '', text)  
    text = re.sub(r'\W', ' ', text)  
    text = re.sub(r'\s+', ' ', text)  
    text = text.lower() 
    return text, features

if __name__ == '__main__':
    app.run(debug=True)
