#!/usr/bin/env python3
"""
PagerDuty Webhook Receiver for Agentic SRE System
Receives webhooks from PagerDuty and automatically processes incidents
"""
import asyncio
import json
import sys
import os
from datetime import datetime
from typing import Dict, Any
import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import uvicorn

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.main import AgenticSRESystem
from src.models import Alert, Incident, AlertSeverity, IncidentStatus

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="SRE Agent Webhook Receiver", version="1.0.0")

# Initialize SRE System (global instance)
sre_system = None

class PagerDutyWebhookReceiver:
    def __init__(self):
        self.sre_system = AgenticSRESystem()
        self.processing_incidents = set()  # Track incidents being processed
        
    async def initialize(self):
        """Initialize the SRE system"""
        logger.info("Initializing SRE Agent...")
        # The SRE system is already initialized in __init__
        logger.info("SRE Agent ready to receive incidents!")
        
    def parse_pagerduty_alert(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse PagerDuty webhook data into alert format"""
        
        # Extract incident information
        incident = webhook_data.get('incident', {})
        
        # Map PagerDuty severity to our severity levels
        severity_mapping = {
            'critical': AlertSeverity.CRITICAL,
            'error': AlertSeverity.HIGH,
            'warning': AlertSeverity.MEDIUM,
            'info': AlertSeverity.LOW
        }
        
        pd_severity = incident.get('severity', 'warning').lower()
        severity = severity_mapping.get(pd_severity, AlertSeverity.MEDIUM)
        
        # Extract service and context
        service = incident.get('service', {}).get('name', 'unknown')
        
        # Build alert data
        alert_data = {
            'id': incident.get('id', f"pd-{datetime.now().strftime('%Y%m%d%H%M%S')}"),
            'source': 'pagerduty',
            'severity': severity.value,
            'message': incident.get('title', 'PagerDuty Incident'),
            'timestamp': incident.get('created_at', datetime.now().isoformat()),
            'metadata': {
                'pagerduty_incident_id': incident.get('id'),
                'service': service,
                'urgency': incident.get('urgency', 'medium'),
                'status': incident.get('status', 'triggered'),
                'incident_key': incident.get('incident_key', ''),
                'assignee': incident.get('assignments', [{}])[0].get('assignee', {}).get('summary', 'unassigned')
            },
            'metrics': self._extract_metrics(incident),
            'logs': self._extract_logs(incident)
        }
        
        return alert_data
    
    def _extract_metrics(self, incident: Dict[str, Any]) -> Dict[str, float]:
        """Extract metrics from PagerDuty incident"""
        metrics = {}
        
        # Try to extract numeric values from the incident body
        body = incident.get('body', '')
        if body:
            # Simple regex-like extraction for common metrics
            import re
            
            # CPU usage
            cpu_match = re.search(r'cpu[:\s]*(\d+(?:\.\d+)?)%', body.lower())
            if cpu_match:
                metrics['cpu_usage'] = float(cpu_match.group(1))
            
            # Memory usage
            mem_match = re.search(r'memory[:\s]*(\d+(?:\.\d+)?)%', body.lower())
            if mem_match:
                metrics['memory_usage'] = float(mem_match.group(1))
            
            # Error rate
            error_match = re.search(r'error[:\s]*(\d+(?:\.\d+)?)%', body.lower())
            if error_match:
                metrics['error_rate'] = float(error_match.group(1))
        
        return metrics
    
    def _extract_logs(self, incident: Dict[str, Any]) -> list:
        """Extract log entries from PagerDuty incident"""
        logs = []
        
        # Add incident details as log entries
        if incident.get('title'):
            logs.append(f"TITLE: {incident['title']}")
        
        if incident.get('body'):
            logs.append(f"BODY: {incident['body']}")
        
        if incident.get('service', {}).get('name'):
            logs.append(f"SERVICE: {incident['service']['name']}")
        
        return logs
    
    async def process_pagerduty_incident(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a PagerDuty incident through the SRE workflow"""
        
        try:
            # Parse the alert
            alert_data = self.parse_pagerduty_alert(webhook_data)
            incident_id = alert_data['id']
            
            # Check if already processing
            if incident_id in self.processing_incidents:
                logger.info(f"Incident {incident_id} already being processed")
                return {"status": "already_processing", "incident_id": incident_id}
            
            self.processing_incidents.add(incident_id)
            
            logger.info(f"Processing PagerDuty incident: {incident_id}")
            logger.info(f"Alert: {alert_data['message']}")
            logger.info(f"Severity: {alert_data['severity']}")
            logger.info(f"Service: {alert_data['metadata']['service']}")
            
            # Process through SRE system
            result = await self.sre_system.process_alert(alert_data)
            
            # Log results
            if result.get('status') == 'failed':
                logger.error(f"Failed to process incident {incident_id}: {result.get('error')}")
            else:
                logger.info(f"Successfully processed incident {incident_id}")
                logger.info(f"Status: {result.get('status')}")
                logger.info(f"Root Cause: {result.get('root_cause')}")
                logger.info(f"Actions taken: {len(result.get('executed_actions', []))}")
            
            # Remove from processing set
            self.processing_incidents.discard(incident_id)
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing PagerDuty incident: {str(e)}")
            # Remove from processing set on error
            if 'incident_id' in locals():
                self.processing_incidents.discard(incident_id)
            return {"status": "error", "error": str(e)}

# Global webhook receiver
webhook_receiver = PagerDutyWebhookReceiver()

@app.on_event("startup")
async def startup_event():
    """Initialize the SRE system when the server starts"""
    await webhook_receiver.initialize()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "SRE Agent Webhook Receiver",
        "timestamp": datetime.now().isoformat(),
        "active_incidents": len(webhook_receiver.processing_incidents)
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "sre_system": "initialized",
        "active_incidents": len(webhook_receiver.processing_incidents),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/webhook/pagerduty")
async def pagerduty_webhook(request: Request):
    """Receive PagerDuty webhooks"""
    
    try:
        # Get webhook data
        webhook_data = await request.json()
        
        # Log incoming webhook
        logger.info(f"Received PagerDuty webhook: {webhook_data.get('type', 'unknown')}")
        
        # PagerDuty sends different formats, handle both
        incident_data = None
        
        # Try different PagerDuty webhook formats
        if 'incident' in webhook_data:
            incident_data = webhook_data['incident']
        elif 'data' in webhook_data and 'incident' in webhook_data['data']:
            incident_data = webhook_data['data']['incident']
        elif 'messages' in webhook_data:
            # V2 webhook format
            for message in webhook_data.get('messages', []):
                if 'data' in message and 'incident' in message['data']:
                    incident_data = message['data']['incident']
                    break
        
        if not incident_data:
            # For testing, accept the webhook without strict validation
            logger.warning("Could not extract incident data, processing anyway for testing")
            incident_data = webhook_data
        
        # Process the incident asynchronously
        # Create a wrapper that looks like PagerDuty format
        wrapped_data = {'incident': incident_data}
        result = await webhook_receiver.process_pagerduty_incident(wrapped_data)
        
        return JSONResponse({
            "status": "received",
            "incident_id": incident_data.get('id', 'unknown'),
            "processing_status": result.get('status'),
            "message": "Incident is being processed by SRE Agent"
        })
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in webhook")
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@app.get("/incidents")
async def get_active_incidents():
    """Get currently processing incidents"""
    return {
        "active_incidents": list(webhook_receiver.processing_incidents),
        "count": len(webhook_receiver.processing_incidents)
    }

@app.get("/stats")
async def get_system_stats():
    """Get system statistics"""
    try:
        # Get knowledge base stats
        kb_stats = await webhook_receiver.sre_system.knowledge_base.get_statistics()
        
        return {
            "sre_agent": "running",
            "active_incidents": len(webhook_receiver.processing_incidents),
            "knowledge_base": kb_stats,
            "uptime": "since server start"
        }
    except Exception as e:
        return {"error": str(e)}

def run_server(host: str = "0.0.0.0", port: int = 8000):
    """Run the webhook server"""
    print(f"""
    ========================================
    SRE AGENT WEBHOOK RECEIVER
    ========================================
    
    Starting server on http://{host}:{port}
    
    Endpoints:
    - GET  /           : Health check
    - GET  /health     : Detailed health
    - POST /webhook/pagerduty : PagerDuty webhook
    - GET  /incidents  : Active incidents
    - GET  /stats      : System statistics
    
    PagerDuty Setup:
    1. Go to PagerDuty Integration Settings
    2. Add new webhook integration
    3. Set webhook URL: http://{host}:{port}/webhook/pagerduty
    4. Select incident events to send
    
    Your SRE Agent will now automatically fix issues!
    
    ========================================
    """)
    
    uvicorn.run(app, host=host, port=port, log_level="info")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="SRE Agent Webhook Receiver")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    
    args = parser.parse_args()
    
    run_server(host=args.host, port=args.port)
