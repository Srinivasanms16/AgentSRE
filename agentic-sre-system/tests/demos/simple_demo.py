#!/usr/bin/env python3
"""
Simple demo for the Agentic SRE System
"""
import asyncio
import sys
import os
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.models import Alert, Incident, AlertSeverity, IncidentStatus
from src.knowledge_base import KnowledgeBaseClient

async def simple_demo():
    """Simple demo showing knowledge base functionality"""
    print("Agentic SRE System - Simple Demo")
    print("=" * 50)
    
    # Initialize knowledge base
    kb = KnowledgeBaseClient("demo_knowledge_base.json")
    
    # Create a sample alert
    alert = Alert(
        id="demo-001",
        source="prometheus",
        severity=AlertSeverity.HIGH,
        message="High CPU usage detected on web-server-01",
        timestamp=datetime.now(),
        metadata={
            "service": "web-api",
            "instance": "web-server-01",
            "namespace": "production"
        },
        metrics={
            "cpu_usage": 85.2,
            "memory_usage": 67.8,
            "request_rate": 1250.5
        },
        logs=[
            "ERROR: Database connection timeout",
            "WARN: Slow query detected: SELECT * FROM users WHERE id = 12345",
            "ERROR: Failed to process request: Connection pool exhausted"
        ]
    )
    
    print("Sample Alert:")
    print(f"   ID: {alert.id}")
    print(f"   Source: {alert.source}")
    print(f"   Severity: {alert.severity}")
    print(f"   Message: {alert.message}")
    print(f"   Service: {alert.metadata['service']}")
    print(f"   CPU Usage: {alert.metrics['cpu_usage']}%")
    print()
    
    # Check knowledge base for similar incidents
    print("Checking knowledge base for similar incidents...")
    similar_incidents = await kb.search_similar_incidents(alert, threshold=0.6)
    
    if similar_incidents:
        print(f"Found {len(similar_incidents)} similar incidents:")
        for i, incident_data in enumerate(similar_incidents, 1):
            print(f"   {i}. Similarity: {incident_data['similarity']:.2f}")
            print(f"      Root Cause: {incident_data['incident']['root_cause']}")
            print(f"      Solution: {incident_data['solution'].get('summary', 'No solution')}")
    else:
        print("No similar incidents found in knowledge base")
        print("Would proceed with AI analysis and team notification")
    
    print()
    
    # Simulate adding a resolved incident to knowledge base
    print("Adding sample resolved incident to knowledge base...")
    
    incident = Incident(
        id="inc-demo-001",
        alert=alert,
        status=IncidentStatus.RESOLVED,
        root_cause="Database connection pool exhaustion",
        confidence=0.85,
        risk_score=0.7,
        recommended_actions=[
            "Increase database connection pool size",
            "Restart affected API instances",
            "Monitor system metrics for 5 minutes"
        ],
        executed_actions=[
            "✓ Increase database connection pool size",
            "✓ Restart affected API instances", 
            "✓ Monitor system metrics for 5 minutes"
        ]
    )
    
    solution = {
        "summary": "Resolved database connection pool exhaustion by increasing pool size and restarting services",
        "effectiveness": 1.0,
        "lessons_learned": [
            "Database connection pool sizing is critical for high traffic",
            "Monitoring connection pool health can prevent incidents"
        ],
        "tags": ["prometheus", "web-api", "database"]
    }
    
    await kb.add_incident_solution(incident, solution)
    print("Incident added to knowledge base")
    
    # Show knowledge base statistics
    print()
    print("Knowledge Base Statistics:")
    stats = await kb.get_statistics()
    print(f"   Total Incidents: {stats['total_incidents']}")
    print(f"   Resolved Incidents: {stats['resolved_incidents']}")
    print(f"   Resolution Rate: {stats['resolution_rate']:.2%}")
    print(f"   Total Patterns: {stats['total_patterns']}")
    
    print()
    print("Demo completed successfully!")
    print("The knowledge base file 'demo_knowledge_base.json' has been created.")

if __name__ == "__main__":
    asyncio.run(simple_demo())
