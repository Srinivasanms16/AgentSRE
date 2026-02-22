#!/usr/bin/env python3
"""
Visual demo for the Agentic SRE System with clear output
"""
import asyncio
import sys
import os
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.models import Alert, Incident, AlertSeverity, IncidentStatus
from src.knowledge_base import KnowledgeBaseClient

def print_header(title):
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_section(title):
    print(f"\n{title}")
    print("-" * 40)

async def visual_demo():
    """Visual demo with clear step-by-step output"""
    
    print_header("AGENTIC SRE SYSTEM - VISUAL DEMO")
    
    # Step 1: Initialize knowledge base
    print_section("Step 1: Initializing Knowledge Base")
    kb = KnowledgeBaseClient("visual_demo_kb.json")
    print("[OK] Knowledge base initialized")
    
    # Step 2: Create incoming alert
    print_section("Step 2: New Alert Received")
    
    alert = Alert(
        id="alert-001",
        source="prometheus",
        severity=AlertSeverity.CRITICAL,
        message="HIGH CPU usage detected on web-server-01 - Database connections failing",
        timestamp=datetime.now(),
        metadata={
            "service": "web-api",
            "instance": "web-server-01",
            "namespace": "production"
        },
        metrics={
            "cpu_usage": 95.2,
            "memory_usage": 78.5,
            "request_rate": 2500.0,
            "db_connections": 98
        },
        logs=[
            "CRITICAL: Database connection pool exhausted!",
            "WARNING: CPU usage above 90% for 5 minutes",
            "ERROR: Failed to process request: No database connections available",
            "INFO: Current active connections: 98/100"
        ]
    )
    
    print(f"[ALERT] ID: {alert.id}")
    print(f"[SOURCE] {alert.source}")
    print(f"[SEVERITY] {alert.severity}")
    print(f"[MESSAGE] {alert.message}")
    print(f"[SERVICE] {alert.metadata['service']}")
    print(f"[CPU] {alert.metrics['cpu_usage']}%")
    print(f"[DB_CONNECTIONS] {alert.metrics['db_connections']}/100")
    
    # Step 3: Check knowledge base
    print_section("Step 3: Checking Knowledge Base")
    print("[SEARCH] Searching for similar incidents...")
    
    similar_incidents = await kb.search_similar_incidents(alert, threshold=0.6)
    
    if similar_incidents:
        print(f"[FOUND] {len(similar_incidents)} similar incidents!")
        for i, incident_data in enumerate(similar_incidents, 1):
            print(f"\n   [MATCH {i}]:")
            print(f"   [SIMILARITY] {incident_data['similarity']:.1%}")
            print(f"   [ROOT_CAUSE] {incident_data['incident']['root_cause']}")
            print(f"   [SOLUTION] {incident_data['solution'].get('summary', 'No solution stored')}")
            
            if incident_data['similarity'] > 0.8:
                print("   [HIGH_SIMILARITY] Will use this solution!")
            else:
                print("   [LOW_SIMILARITY] Will use AI analysis")
    else:
        print("[NO_MATCHES] No similar incidents found")
        print("[AI_ANALYSIS] Will proceed with AI analysis and notify team")
    
    # Step 4: Simulate resolution and add to knowledge base
    print_section("Step 4: Incident Resolution & Learning")
    
    incident = Incident(
        id="inc-001",
        alert=alert,
        status=IncidentStatus.RESOLVED,
        root_cause="Database connection pool exhaustion due to high traffic",
        confidence=0.92,
        risk_score=0.8,
        recommended_actions=[
            "[ACTION] Increase database connection pool size from 100 to 200",
            "[ACTION] Restart affected API instances", 
            "[ACTION] Monitor system metrics for 10 minutes",
            "[ACTION] Notify team of infrastructure scaling"
        ],
        executed_actions=[
            "[SUCCESS] Increased database connection pool size to 200",
            "[SUCCESS] Restarted web-api instances (3/3 successful)",
            "[SUCCESS] Monitored metrics - CPU down to 45%, DB connections 45/200",
            "[SUCCESS] Sent team notification about scaling"
        ]
    )
    
    solution = {
        "summary": "[RESOLVED] Critical database connection pool exhaustion by scaling connections and restarting services",
        "effectiveness": 1.0,
        "lessons_learned": [
            "Database connection pool sizing needs to account for traffic spikes",
            "Monitoring connection pool usage can prevent critical incidents",
            "Auto-scaling connection pools should be implemented"
        ],
        "tags": ["prometheus", "web-api", "database", "critical"]
    }
    
    print("[SAVE] Adding resolved incident to knowledge base...")
    await kb.add_incident_solution(incident, solution)
    print("[SUCCESS] Incident successfully added to knowledge base!")
    
    # Step 5: Show updated statistics
    print_section("Step 5: Knowledge Base Statistics")
    stats = await kb.get_statistics()
    
    print(f"[STATS] Total Incidents: {stats['total_incidents']}")
    print(f"[STATS] Resolved Incidents: {stats['resolved_incidents']}")
    print(f"[STATS] Resolution Rate: {stats['resolution_rate']:.1%}")
    print(f"[STATS] Learned Patterns: {stats['total_patterns']}")
    
    # Step 6: Demonstrate learning
    print_section("Step 6: Demonstrating System Learning")
    print("[LEARNING] Simulating similar alert in the future...")
    
    # Create similar alert
    future_alert = Alert(
        id="alert-002",
        source="prometheus",
        severity=AlertSeverity.HIGH,
        message="High CPU usage on web-server-02 - Database connections critical",
        timestamp=datetime.now(),
        metadata={"service": "web-api", "instance": "web-server-02"},
        metrics={"cpu_usage": 88.0, "db_connections": 92}
    )
    
    future_similar = await kb.search_similar_incidents(future_alert, threshold=0.6)
    
    if future_similar:
        print(f"[LEARNING] System found {len(future_similar)} similar incidents!")
        print(f"[LEARNING] Best match similarity: {future_similar[0]['similarity']:.1%}")
        print("[OPTIMIZATION] System will use known solution instead of AI analysis!")
        print("[SAVINGS] AI costs saved, faster resolution achieved!")
    
    print_header("DEMO COMPLETED SUCCESSFULLY!")
    print("[RESULT] Knowledge base file: visual_demo_kb.json")
    print("[RESULT] System learned from the incident")
    print("[RESULT] Future similar incidents will be resolved faster")
    print("[RESULT] Team would be notified at each step")

if __name__ == "__main__":
    asyncio.run(visual_demo())
