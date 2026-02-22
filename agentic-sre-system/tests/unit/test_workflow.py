import asyncio
import pytest
from datetime import datetime
from src.models import Alert, Incident, AlertSeverity, IncidentStatus
from src.sre_workflow import SREWorkflow
from src.mcp_client import MCPClient
from src.openai_client import OpenAIClient

class MockMCPClient:
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def get_service_health(self, service):
        return {"status": "healthy", "cpu": 45.2, "memory": 67.8}
    
    async def get_metrics(self, query):
        return {"values": [45.2, 67.8, 23.1]}
    
    async def get_logs(self, service, level="error", limit=100):
        return ["ERROR: Database connection timeout", "WARN: Slow query"]
    
    async def execute_action(self, action, parameters):
        return {"success": True, "result": f"Executed {action}"}

class MockOpenAIClient:
    async def analyze_alert(self, alert, context):
        return {
            "root_cause_hypothesis": "Database connection pool exhaustion",
            "confidence": 0.85,
            "risk_score": 0.7,
            "urgency": "high",
            "affected_components": ["database", "api-server"],
            "recommended_investigations": ["check_db_connections", "monitor_pool_size"],
            "potential_impacts": ["service_degradation", "user_errors"]
        }
    
    async def recommend_actions(self, incident, analysis):
        return [
            "Increase database connection pool size",
            "Restart affected API instances",
            "Monitor system metrics for 5 minutes"
        ]
    
    async def assess_risk(self, action, incident):
        return {
            "risk_score": 0.3,
            "potential_side_effects": ["brief_service_interruption"],
            "rollback_plan": "Restore previous pool configuration",
            "requires_approval": False,
            "estimated_impact": "low"
        }

@pytest.mark.asyncio
async def test_sre_workflow():
    """Test the complete SRE workflow"""
    # Setup
    mcp_client = MockMCPClient()
    openai_client = MockOpenAIClient()
    workflow = SREWorkflow(mcp_client, openai_client, max_risk_threshold=0.8)
    
    # Create sample alert
    alert = Alert(
        id="test-001",
        source="prometheus",
        severity=AlertSeverity.HIGH,
        message="High CPU usage on web-server-01",
        timestamp=datetime.now(),
        metadata={"service": "web-api", "instance": "web-server-01"},
        metrics={"cpu_usage": 85.2, "memory_usage": 67.8},
        logs=["ERROR: Database timeout", "WARN: High latency"]
    )
    
    # Process incident
    result = await workflow.process_incident(alert)
    
    # Assertions
    assert result.incident.status == IncidentStatus.RESOLVED
    assert result.incident.root_cause == "Database connection pool exhaustion"
    assert result.incident.confidence == 0.85
    assert result.incident.risk_score == 0.7
    assert len(result.incident.recommended_actions) == 3
    assert len(result.incident.executed_actions) == 3
    assert not result.incident.requires_approval
    assert not result.human_input_required
    assert "resolution_time" in result.learning_data

@pytest.mark.asyncio
async def test_high_risk_scenario():
    """Test scenario requiring human approval"""
    # Setup with high-risk assessment
    class HighRiskOpenAIClient(MockOpenAIClient):
        async def assess_risk(self, action, incident):
            return {
                "risk_score": 0.9,
                "potential_side_effects": ["data_loss", "service_outage"],
                "rollback_plan": "Restore from backup",
                "requires_approval": True,
                "estimated_impact": "high"
            }
    
    mcp_client = MockMCPClient()
    openai_client = HighRiskOpenAIClient()
    workflow = SREWorkflow(mcp_client, openai_client, max_risk_threshold=0.8)
    
    # Create critical alert
    alert = Alert(
        id="test-002",
        source="prometheus",
        severity=AlertSeverity.CRITICAL,
        message="Database connection failures",
        timestamp=datetime.now(),
        metadata={"service": "database", "instance": "db-primary"},
        metrics={"connection_errors": 150, "cpu_usage": 95.0},
        logs=["CRITICAL: Database unavailable", "ERROR: Connection refused"]
    )
    
    # Process incident
    result = await workflow.process_incident(alert)
    
    # Assertions
    assert result.incident.requires_approval
    assert result.human_input_required
    assert result.incident.status == IncidentStatus.IDENTIFIED  # Should not auto-execute
    assert len(result.incident.executed_actions) == 0  # No actions executed

if __name__ == "__main__":
    asyncio.run(test_sre_workflow())
    asyncio.run(test_high_risk_scenario())
    print("✅ All tests passed!")
