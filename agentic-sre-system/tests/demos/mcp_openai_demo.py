#!/usr/bin/env python3
"""
MCP OpenAI Integration Demo
Shows how the SRE Agent uses OpenAI SDK to interact with MCP server
"""
import asyncio
import sys
import os
from datetime import datetime

# Add parent directories to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.mcp_openai_client import MCPOpenAIClient
from src.openai_client import OpenAIClient
from openai import AsyncOpenAI

async def demo_mcp_openai_integration():
    """Demonstrate MCP OpenAI integration"""
    
    print("=" * 70)
    print("MCP OPENAI INTEGRATION DEMO")
    print("=" * 70)
    
    print("\n[INIT] Initializing OpenAI and MCP clients...")
    
    # Initialize OpenAI clients
    openai_client = OpenAIClient(
        api_key=os.getenv("OPENAI_API_KEY", "test-key"),
        model="gpt-4"
    )
    
    openai_async_client = AsyncOpenAI(
        api_key=os.getenv("OPENAI_API_KEY", "test-key")
    )
    
    # Initialize MCP OpenAI client
    mcp_openai_client = MCPOpenAIClient(
        openai_client=openai_async_client,
        mcp_server_url=os.getenv("MCP_SERVER_URL", "http://localhost:8080"),
        mcp_api_key=os.getenv("MCP_API_KEY", "test-key")
    )
    
    print("[OK] Clients initialized")
    print("  - OpenAI Client: For direct AI analysis")
    print("  - OpenAI Async Client: For MCP function calling")
    print("  - MCP OpenAI Client: Bridges OpenAI and MCP server")
    
    print("\n[TOOLS] Available MCP Tools for OpenAI:")
    print("-" * 50)
    
    tools = [
        "get_service_metrics - Get service metrics (cpu, memory, disk, network)",
        "get_service_logs - Get service logs (error, warn, info, debug)",
        "get_service_health - Get overall service health status",
        "execute_action - Execute remediation actions",
        "list_services - List all available services"
    ]
    
    for tool in tools:
        print(f"  • {tool}")
    
    print("\n[DEMO 1] OpenAI-Powered Metrics Retrieval")
    print("-" * 50)
    
    try:
        print("Request: 'Get CPU metrics for web-api service'")
        metrics = await mcp_openai_client.get_metrics(
            service="web-api",
            metric_type="cpu",
            time_range="5m"
        )
        print(f"[OK] Metrics retrieved: {metrics}")
    except Exception as e:
        print(f"[INFO] Metrics demo (expected if MCP server not running): {str(e)[:60]}...")
    
    print("\n[DEMO 2] OpenAI-Powered Log Analysis")
    print("-" * 50)
    
    try:
        print("Request: 'Get error logs for database service'")
        logs = await mcp_openai_client.get_logs(
            service="database",
            log_level="error",
            limit=10
        )
        print(f"[OK] Logs retrieved: {len(logs)} entries")
        if logs:
            print(f"  Sample log: {logs[0][:100]}...")
    except Exception as e:
        print(f"[INFO] Logs demo (expected if MCP server not running): {str(e)[:60]}...")
    
    print("\n[DEMO 3] OpenAI-Powered Service Health Check")
    print("-" * 50)
    
    try:
        print("Request: 'Check health status of web-api service'")
        health = await mcp_openai_client.get_service_health("web-api")
        print(f"[OK] Health status: {health}")
    except Exception as e:
        print(f"[INFO] Health demo (expected if MCP server not running): {str(e)[:60]}...")
    
    print("\n[DEMO 4] OpenAI-Powered Action Execution")
    print("-" * 50)
    
    try:
        print("Request: 'Restart web-api service'")
        action_result = await mcp_openai_client.execute_action(
            action="restart_service",
            parameters={
                "service": "web-api",
                "timeout": 30
            }
        )
        print(f"[OK] Action executed: {action_result}")
    except Exception as e:
        print(f"[INFO] Action demo (expected if MCP server not running): {str(e)[:60]}...")
    
    print("\n[DEMO 5] OpenAI-Powered Context Analysis")
    print("-" * 50)
    
    incident_description = "CRITICAL: High CPU usage on web-server-01 - Database connections failing"
    context_data = {
        "service": "web-api",
        "severity": "critical",
        "metrics": {"cpu_usage": 95.2, "db_connections": 98.0},
        "logs": ["ERROR: Database connection pool exhausted", "WARN: CPU at 95%"]
    }
    
    print(f"Incident: {incident_description}")
    print(f"Context: {context_data}")
    print("\nLetting OpenAI analyze and gather relevant context...")
    
    try:
        analysis = await mcp_openai_client.analyze_with_context(
            incident_description=incident_description,
            context_data=context_data
        )
        
        print("[OK] Analysis completed!")
        print(f"AI Analysis: {analysis.get('analysis', 'N/A')[:200]}...")
        print(f"Tool Calls Made: {len(analysis.get('tool_calls', []))}")
        
        for i, tool_call in enumerate(analysis.get('tool_calls', []), 1):
            print(f"  {i}. {tool_call['function']}: {str(tool_call['result'])[:100]}...")
            
    except Exception as e:
        print(f"[INFO] Analysis demo (expected if MCP server not running): {str(e)[:60]}...")
    
    print("\n[BENEFITS] Key Benefits of MCP + OpenAI Integration:")
    print("-" * 50)
    
    benefits = [
        "[AI] Intelligent Context Gathering - OpenAI decides which MCP tools to use",
        "[NL] Natural Language to MCP Functions - Convert descriptions to tool calls",
        "[CTX] Context-Aware Analysis - OpenAI understands incident context",
        "[AUTO] Automated Tool Selection - Let AI pick the right monitoring tools",
        "[UNIFIED] Unified Interface - Single OpenAI SDK for both AI and MCP",
        "[SAFE] Error Handling - Graceful fallbacks when MCP server unavailable",
        "[LOG] Rich Logging - All tool calls and decisions are logged",
        "[SMART] Purpose-Driven Actions - AI executes specific MCP functions based on needs"
    ]
    
    for benefit in benefits:
        print(f"  {benefit}")
    
    print("\n[FLOW] Integration Flow:")
    print("-" * 50)
    
    flow = [
        "1. Incident Alert Received",
        "2. OpenAI analyzes incident description",
        "3. OpenAI selects relevant MCP tools automatically",
        "4. MCP tools executed via function calling",
        "5. Results returned to OpenAI for analysis",
        "6. AI generates insights and recommendations",
        "7. Actions executed through MCP when appropriate",
        "8. All steps logged for learning and audit"
    ]
    
    for step in flow:
        print(f"  {step}")
    
    print("\n" + "=" * 70)
    print("MCP OPENAI INTEGRATION DEMO COMPLETED!")
    print("=" * 70)
    
    print(f"\n[SUCCESS] Your SRE Agent now uses OpenAI SDK to intelligently interact with MCP server!")
    print(f"\n[NEXT] Next Steps:")
    print(f"  1. Start your MCP server: python mcp_server.py")
    print(f"  2. Configure environment variables in .env")
    print(f"  3. Run the SRE Agent: python webhook_server.py")
    print(f"  4. Send incidents to see OpenAI + MCP in action!")
    
    print(f"\n[FEATURES] The integration provides:")
    print(f"  - Smarter incident analysis with AI-driven context gathering")
    print(f"  - Automatic tool selection based on incident needs")
    print(f"  - Unified OpenAI SDK for both AI reasoning and MCP interactions")
    print(f"  - Better error handling and logging")

if __name__ == "__main__":
    asyncio.run(demo_mcp_openai_integration())
