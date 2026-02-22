#!/usr/bin/env python3
"""
Comprehensive Logging System Demo
Shows how all events are logged to build knowledge base
"""
import asyncio
import sys
import os
import json
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.logging_system import logging_system
from src.knowledge_extraction import knowledge_extractor
from src.models import Alert, Incident, AlertSeverity, IncidentStatus

async def demo_comprehensive_logging():
    """Demonstrate comprehensive logging system"""
    
    print("=" * 60)
    print("COMPREHENSIVE LOGGING SYSTEM DEMO")
    print("=" * 60)
    
    print("\n1. LOGGING INCIDENT DATA")
    print("-" * 50)
    
    # Create sample incident
    alert = Alert(
        id="cpu-001",
        source="prometheus",
        severity=AlertSeverity.CRITICAL,
        message="CRITICAL: High CPU usage on web-server-01 - Database connections failing",
        timestamp=datetime.now(),
        metadata={"service": "web-api"},
        metrics={"cpu_usage": 95.2, "db_connections": 98.0},
        logs=["ERROR: Database connection pool exhausted", "WARN: CPU at 95%"]
    )
    
    incident = Incident(
        id="inc-001",
        alert=alert,
        root_cause="Database connection pool exhaustion",
        confidence=0.85,
        risk_score=0.6,
        status=IncidentStatus.INVESTIGATING,
        created_at=datetime.now(),
        recommended_actions=["Increase DB pool size", "Restart service"],
        executed_actions=[]
    )
    
    # Log the incident
    await logging_system.log_incident({
        "id": incident.id,
        "alert": {
            "id": alert.id,
            "source": alert.source,
            "severity": alert.severity.value,
            "message": alert.message,
            "timestamp": alert.timestamp.isoformat(),
            "metadata": alert.metadata,
            "metrics": alert.metrics,
            "logs": alert.logs
        },
        "severity": alert.severity.value,
        "source": alert.source,
        "metadata": alert.metadata
    })
    
    print(f"[OK] Logged incident: {incident.id}")
    print(f"  - Alert: {alert.message}")
    print(f"  - Severity: {alert.severity.value}")
    print(f"  - Service: {alert.metadata.get('service')}")
    
    print("\n2. LOGGING DECISION MAKING")
    print("-" * 50)
    
    # Log decision to use knowledge base
    await logging_system.log_decision(incident.id, {
        "type": "knowledge_match",
        "decision": "use_kb_solution",
        "confidence": 0.92,
        "risk_assessment": {
            "similarity": 0.92,
            "success_rate": 0.95,
            "effectiveness": 0.89
        },
        "reasoning": "Found 92% similar incident with 95% success rate",
        "chosen_path": "execute_actions"
    })
    
    print("[OK] Logged decision: Use knowledge base solution")
    print(f"  - Confidence: 92%")
    print(f"  - Similarity: 92%")
    print(f"  - Success Rate: 95%")
    
    print("\n3. LOGGING ACTION EXECUTION")
    print("-" * 50)
    
    # Log action execution
    actions = [
        {
            "type": "automatic",
            "action": "increase_database_pool_size",
            "parameters": {"current_size": 100, "new_size": 200},
            "success": True,
            "execution_time": 2.5,
            "risk_score": 0.3,
            "result": {"status": "success", "new_pool_size": 200}
        },
        {
            "type": "automatic", 
            "action": "restart_web_service",
            "parameters": {"service": "web-api"},
            "success": True,
            "execution_time": 5.2,
            "risk_score": 0.4,
            "result": {"status": "success", "restart_time": "2024-01-01T12:05:00Z"}
        }
    ]
    
    for action in actions:
        await logging_system.log_action(incident.id, action)
        print(f"[OK] Logged action: {action['action']}")
        print(f"  - Type: {action['type']}")
        print(f"  - Success: {action['success']}")
        print(f"  - Execution Time: {action['execution_time']}s")
    
    print("\n4. LOGGING OUTCOME")
    print("-" * 50)
    
    # Log incident outcome
    await logging_system.log_outcome(incident.id, {
        "status": "resolved",
        "resolution_time": 180,  # 3 minutes
        "success": True,
        "cost_saved": 45.0,  # $45 saved
        "ai_calls_saved": 1,
        "knowledge_created": True,
        "knowledge_used": True,
        "lessons_learned": [
            "Action increase_database_pool_size was effective",
            "Action restart_web_service was effective"
        ]
    })
    
    print("[OK] Logged outcome: Resolved")
    print(f"  - Resolution Time: 3 minutes")
    print(f"  - Cost Saved: $45")
    print(f"  - AI Calls Saved: 1")
    print(f"  - Knowledge Created: True")
    
    print("\n5. FLUSHING LOGS TO DISK")
    print("-" * 50)
    
    # Flush all logs to ensure they're saved
    await logging_system.flush_all()
    print("[OK] All logs flushed to disk")
    
    print("\n6. VERIFYING LOGGED DATA")
    print("-" * 50)
    
    # Get logs for the incident
    incident_logs = await logging_system.get_logs_for_incident(incident.id)
    
    print(f"[OK] Retrieved logs for incident {incident.id}:")
    print(f"  - Incident Logs: {len(incident_logs['incidents'])}")
    print(f"  - Action Logs: {len(incident_logs['actions'])}")
    print(f"  - Decision Logs: {len(incident_logs['decisions'])}")
    print(f"  - Outcome Logs: {len(incident_logs['outcomes'])}")
    
    print("\n7. KNOWLEDGE EXTRACTION FROM LOGS")
    print("-" * 50)
    
    # Extract patterns from logs
    patterns = await knowledge_extractor.extract_patterns_from_logs(days_back=30)
    
    print(f"[OK] Extracted {len(patterns)} patterns from logs:")
    for i, pattern in enumerate(patterns, 1):
        print(f"\n  Pattern {i}:")
        print(f"    Type: {pattern['pattern_type']}")
        print(f"    Occurrences: {pattern['occurrences']}")
        print(f"    Confidence: {pattern['confidence']:.1%}")
        
        if pattern['pattern_type'] == 'action_sequence':
            print(f"    Sequence: {pattern['pattern']}")
        elif pattern['pattern_type'] == 'incident_type':
            print(f"    Incident Type: {pattern['incident_type']}")
            print(f"    Common Keywords: {pattern['common_keywords']}")
        elif pattern['pattern_type'] == 'service_specific':
            print(f"    Service: {pattern['service']}")
            print(f"    Best Actions: {[a['action'] for a in pattern['best_actions']]}")
    
    print("\n8. INCIDENT TIMELINE")
    print("-" * 50)
    
    # Extract complete timeline
    timeline = await knowledge_extractor.extract_incident_timeline(incident.id)
    
    print(f"[OK] Timeline for incident {incident.id}:")
    print(f"  - Total Events: {len(timeline['events'])}")
    print(f"  - Total Duration: {timeline['total_duration']:.1f} seconds")
    print(f"  - Actions Taken: {timeline['actions_taken']}")
    print(f"  - Human Interventions: {timeline['human_interventions']}")
    
    print("\n  Event Sequence:")
    for event in timeline['events']:
        event_time = datetime.fromisoformat(event['timestamp']).strftime("%H:%M:%S")
        print(f"    {event_time} - {event['type'].upper()}: {event['data'].get('decision', event['data'].get('action', 'N/A'))}")
    
    print("\n9. LOG STATISTICS")
    print("-" * 50)
    
    # Get log statistics
    stats = await logging_system.get_log_statistics()
    
    print("[OK] Log Statistics:")
    print(f"  - Total Incidents: {stats['total_incidents']}")
    print(f"  - Total Actions: {stats['total_actions']}")
    print(f"  - Total Outcomes: {stats['total_outcomes']}")
    print(f"  - Total Decisions: {stats['total_decisions']}")
    print(f"  - Successful Resolutions: {stats['successful_resolutions']}")
    print(f"  - Failed Resolutions: {stats['failed_resolutions']}")
    print(f"  - Automatic Actions: {stats['automatic_actions']}")
    print(f"  - Manual Actions: {stats['manual_actions']}")
    print(f"  - Knowledge-Based Decisions: {stats['knowledge_based_decisions']}")
    print(f"  - AI-Based Decisions: {stats['ai_based_decisions']}")
    print(f"  - Total Cost Saved: ${stats['total_cost_saved']:.2f}")
    print(f"  - Total AI Calls Saved: {stats['total_ai_calls_saved']}")
    
    print("\n" + "=" * 60)
    print("COMPREHENSIVE LOGGING DEMO COMPLETED!")
    print("=" * 60)
    
    print(f"\n[FILES] Log files created in 'logs/' directory:")
    print(f"  - incidents.jsonl: All incident data")
    print(f"  - actions.jsonl: All executed actions")
    print(f"  - decisions.jsonl: All decision making")
    print(f"  - outcomes.jsonl: All incident outcomes")
    
    print(f"\n[KNOWLEDGE] Knowledge extracted from logs:")
    print(f"  - {len(patterns)} patterns identified")
    print(f"  - Action sequences for automation")
    print(f"  - Incident type classifications")
    print(f"  - Service-specific solutions")
    
    print(f"\n[VALUE] Value demonstrated:")
    print(f"  - Complete audit trail of all activities")
    print(f"  - Pattern extraction for future automation")
    print(f"  - Cost tracking and savings measurement")
    print(f"  - Performance metrics and improvement tracking")
    
    print(f"\n[SUCCESS] Your SRE Agent now logs everything and learns from it!")

if __name__ == "__main__":
    asyncio.run(demo_comprehensive_logging())
