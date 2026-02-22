#!/usr/bin/env python3
"""
Enhanced Knowledge Base Learning Demo
Shows the improved learning capabilities of the SRE Agent
"""
import asyncio
import sys
import os
import json
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.knowledge_base import KnowledgeBaseClient
from src.models import Alert, Incident, AlertSeverity, IncidentStatus

async def demo_enhanced_learning():
    """Demonstrate enhanced knowledge base learning capabilities"""
    
    print("=" * 60)
    print("ENHANCED KNOWLEDGE BASE LEARNING DEMO")
    print("=" * 60)
    
    # Initialize enhanced knowledge base
    kb_client = KnowledgeBaseClient("enhanced_learning_demo_kb.json")
    
    print("\n1. CREATING SAMPLE INCIDENTS FOR LEARNING")
    print("-" * 50)
    
    # Sample incidents with different characteristics
    sample_incidents = [
        {
            "alert": Alert(
                id="cpu-001",
                source="prometheus",
                severity=AlertSeverity.CRITICAL,
                message="CRITICAL: High CPU usage on web-server-01 - Database connections failing",
                timestamp=datetime.now(),
                metadata={"service": "web-api"},
                metrics={"cpu_usage": 95.2, "db_connections": 98.0},
                logs=["ERROR: Database connection pool exhausted", "WARN: CPU at 95%"]
            ),
            "root_cause": "Database connection pool exhaustion due to high traffic",
            "status": "resolved",
            "executed_actions": [
                "✓ Increased database connection pool size from 100 to 200",
                "✓ Restarted web-server-01",
                "✓ Verified database connectivity"
            ]
        },
        {
            "alert": Alert(
                id="mem-002", 
                source="prometheus",
                severity=AlertSeverity.HIGH,
                message="HIGH: Memory usage detected on api-service - Out of memory errors",
                timestamp=datetime.now(),
                metadata={"service": "api-service"},
                metrics={"memory_usage": 89.5, "oom_errors": 3},
                logs=["ERROR: Out of memory", "WARN: Memory usage at 89%"]
            ),
            "root_cause": "Memory leak in api-service causing OOM errors",
            "status": "resolved", 
            "executed_actions": [
                "✓ Restarted api-service pod",
                "✓ Increased memory limits from 2GB to 4GB",
                "✓ Enabled memory monitoring alerts"
            ]
        },
        {
            "alert": Alert(
                id="db-003",
                source="prometheus", 
                severity=AlertSeverity.CRITICAL,
                message="CRITICAL: Database connection pool exhausted on order-service",
                timestamp=datetime.now(),
                metadata={"service": "order-service"},
                metrics={"db_connections": 100.0, "response_time": 5000},
                logs=["ERROR: Connection pool full", "CRITICAL: Database timeouts"]
            ),
            "root_cause": "Insufficient database connections for order-service load",
            "status": "resolved",
            "executed_actions": [
                "✓ Increased connection pool size to 150",
                "✓ Added connection retry logic", 
                "✓ Load balanced database queries"
            ]
        },
        {
            "alert": Alert(
                id="cpu-004",
                source="prometheus",
                severity=AlertSeverity.MEDIUM,
                message="Medium CPU usage on web-server-02 - Database queries slow",
                timestamp=datetime.now(),
                metadata={"service": "web-api"},
                metrics={"cpu_usage": 75.0, "query_time": 2000},
                logs=["WARN: CPU at 75%", "INFO: Slow database queries detected"]
            ),
            "root_cause": "Inefficient database queries causing high CPU",
            "status": "resolved",
            "executed_actions": [
                "✓ Optimized slow database queries",
                "✓ Added query indexes",
                "✓ Implemented query caching"
            ]
        }
    ]
    
    # Add incidents to knowledge base
    for i, incident_data in enumerate(sample_incidents, 1):
        print(f"\nProcessing Incident {i}: {incident_data['alert'].id}")
        print(f"Type: {kb_client._classify_incident_type(incident_data['alert'].message)}")
        print(f"Complexity Score: {kb_client._calculate_complexity_score(Incident(id=f'inc-{i}', alert=incident_data['alert'], root_cause='', confidence=0.0, risk_score=0.0, status='investigating', created_at=datetime.now(), recommended_actions=[], executed_actions=[])):.2f}")
        
        incident = Incident(
            id=f"inc-{i}",
            alert=incident_data["alert"],
            root_cause=incident_data["root_cause"],
            confidence=0.85,
            risk_score=0.6,
            status=IncidentStatus(incident_data["status"]),
            created_at=datetime.now(),
            recommended_actions=["Analyze metrics", "Check service health", "Apply fix"],
            executed_actions=incident_data["executed_actions"]
        )
        
        solution = {
            "summary": f"Resolved {incident_data['root_cause']}",
            "effectiveness": 0.9,
            "lessons_learned": ["Monitor resource usage", "Implement auto-scaling"],
            "tags": ["database", "performance", "automation"]
        }
        
        await kb_client.add_incident_solution(incident, solution)
        print(f"[OK] Added to knowledge base")
    
    print("\n2. TESTING ENHANCED SIMILARITY MATCHING")
    print("-" * 50)
    
    # Test with a new similar incident
    new_alert = Alert(
        id="cpu-005",
        source="prometheus",
        severity=AlertSeverity.CRITICAL,
        message="CRITICAL: High CPU usage on web-server-03 - Database connections failing",
        timestamp=datetime.now(),
        metadata={"service": "web-api"},
        metrics={"cpu_usage": 92.0, "db_connections": 95.0},
        logs=["ERROR: Database connection pool exhausted", "CRITICAL: CPU at 92%"]
    )
    
    print(f"\nNew Alert: {new_alert.message}")
    print("Searching for similar incidents...")
    
    similar_incidents = await kb_client.search_similar_incidents(new_alert, threshold=0.6)
    
    if similar_incidents:
        print(f"\nFound {len(similar_incidents)} similar incidents:")
        for i, sim in enumerate(similar_incidents, 1):
            print(f"\n  Match {i}:")
            print(f"    Incident ID: {sim['incident']['id']}")
            print(f"    Similarity: {sim['similarity']:.1%}")
            print(f"    Effectiveness: {sim['effectiveness']:.1%}")
            print(f"    Resolution Time: {sim['resolution_time']:.1f} minutes")
            print(f"    Solution: {sim['solution'].get('solution_summary', 'N/A')}")
    else:
        print("No similar incidents found")
    
    print("\n3. LEARNING INSIGHTS AND ANALYTICS")
    print("-" * 50)
    
    insights = await kb_client.get_learning_insights()
    
    print(f"\n[STATS] Learning Metrics:")
    metrics = insights["learning_metrics"]
    print(f"  Total Incidents Processed: {metrics.get('total_incidents_processed', 0)}")
    print(f"  Successful Automations: {metrics.get('successful_automations', 0)}")
    print(f"  AI Analyses Avoided: {metrics.get('ai_analyses_avoided', 0)}")
    print(f"  Knowledge Base Hits: {metrics.get('knowledge_base_hits', 0)}")
    print(f"  Avg Resolution Time: {metrics.get('avg_resolution_time', 0):.1f} minutes")
    
    print(f"\n[PATTERNS] Top Patterns:")
    for pattern in insights["top_patterns"][:5]:
        print(f"  '{pattern['keyword']}': {pattern['frequency']} occurrences, {pattern['success_rate']:.1%} success rate")
    
    print(f"\n[TYPES] Incident Type Distribution:")
    for incident_type, count in insights["incident_type_distribution"].items():
        print(f"  {incident_type}: {count} incidents")
    
    print(f"\n[AUTOMATION] Automation Trends:")
    for level, percentage in insights["automation_trends"].items():
        print(f"  {level}: {percentage:.1%}")
    
    print(f"\n[COST] Cost Savings:")
    savings = insights["cost_savings"]
    print(f"  Time Saved: {savings['time_saved_minutes']:.0f} minutes")
    print(f"  Cost Saved: ${savings['cost_saved_usd']:.0f}")
    print(f"  AI Calls Saved: {savings['ai_calls_saved']}")
    
    print(f"\n[HEALTH] Knowledge Base Health:")
    health = insights["knowledge_base_health"]
    print(f"  Health Score: {health['health_score']:.1%}")
    print(f"  Status: {health['health_status']}")
    print(f"  Resolution Rate: {health['resolution_rate']:.1%}")
    print(f"  Solution Coverage: {health['solution_coverage']:.1%}")
    
    print(f"\n[RECOMMENDATIONS] Recommendations:")
    for rec in insights["recommendations"]:
        print(f"  • {rec}")
    
    print("\n4. PATTERN RECOGNITION DETAILS")
    print("-" * 50)
    
    # Show detailed pattern information
    patterns = kb_client.knowledge_base.get("patterns", {})
    cpu_pattern = patterns.get("cpu", {})
    db_pattern = patterns.get("database", {})
    
    if cpu_pattern:
        print(f"\nCPU Pattern Details:")
        print(f"  Occurrences: {cpu_pattern.get('count', 0)}")
        print(f"  Success Rate: {cpu_pattern.get('success_rate', 0):.1%}")
        print(f"  Avg Resolution Time: {cpu_pattern.get('avg_resolution_time', 0):.1f} minutes")
        print(f"  Incident Types: {dict(list(cpu_pattern.get('incident_types', {}).items())[:3])}")
    
    if db_pattern:
        print(f"\nDatabase Pattern Details:")
        print(f"  Occurrences: {db_pattern.get('count', 0)}")
        print(f"  Success Rate: {db_pattern.get('success_rate', 0):.1%}")
        print(f"  Avg Resolution Time: {db_pattern.get('avg_resolution_time', 0):.1f} minutes")
        print(f"  Incident Types: {dict(list(db_pattern.get('incident_types', {}).items())[:3])}")
    
    print("\n5. INCIDENT CLUSTERS")
    print("-" * 50)
    
    clusters = kb_client.knowledge_base.get("incident_clusters", {})
    for cluster_key, cluster_data in clusters.items():
        print(f"\nCluster: {cluster_key}")
        print(f"  Incidents: {len(cluster_data['incidents'])}")
        print(f"  Success Rate: {cluster_data['success_rate']:.1%}")
        print(f"  Last Updated: {cluster_data['last_updated']}")
    
    print("\n" + "=" * 60)
    print("ENHANCED LEARNING DEMO COMPLETED!")
    print("=" * 60)
    
    print(f"\n[FILE] Knowledge base saved to: enhanced_learning_demo_kb.json")
    print(f"[LEARNED] Total incidents learned from: {len(sample_incidents)}")
    print(f"[PATTERNS] Patterns identified: {len(patterns)}")
    print(f"[SIMILARITY] Similarity matching accuracy: Improved with keyword extraction")
    print(f"[RECOMMENDATIONS] Learning recommendations generated: {len(insights['recommendations'])}")
    
    print(f"\n[SUCCESS] Your SRE Agent is now learning and improving with every incident!")
    
    # Cleanup
    if os.path.exists("enhanced_learning_demo_kb.json"):
        print(f"\n[INFO] Demo knowledge base file created for inspection")

if __name__ == "__main__":
    asyncio.run(demo_enhanced_learning())
