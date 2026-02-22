#!/usr/bin/env python3
"""
Simple Webhook Test - Shows exact format to send
"""
import sys
import os
import requests
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_webhook_format():
    """Test different webhook formats"""
    
    webhook_url = "http://localhost:8000/webhook/pagerduty"
    
    # Format 1: Simple PagerDuty format
    simple_format = {
        "type": "incident.trigger",
        "incident": {
            "id": "TEST001",
            "title": "CRITICAL: High CPU usage on web server",
            "body": "CPU usage at 95% on web-server-01",
            "severity": "critical",
            "urgency": "high",
            "status": "triggered",
            "created_at": "2026-02-22T15:00:00Z",
            "service": {
                "id": "P12345",
                "name": "web-api"
            }
        }
    }
    
    # Format 2: PagerDuty V2 format
    v2_format = {
        "type": "incident.trigger",
        "data": {
            "incident": {
                "id": "TEST002", 
                "title": "Database connection pool exhausted",
                "body": "Database connections at 98/100",
                "severity": "error",
                "urgency": "high",
                "status": "triggered",
                "created_at": "2026-02-22T15:00:00Z",
                "service": {
                    "id": "P12346",
                    "name": "database"
                }
            }
        }
    }
    
    print("TESTING WEBHOOK FORMATS")
    print("=" * 50)
    
    formats_to_test = [
        ("Simple Format", simple_format),
        ("V2 Format", v2_format)
    ]
    
    for name, data in formats_to_test:
        print(f"\nTesting {name}:")
        print(f"URL: {webhook_url}")
        print(f"Data: {json.dumps(data, indent=2)}")
        
        try:
            response = requests.post(webhook_url, json=data, timeout=10)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            
            if response.status_code == 200:
                print(f"[SUCCESS] {name} works!")
            else:
                print(f"[FAILED] {name} failed")
                
        except Exception as e:
            print(f"[ERROR] {name}: {str(e)}")
    
    print("\n" + "=" * 50)
    print("WEBHOOK CONFIGURATION INSTRUCTIONS:")
    print("=" * 50)
    print("1. SERVER IS RUNNING: http://localhost:8000")
    print("2. WEBHOOK ENDPOINT: http://localhost:8000/webhook/pagerduty")
    print("3. PAGERDUTY SETUP:")
    print("   - Go to PagerDuty → Integrations → Webhooks")
    print("   - Add new webhook")
    print("   - Set URL: http://YOUR-SERVER:8000/webhook/pagerduty")
    print("   - Select events: Incident Triggered, Acknowledged, Resolved")
    print("4. FOR TESTING: Use the formats above or run:")
    print("   python test_webhook.py --url http://localhost:8000/webhook/pagerduty")

if __name__ == "__main__":
    test_webhook_format()
