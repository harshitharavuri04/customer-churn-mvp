
import requests
import json

# API base URL
BASE_URL = "http://localhost:5000"

# Test data
test_customer = {
    "customerID": "API-TEST-001",
    "gender": "Male",
    "SeniorCitizen": 0,
    "Partner": "No", 
    "Dependents": "No",
    "tenure": 6,
    "PhoneService": "Yes",
    "InternetService": "Fiber optic",
    "Contract": "Month-to-month",
    "PaymentMethod": "Electronic check",
    "MonthlyCharges": 85.0,
    "TotalCharges": 510.0
}

def test_api():
    """Test the API endpoints"""

    # Test health check
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health check: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Health check failed: {e}")

    # Test single prediction
    print("\nTesting single prediction...")
    try:
        response = requests.post(f"{BASE_URL}/predict", json=test_customer)
        if response.status_code == 200:
            result = response.json()
            if 'error' not in result:
                print(f"Prediction: {result['churn_probability']:.2%} - {result['risk_level']}")
            else:
                print(f"Prediction error: {result['error']}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Single prediction failed: {e}")

    # Test batch prediction
    print("\nTesting batch prediction...")
    try:
        batch_customers = [test_customer, test_customer.copy()]
        batch_customers[1]["customerID"] = "API-TEST-002"
        batch_customers[1]["tenure"] = 36
        batch_customers[1]["Contract"] = "Two year"

        response = requests.post(f"{BASE_URL}/predict_batch", json=batch_customers)
        if response.status_code == 200:
            results = response.json()
            if 'predictions' in results:
                print(f"Batch predictions: {len(results['predictions'])} customers processed")
            else:
                print(f"Batch error: {results.get('error', 'Unknown error')}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Batch prediction failed: {e}")

if __name__ == "__main__":
    test_api()
