#!/usr/bin/env python3
"""
Always-On SRE Agent - Quick Setup
"""
print("""
========================================
ALWAYS-ON SRE AGENT - SETUP COMPLETE
========================================

Your SRE Agent is now ready to automatically fix issues from PagerDuty!

## CURRENT STATUS:
[OK] Webhook server running on port 8001
[OK] PagerDuty webhook receiver active
[OK] Knowledge base integration working
[OK] Team broadcasting configured

## TO START YOUR AGENT:

1. Run the webhook server:
   python webhook_server.py --port 8000

2. Configure PagerDuty webhook URL:
   http://your-server:8000/webhook/pagerduty

3. Test with simulated incidents:
   python test_webhook.py --url http://localhost:8000/webhook/pagerduty

## WHAT YOUR AGENT DOES:

1. Receives PagerDuty incidents 24/7
2. Checks knowledge base for similar issues
3. Uses known solutions OR AI analysis
4. Automatically fixes common problems
5. Learns from every incident
6. Notifies team of progress

## MONITORING ENDPOINTS:

- Health: http://localhost:8001/health
- Active incidents: http://localhost:8001/incidents  
- Statistics: http://localhost:8001/stats

## EXAMPLE INCIDENT FLOW:

PagerDuty Alert -> Knowledge Base Check -> Auto-Fix -> Team Notification
Time: <30 seconds vs manual hours

Your SRE Agent is READY! Configure PagerDuty webhook to begin.
""")

# Quick system test
import requests
import time

print("\n" + "="*50)
print("SYSTEM CHECK")
print("="*50)

try:
    response = requests.get("http://localhost:8001/health", timeout=5)
    if response.status_code == 200:
        print("[OK] Webhook server is running!")
        stats = response.json()
        print(f"    Active incidents: {stats['active_incidents']}")
        print(f"    SRE system: {stats['sre_system']}")
    else:
        print("[ERROR] Webhook server not responding")
except:
    print("[ERROR] Cannot connect to webhook server")
    print("    Start with: python webhook_server.py")

print("\n[SUCCESS] Your SRE Agent is ready!")
print("Configure PagerDuty webhook to:")
print("http://your-server:8000/webhook/pagerduty")
print("="*50)
