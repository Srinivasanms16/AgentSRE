# Agentic SRE System

An intelligent incident response system that automatically analyzes production alerts, identifies root causes, and executes remediation actions using AI decision-making and MCP server integration.

## 🏗️ Architecture

- **LangGraph**: Workflow orchestration for incident response
- **OpenAI**: AI-powered analysis and decision making
- **MCP Servers**: Integration with monitoring tools (Prometheus, Grafana, ELK)
- **FastAPI**: High-performance async processing
- **Redis**: State persistence and learning data storage

## 🚀 Features

- **Real-time Alert Processing**: Analyzes alerts from multiple sources
- **AI-Driven Root Cause Analysis**: Uses OpenAI to identify likely causes
- **Risk Assessment**: Evaluates risks before executing actions
- **Automated Remediation**: Executes safe actions automatically
- **Human Oversight**: Requires approval for high-risk operations
- **Continuous Learning**: Learns from past incidents to improve accuracy
- **MCP Integration**: Connects to monitoring tools via Model Context Protocol

## 📋 Prerequisites

- Python 3.9+
- OpenAI API key
- MCP server for monitoring tools
- Redis (optional, for persistence)

## 🛠️ Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd agentic-sre-system
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Start MCP server (if not already running):
```bash
# Follow MCP server setup instructions
```

## 🎯 Quick Start

Run the demo scenario:
```bash
python -m src.main
```

This will process a sample high-CPU usage alert and demonstrate the complete workflow.

## 📊 Workflow

The SRE system follows this workflow:

1. **Alert Analysis**: Initial processing and categorization
2. **Context Gathering**: Fetches metrics, logs, and health data
3. **Situation Assessment**: AI analyzes the incident
4. **Action Recommendation**: Suggests remediation steps
5. **Risk Assessment**: Evaluates risks of recommended actions
6. **Action Execution**: Executes safe actions automatically
7. **Resolution Verification**: Confirms the incident is resolved
8. **Learning**: Updates knowledge base from outcomes

## 🔧 Configuration

Key environment variables:

- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL`: OpenAI model to use (default: gpt-4-turbo-preview)
- `MCP_SERVER_URL`: MCP server endpoint
- `MCP_API_KEY`: MCP server authentication
- `MAX_RISK_THRESHOLD`: Maximum risk for automatic execution (default: 0.8)
- `REDIS_URL`: Redis connection string for persistence

## 📝 API Usage

```python
import asyncio
from src.main import AgenticSRESystem

async def handle_alert():
    sre_system = AgenticSRESystem()
    
    alert_data = {
        "id": "alert-001",
        "source": "prometheus",
        "severity": "high",
        "message": "High memory usage detected",
        "timestamp": "2024-01-01T12:00:00",
        "metadata": {"service": "api-server"},
        "metrics": {"memory_usage": 85.2},
        "logs": ["ERROR: Out of memory"]
    }
    
    result = await sre_system.process_alert(alert_data)
    print(f"Incident {result['incident_id']} processed with status {result['status']}")

asyncio.run(handle_alert())
```

## 🔍 Monitoring Integration

The system integrates with monitoring tools via MCP servers:

- **Prometheus**: Metrics and alerting
- **Grafana**: Visualization and dashboards
- **Elasticsearch**: Log aggregation and search
- **Jaeger**: Distributed tracing

## 🧠 Learning System

The system continuously learns from incidents:

- Stores successful remediation patterns
- Improves root cause analysis accuracy
- Adapts risk assessment based on outcomes
- Builds knowledge base of incident-response pairs

## 🛡️ Safety Features

- **Risk Assessment**: Every action is evaluated for risk
- **Human Approval**: High-risk actions require manual approval
- **Rollback Planning**: Automatic rollback plans for dangerous actions
- **Confidence Scoring**: Only acts when confidence is high
- **Circuit Breakers**: Prevents cascading failures

## 📈 Metrics

Track system performance:
- Mean Time to Detect (MTTD)
- Mean Time to Resolve (MTTR)
- Incident resolution accuracy
- Automation percentage
- False positive rate

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues and questions:
- Create an issue in the repository
- Check the documentation
- Review the demo code for usage examples
