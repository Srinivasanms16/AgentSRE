#!/usr/bin/env python3
"""
PagerDuty Webhook Simulator
Tests the SRE Agent by sending simulated PagerDuty webhooks
"""
import asyncio
import json
import requests
from datetime import datetime
from typing import Dict, Any

class PagerDutySimulator:
    def __init__(self, webhook_url: str = "http://localhost:8000/webhook/pagerduty"):
        self.webhook_url = webhook_url
        
    def create_incident_webhook(self, incident_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a PagerDuty-style webhook payload"""
        return {
            "type": "incident.trigger",
            "data": {
                "incident": incident_data
            },
            "occurred_at": datetime.now().isoformat()
        }
    
    def sample_critical_incident(self) -> Dict[str, Any]:
        """Create a sample critical incident"""
        return {
            "id": f"PD{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "title": "CRITICAL: High CPU usage on production web server",
            "body": "CPU usage is at 95% on web-server-01. Database connections are failing. The server is not responding to health checks.",
            "severity": "critical",
            "urgency": "high",
            "status": "triggered",
            "created_at": datetime.now().isoformat(),
            "service": {
                "id": "P12345",
                "name": "web-api",
                "type": "service"
            },
            "assignments": [
                {
                    "assignee": {
                        "id": "U12345",
                        "summary": "SRE Team"
                    }
                }
            ],
            "incident_key": "web-server-cpu-001",
            "escalation_policy": {
                "id": "EP12345",
                "name": "Production Escalation"
            }
        }
    
    def sample_database_incident(self) -> Dict[str, Any]:
        """Create a sample database incident"""
        return {
            "id": f"PD{datetime.now().strftime('%Y%m%d%H%M%S')}DB",
            "title": "Database connection pool exhausted",
            "body": "Database connection pool has reached maximum capacity. Current connections: 98/100. Error rate: 15%. Response time: 2000ms",
            "severity": "error",
            "urgency": "high", 
            "status": "triggered",
            "created_at": datetime.now().isoformat(),
            "service": {
                "id": "P12346",
                "name": "database",
                "type": "service"
            },
            "assignments": [
                {
                    "assignee": {
                        "id": "U12345",
                        "summary": "SRE Team"
                    }
                }
            ],
            "incident_key": "db-connections-001"
        }
    
    def sample_memory_incident(self) -> Dict[str, Any]:
        """Create a sample memory incident"""
        return {
            "id": f"PD{datetime.now().strftime('%Y%m%d%H%M%S')}MEM",
            "title": "High memory usage detected",
            "body": "Memory usage is at 87% on api-server-02. Swap usage is increasing. Application response time degraded.",
            "severity": "warning",
            "urgency": "medium",
            "status": "triggered", 
            "created_at": datetime.now().isoformat(),
            "service": {
                "id": "P12347",
                "name": "api-service",
                "type": "service"
            },
            "assignments": [
                {
                    "assignee": {
                        "id": "U12345",
                        "summary": "SRE Team"
                    }
                }
            ],
            "incident_key": "memory-high-002"
        }
    
    async def send_webhook(self, webhook_data: Dict[str, Any]) -> bool:
        """Send webhook to the SRE agent"""
        try:
            print(f"\n{'='*60}")
            print(f"SENDING PAGERDUTY WEBHOOK")
            print(f"{'='*60}")
            print(f"Incident ID: {webhook_data['data']['incident']['id']}")
            print(f"Title: {webhook_data['data']['incident']['title']}")
            print(f"Severity: {webhook_data['data']['incident']['severity']}")
            print(f"Service: {webhook_data['data']['incident']['service']['name']}")
            print(f"Webhook URL: {self.webhook_url}")
            print("-" * 60)
            
            response = requests.post(
                self.webhook_url,
                json=webhook_data,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"[SUCCESS] Webhook sent successfully!")
                print(f"Response: {result}")
                return True
            else:
                print(f"[FAILED] Webhook failed with status {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            print(f"[ERROR] Cannot connect to webhook server at {self.webhook_url}")
            print("Make sure the webhook server is running!")
            return False
        except Exception as e:
            print(f"[ERROR] Error sending webhook: {str(e)}")
            return False
    
    async def run_test_scenarios(self):
        """Run multiple test scenarios"""
        print("PAGERDUTY WEBHOOK SIMULATOR")
        print("=" * 60)
        print("Testing SRE Agent with simulated PagerDuty incidents...")
        
        scenarios = [
            ("Critical CPU Incident", self.sample_critical_incident()),
            ("Database Connection Incident", self.sample_database_incident()),
            ("High Memory Incident", self.sample_memory_incident())
        ]
        
        results = []
        
        for scenario_name, incident_data in scenarios:
            print(f"\n[TEST] Testing Scenario: {scenario_name}")
            
            # Create webhook payload
            webhook_data = self.create_incident_webhook(incident_data)
            
            # Send webhook
            success = await self.send_webhook(webhook_data)
            results.append((scenario_name, success))
            
            # Wait a bit between incidents
            await asyncio.sleep(2)
        
        # Summary
        print(f"\n{'='*60}")
        print("TEST SUMMARY")
        print(f"{'='*60}")
        
        for scenario_name, success in results:
            status = "[SUCCESS]" if success else "[FAILED]"
            print(f"{scenario_name}: {status}")
        
        total_success = sum(1 for _, success in results if success)
        print(f"\nTotal: {total_success}/{len(results)} scenarios successful")
        
        if total_success == len(results):
            print("\n[SUCCESS] All tests passed! Your SRE Agent is ready!")
        else:
            print("\n[WARNING] Some tests failed. Check the server logs.")

async def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="PagerDuty Webhook Simulator")
    parser.add_argument("--url", default="http://localhost:8000/webhook/pagerduty", 
                       help="Webhook URL to send incidents to")
    parser.add_argument("--scenario", choices=["critical", "database", "memory", "all"], 
                       default="all", help="Which scenario to test")
    
    args = parser.parse_args()
    
    simulator = PagerDutySimulator(args.url)
    
    if args.scenario == "all":
        await simulator.run_test_scenarios()
    else:
        # Run single scenario
        scenarios = {
            "critical": ("Critical CPU Incident", simulator.sample_critical_incident()),
            "database": ("Database Connection Incident", simulator.sample_database_incident()),
            "memory": ("High Memory Incident", simulator.sample_memory_incident())
        }
        
        scenario_name, incident_data = scenarios[args.scenario]
        print(f"Testing single scenario: {scenario_name}")
        
        webhook_data = simulator.create_incident_webhook(incident_data)
        success = await simulator.send_webhook(webhook_data)
        
        if success:
            print("\n[SUCCESS] Test successful!")
        else:
            print("\n[FAILED] Test failed!")

if __name__ == "__main__":
    asyncio.run(main())
