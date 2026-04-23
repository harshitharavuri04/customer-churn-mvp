
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Load model and prediction service
model = joblib.load('../models/xgboost_best.pkl')
prediction_service = ChurnPredictionService(model, preprocessor, feature_list)

@app.route('/')
def home():
    """API home page"""
    return {
        'message': 'Customer Churn Prediction API',
        'version': '1.0.0',
        'endpoints': {
            '/predict': 'POST - Predict churn for single customer',
            '/predict_batch': 'POST - Predict churn for multiple customers',
            '/stats': 'GET - Get prediction statistics',
            '/health': 'GET - Health check'
        }
    }

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return {
        'status': 'healthy',
        'model_loaded': model is not None,
        'timestamp': datetime.now().isoformat()
    }

@app.route('/predict', methods=['POST'])
def predict_churn():
    """Predict churn probability for single customer"""
    try:
        customer_data = request.json
        result = prediction_service.predict_churn_probability(customer_data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/predict_batch', methods=['POST'])
def predict_churn_batch():
    """Predict churn probability for multiple customers"""
    try:
        customers_data = request.json
        if not isinstance(customers_data, list):
            return jsonify({'error': 'Expected list of customers'}), 400

        results = prediction_service.predict_batch(customers_data)
        return jsonify({'predictions': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/stats')
def get_stats():
    """Get prediction statistics"""
    stats = prediction_service.get_prediction_stats()
    return jsonify(stats)

if __name__ == '__main__':
    print("Starting Customer Churn Prediction API...")
    print("API will be available at: http://localhost:5000")
    print("API documentation at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
