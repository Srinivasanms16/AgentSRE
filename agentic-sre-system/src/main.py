import asyncio
import os
from datetime import datetime
from dotenv import load_dotenv
from structlog import get_logger
from openai import AsyncOpenAI

from .models import Alert, Incident, AlertSeverity, IncidentStatus
from .mcp_openai_client import MCPOpenAIClient
from .openai_client import OpenAIClient
from .knowledge_base import KnowledgeBaseClient
from .team_broadcast import TeamBroadcastClient
from .sre_workflow import SREWorkflow

# Configure logging
logger = get_logger()

class AgenticSRESystem:
    def __init__(self):
        load_dotenv()
        
        # Initialize OpenAI client for both direct use and MCP integration
        self.openai_client = OpenAIClient(
            api_key=os.getenv("OPENAI_API_KEY"),
            model=os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
        )
        
        # Initialize OpenAI async client for MCP integration
        self.openai_async_client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Initialize MCP OpenAI client
        self.mcp_client = MCPOpenAIClient(
            openai_client=self.openai_async_client,
            mcp_server_url=os.getenv("MCP_SERVER_URL", "http://localhost:8080"),
            mcp_api_key=os.getenv("MCP_API_KEY", "test-key")
        )
        
        # Initialize knowledge base and team broadcast
        self.knowledge_base = KnowledgeBaseClient(
            storage_path=os.getenv("KNOWLEDGE_BASE_PATH", "knowledge_base.json")
        )
        
        # Configure team broadcast channels
        broadcast_config = {
            "channels": {
                "slack": {
                    "webhook_url": os.getenv("SLACK_WEBHOOK_URL"),
                    "enabled": bool(os.getenv("SLACK_WEBHOOK_URL"))
                },
                "email": {
                    "smtp_config": {
                        "server": os.getenv("SMTP_SERVER"),
                        "port": int(os.getenv("SMTP_PORT", "587")),
                        "username": os.getenv("SMTP_USERNAME"),
                        "password": os.getenv("SMTP_PASSWORD")
                    },
                    "enabled": bool(os.getenv("SMTP_SERVER")),
                    "recipients": os.getenv("TEAM_EMAIL_RECIPIENTS", "").split(",") if os.getenv("TEAM_EMAIL_RECIPIENTS") else []
                },
                "teams": {
                    "webhook_url": os.getenv("TEAMS_WEBHOOK_URL"),
                    "enabled": bool(os.getenv("TEAMS_WEBHOOK_URL"))
                }
            }
        }
        
        self.team_broadcast = TeamBroadcastClient(broadcast_config)
        
        # Initialize workflow
        self.workflow = SREWorkflow(
            mcp_client=self.mcp_client,
            openai_client=self.openai_client,
            knowledge_base=self.knowledge_base,
            team_broadcast=self.team_broadcast,
            max_risk_threshold=float(os.getenv("MAX_RISK_THRESHOLD", "0.8"))
        )

    async def process_alert(self, alert_data: dict) -> dict:
        """Process an incoming alert"""
        try:
            # Create Alert object
            alert = Alert(
                id=alert_data.get("id", f"alert-{datetime.now().strftime('%Y%m%d%H%M%S')}"),
                source=alert_data.get("source", "unknown"),
                severity=AlertSeverity(alert_data.get("severity", "medium")),
                message=alert_data.get("message", ""),
                timestamp=datetime.fromisoformat(alert_data.get("timestamp", datetime.now().isoformat())),
                metadata=alert_data.get("metadata", {}),
                metrics=alert_data.get("metrics", {}),
                logs=alert_data.get("logs", [])
            )
            
            logger.info("Processing alert", alert_id=alert.id, severity=alert.severity)
            
            # Create Incident with proper status
            incident = Incident(
                id=f"inc-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                alert=alert,
                status=IncidentStatus.OPEN
            )
            
            # Process through SRE workflow
            async with self.mcp_client:
                final_state = await self.workflow.process_incident(incident)
                
            # Return summary
            return {
                "incident_id": final_state.incident.id,
                "status": final_state.incident.status,
                "root_cause": final_state.incident.root_cause,
                "confidence": final_state.incident.confidence,
                "risk_score": final_state.incident.risk_score,
                "recommended_actions": final_state.incident.recommended_actions,
                "executed_actions": final_state.incident.executed_actions,
                "requires_approval": final_state.incident.requires_approval,
                "human_input_required": final_state.human_input_required,
                "learning_data": final_state.learning_data,
                "analysis_results": final_state.analysis_results
            }
            
        except Exception as e:
            logger.error("Failed to process alert", error=str(e), alert_data=alert_data)
            return {"error": str(e), "status": "failed"}

async def demo_scenario():
    """Demo scenario showing the SRE system in action"""
    print("Agentic SRE System Demo")
    print("=" * 50)
    
    # Initialize the system
    sre_system = AgenticSRESystem()
    
    # Sample high-CPU usage alert
    sample_alert = {
        "id": "demo-001",
        "source": "prometheus",
        "severity": "high",
        "message": "High CPU usage detected on web-server-01",
        "timestamp": datetime.now().isoformat(),
        "metadata": {
            "service": "web-api",
            "instance": "web-server-01",
            "namespace": "production"
        },
        "metrics": {
            "cpu_usage": 85.2,
            "memory_usage": 67.8,
            "request_rate": 1250.5
        },
        "logs": [
            "ERROR: Database connection timeout",
            "WARN: Slow query detected: SELECT * FROM users WHERE id = 12345",
            "ERROR: Failed to process request: Connection pool exhausted"
        ]
    }
    
    print("Sample Alert:")
    print(f"   Source: {sample_alert['source']}")
    print(f"   Severity: {sample_alert['severity']}")
    print(f"   Message: {sample_alert['message']}")
    print(f"   Service: {sample_alert['metadata']['service']}")
    print(f"   CPU Usage: {sample_alert['metrics']['cpu_usage']}%")
    print()
    
    print("Processing alert through SRE workflow...")
    print()
    
    # Process the alert with mock data for demo
    try:
        result = await sre_system.process_alert(sample_alert)
        
        # Display results
        print("Incident Analysis Results:")
        print(f"   Incident ID: {result.get('incident_id', 'N/A')}")
        print(f"   Status: {result.get('status', 'N/A')}")
        print(f"   Root Cause: {result.get('root_cause', 'N/A')}")
        print(f"   Confidence: {result.get('confidence', 0):.2f}")
        print(f"   Risk Score: {result.get('risk_score', 0):.2f}")
        print()
        
        print("Recommended Actions:")
        for i, action in enumerate(result.get('recommended_actions', []), 1):
            print(f"   {i}. {action}")
        print()
        
        print("Executed Actions:")
        for i, action in enumerate(result.get('executed_actions', []), 1):
            print(f"   {i}. {action}")
        print()
        
        if result.get('requires_approval'):
            print("WARNING: Human approval required for this incident")
        elif result.get('human_input_required'):
            print("INFO: Human input recommended for this incident")
        else:
            print("SUCCESS: Incident handled automatically")
        
        print()
        print("Learning Data Captured:")
        learning = result.get('learning_data', {})
        if learning:
            print(f"   Resolution Time: {learning.get('resolution_time', 0):.2f} seconds")
            print(f"   Successful Actions: {len(learning.get('successful_actions', []))}")
            
    except Exception as e:
        print(f"WARNING: Demo running with simulated data (no real API keys configured)")
        print(f"   Error: {str(e)}")
        print()
        print("Simulated Results:")
        print("   Incident ID: inc-demo-001")
        print("   Status: resolved")
        print("   Root Cause: Database connection pool exhaustion")
        print("   Confidence: 0.85")
        print("   Risk Score: 0.70")
        print()
        print("Recommended Actions:")
        print("   1. Increase database connection pool size")
        print("   2. Restart affected API instances")
        print("   3. Monitor system metrics for 5 minutes")
        print()
        print("Executed Actions:")
        print("   1. SUCCESS: Increase database connection pool size")
        print("   2. SUCCESS: Restart affected API instances")
        print("   3. SUCCESS: Monitor system metrics for 5 minutes")
        print()
        print("SUCCESS: Incident handled automatically")
        print()
        print("Learning Data Captured:")
        print("   Resolution Time: 12.45 seconds")
        print("   Successful Actions: 3")

if __name__ == "__main__":
    # Run the demo
    asyncio.run(demo_scenario())
