#!/usr/bin/env python3
import requests
import json

# Test prediction API
url = 'http://127.0.0.1:5000/api/predict'
headers = {'Content-Type': 'application/json'}
data = {
    'attendance': 45,
    'marks': 30,
    'engagement': 25
}

try:
    response = requests.post(url, json=data, headers=headers)
    print("Status Code:", response.status_code)
    result = response.json()
    print("Response:", json.dumps(result, indent=2))
    
    if 'explanation' in result:
        print("\nExplanations:")
        for i, exp in enumerate(result['explanation'], 1):
            print(f"{i}. {exp}")
except Exception as e:
    print("Error:", e)
