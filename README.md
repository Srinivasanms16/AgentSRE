[README.md](https://github.com/user-attachments/files/25466877/README.md)
# Agentic SRE System

An intelligent incident response system that automatically analyzes production alerts, identifies root causes, and executes remediation actions using AI decision-making and knowledge base learning.

## 🏗️ Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   PagerDuty     │───▶│  Webhook Server  │───▶│  SRE Workflow   │
│   Webhooks      │    │   (FastAPI)      │    │   (LangGraph)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
                       ┌──────────────────┐            │
                       │ Knowledge Base   │◀───────────┤
                       │ (Learning Engine)│            │
                       └──────────────────┘            │
                       ▲         ▲                   ▼
                       │         │            ┌─────────────────┐
                       │         │            │   OpenAI Client │
                       │         │            │   (Analysis)    │
                       │         │            └─────────────────┘
                       │         │                   │
                       │         │            ┌─────────────────┐
                       │         └───────────│ Risk Assessment │
                       │                      │   (Human Loop)  │
                       │                      └─────────────────┘
                       │                               │
              ┌─────────────────┐                    │
              │   Logging System│◀───────────────────┘
              │   (All Events)  │
              └─────────────────┘
                       ▲
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ Incident Logs   │ │ Action Logs     │ │ Outcome Logs    │
│ (Alerts/Data)   │ │ (Executed/Manual)│ │ (Success/Fail)  │
└─────────────────┘ └─────────────────┘ └─────────────────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
              ┌─────────────────┐
              │   Knowledge     │
              │   Extraction    │
              └─────────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ Pattern Storage │
              │   (Future Use)  │
              └─────────────────┘
                       │
                       │                    ┌─────────────────┐
                       │                    │  Team Broadcast  │
                       │                    │   System         │
                       │                    └─────────────────┘
                       │                      ▲         ▲
                       │                      │         │
                       │              ┌───────┘         │
                       │              │                 │
                       │    ┌─────────────────┐   ┌─────────────────┐
                       │    │ Knowledge Found │   │ Human Approval  │
                       │    │ Notification    │   │   Interface     │
                       │    └─────────────────┘   └─────────────────┘
                       │              │                 │
                       │              └─────────────────┘
                       │                               │
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Team Alerts   │◀───│ Notification     │◀───│ Decision Engine │
│ (Slack/Email)   │    │   Channels       │    │ (Auto/Human)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🎯 System Architecture - Perfect Separation of Concerns

Our SRE system is built with a **modern enterprise architecture** that separates concerns perfectly, ensuring reliability, intelligence, and maintainability.

### **🏗️ Core Architecture Principle**

```
┌─────────────────────────────────────────────────────────────┐
│                    INCIDENT RESPONSE SYSTEM                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │  LangGraph  │    │  OpenAI SDK  │    │  MCP Server  │   │
│  │             │    │              │    │              │   │
│  │ • Flow      │◄──►│ • Intelligence│◄──►│ • Tools      │   │
│  │ • State     │    │ • Guardrails  │    │ • Data       │   │
│  │ • Memory    │    │ • Functions   │    │ • Actions    │   │
│  │ • Decisions │    │ • Handoffs    │    │ • Health     │   │
│  └─────────────┘    └──────────────┘    └──────────────┘   │
│                                                             │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │   Human     │    │   Knowledge  │    │   Logging    │   │
│  │   Operators │    │   Base       │    │   System     │   │
│  │             │    │              │    │              │   │
│  │ • Approval  │    │ • Learning   │    │ • Audit      │   │
│  │ • Oversight │    │ • Patterns   │    │ • Timeline   │   │
│  │ • Expertise │    │ • History    │    │ • Analytics  │   │
│  └─────────────┘    └──────────────┘    └──────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### **🔄 How Components Work Together**

#### **1. LangGraph = Flow Control**
- **Orchestrates the incident response workflow**
- **Manages state transitions between workflow steps**
- **Handles decision points and conditional routing**
- **Ensures proper sequence of operations**
- **Maintains workflow state and memory**

#### **2. OpenAI SDK = Intelligence Engine**
- **Provides the actual AI reasoning and analysis**
- **Contains guardrails and safety measures**
- **Manages MCP integrations and tool calling**
- **Handles handoffs between different AI capabilities**
- **Executes the actual "thinking" and decision-making**

#### **3. MCP Server = Tools & Data Access**
- **Provides standardized access to monitoring tools**
- **Exposes metrics, logs, health checks, and actions**
- **Integrates with multiple monitoring systems**
- **Executes remediation actions safely**

#### **4. Human Operators = Oversight & Expertise**
- **Provides approval for high-risk actions**
- **Offers expert judgment when needed**
- **Handles escalations and complex scenarios**
- **Ensures human control over critical decisions**

#### **5. Knowledge Base = Learning & Memory**
- **Stores and learns from past incidents**
- **Provides pattern matching for similar incidents**
- **Improves response quality over time**
- **Enables knowledge-based automation**

#### **6. Logging System = Audit & Analytics**
- **Records every action, decision, and outcome**
- **Provides complete audit trail for compliance**
- **Feeds data for knowledge extraction**
- **Enables performance analysis and improvement**

### **🎯 Real-World Flow Example**

#### **Step 1: Incident Arrives**
```
PagerDuty → Webhook → LangGraph (starts workflow)
```

#### **Step 2: Context Gathering**
```
LangGraph → OpenAI SDK → "I need metrics and logs for this incident"
OpenAI SDK → MCP Server → get_service_metrics(), get_service_logs()
MCP Server → OpenAI SDK → Returns data
OpenAI SDK → LangGraph → "Here's the analyzed context"
```

#### **Step 3: Decision Making**
```
LangGraph → OpenAI SDK → "What should we do?"
OpenAI SDK → Knowledge Base → "Similar incidents found"
OpenAI SDK → LangGraph → "Recommend these actions with 85% confidence"
```

#### **Step 4: Human Oversight**
```
LangGraph → Human → "High risk action needs approval"
Human → LangGraph → "Approved" or "Rejected"
```

#### **Step 5: Action & Learning**
```
LangGraph → OpenAI SDK → "Execute approved actions"
OpenAI SDK → MCP Server → restart_service()
All steps → Logging System → Complete audit trail
Results → Knowledge Base → Learn for next time
```

### **🛡️ Built-in Enterprise Features**

#### **Safety & Compliance**
- ✅ **OpenAI guardrails** prevent harmful actions
- ✅ **Human approval** required for high-risk operations
- ✅ **Complete audit trail** via logging system
- ✅ **Knowledge base** ensures consistent responses

#### **Reliability & Scalability**
- ✅ **LangGraph** ensures workflow reliability
- ✅ **State persistence** survives failures
- ✅ **MCP** provides standardized tool access
- ✅ **Components can scale independently**

#### **Intelligence & Learning**
- ✅ **OpenAI** provides advanced reasoning
- ✅ **Knowledge base** learns from every incident
- ✅ **Pattern extraction** improves future responses
- ✅ **Context-aware** decision making

### **🚀 Why This Architecture is Perfect**

#### **1. Clear Separation of Concerns**
- Each component has a single, well-defined responsibility
- Easy to understand, test, and maintain
- Components can be updated independently

#### **2. Modern Enterprise Pattern**
- Uses industry-standard tools (LangGraph, OpenAI, MCP)
- Follows best practices for AI systems
- Designed for production environments

#### **3. Future-Proof Design**
- Extensible architecture for new capabilities
- Pluggable components for different environments
- Scales with organizational growth

#### **4. Balanced Automation**
- **AI-powered efficiency** with **human oversight**
- **Automated responses** for common scenarios
- **Human expertise** for complex situations

**This architecture represents the future of enterprise SRE automation - combining the best of AI reasoning, workflow orchestration, and human expertise!** 🎉

#### **🔄 Learning Engine Flow**
```
Incident → Process → Learn → Store → Improve → Future Incidents
```

#### **👥 Human-in-the-Loop Flow**
```
Risk Analysis → Decision Point → [Auto Fix] OR [Human Approval] → Execute
```

### **Core Components:**
- **Webhook Server** (`webhook_server.py`): Receives PagerDuty incidents 24/7
- **SRE Workflow** (`sre_workflow.py`): Orchestrates incident response using LangGraph
- **Logging System** (`logging_system.py`): **Comprehensive Logging** - Logs all events for knowledge extraction
- **Incident Logs** (`incident_logs.py`): **Alert Data** - Stores all incoming alerts and incident data
- **Action Logs** (`action_logs.py`): **Execution Tracking** - Logs all executed and manual actions
- **Outcome Logs** (`outcome_logs.py`): **Results Tracking** - Records success/failure outcomes
- **Knowledge Extraction** (`knowledge_extraction.py`): **Pattern Mining** - Extracts patterns from logs
- **Pattern Storage** (`pattern_storage.py`): **Future Use** - Stores extracted patterns for knowledge base
- **Knowledge Base** (`knowledge_base.py`): **Learning Engine** - Stores and learns from past incidents
- **Knowledge Found Notification** (`knowledge_notification.py`): **Smart Alerts** - Notifies when using learned knowledge
- **Risk Assessment** (`risk_assessment.py`): **Human Loop** - Evaluates risk and decides on human involvement
- **Decision Engine** (`decision_engine.py`): **Auto/Human** - Determines automatic vs human action
- **Human Approval Interface** (`approval_interface.py`): **Human Interface** - Handles approval workflows
- **Team Broadcasting** (`team_broadcast.py`): Notifies team via Slack/Email/Teams
- **OpenAI Client** (`openai_client.py`): AI-powered analysis and decision making
- **Notification Channels** (`notifications.py`): **Multi-channel alerts** for human interaction
- **MCP Client** (`mcp_client.py`): Integrates with monitoring tools

### **🗂️ Comprehensive Logging System:**
- **All Events Logged**: Every incident, action, and outcome is captured
- **Structured Logging**: Consistent format for easy pattern extraction
- **Knowledge Mining**: Logs are processed to extract reusable patterns
- **Future Learning**: Historical logs become the foundation for knowledge base
- **Audit Trail**: Complete history for compliance and analysis

### **🧠 Learning Flow Integration:**
- **Pattern Recognition**: Extracts and stores incident patterns
- **Solution Effectiveness**: Tracks success rates and optimization
- **Continuous Improvement**: Learns from every resolution
- **Future Matching**: Reuses proven solutions automatically
- **Knowledge Notifications**: Broadcasts when using learned solutions

### **🛡️ Human Safety Integration:**
- **Risk Scoring**: Evaluates potential impact of actions
- **Approval Workflows**: Routes high-risk actions to humans
- **Decision Engine**: Balances automation with safety
- **Feedback Loop**: Learns from human decisions
- **Smart Notifications**: Different alerts for AI vs knowledge-based solutions

## 🚀 Key Features

- **🔍 Knowledge Base Intelligence**: Searches for similar past incidents (80%+ similarity)
- **🤖 AI-Powered Analysis**: Uses OpenAI when no similar incidents found
- **⚡ Automatic Remediation**: Executes safe actions without human intervention
- **📢 Team Broadcasting**: Real-time notifications via multiple channels
- **🧠 Continuous Learning**: Learns from every resolved incident
- **🛡️ Safety Controls**: Risk assessment and human approval for dangerous actions
- **📊 24/7 Monitoring**: Always-on webhook server for instant incident response

## 📋 Prerequisites

- Python 3.9+
- OpenAI API key (for AI analysis)
- PagerDuty account (for webhook integration)
- Optional: Slack/Email/Teams for notifications

## 🛠️ Installation & Setup

### 1. Clone and Install:
```bash
git clone <repository-url>
cd agentic-sre-system
pip install -r requirements.txt
```

### 2. Environment Configuration:
```bash
cp .env.example .env
```

Edit `.env` with your settings:
```bash
# Required for AI Analysis
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Team Notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK
SMTP_SERVER=smtp.gmail.com
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
TEAM_EMAIL_RECIPIENTS=team@company.com,sre@company.com

# Optional: Microsoft Teams
TEAMS_WEBHOOK_URL=https://outlook.office.com/webhook/YOUR/TEAMS/WEBHOOK

# Knowledge Base
KNOWLEDGE_BASE_PATH=knowledge_base.json

# Risk Thresholds
MAX_RISK_THRESHOLD=0.8
```

### 3. Start the System:
```bash
# Start the webhook server (your main application)
python webhook_server.py --port 8000

# In another terminal, test it works
python tests/test_webhook_format.py
```

## 🚀 How to Run the Project

### **🎯 Option 1: Quick Start (Recommended for Testing)**

#### **Step 1: Start the Webhook Server**
```bash
cd "c:\Users\ADMIN\CascadeProjects\agentic-sre-system"
python webhook_server.py --port 8000
```

**Expected Output:**
```
========================================
SRE AGENT WEBHOOK RECEIVER
========================================
Starting server on http://0.0.0.0:8000

Endpoints:
- GET  /           : Health check
- GET  /health     : Detailed health
- POST /webhook/pagerduty : PagerDuty webhook
- GET  /incidents  : Active incidents
- GET  /stats      : System statistics

Your SRE Agent will now automatically fix issues!
========================================
```

#### **Step 2: Verify Server is Running**
Open a **new terminal** (keep the first terminal running):
```bash
# Check server health
curl http://localhost:8000/health

# Or on Windows:
Invoke-WebRequest -Uri http://localhost:8000/health -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "healthy",
  "sre_system": "initialized",
  "active_incidents": 0,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

#### **Step 3: Test with Sample Incidents**
```bash
# Test webhook functionality
python tests/test_webhook_format.py

# Test specific incident types
python tests/test_webhook.py --scenario critical --url http://localhost:8000/webhook/pagerduty
python tests/test_webhook.py --scenario database --url http://localhost:8000/webhook/pagerduty
python tests/test_webhook.py --scenario memory --url http://localhost:8000/webhook/pagerduty

# Test all scenarios at once
python tests/test_webhook.py --url http://localhost:8000/webhook/pagerduty
```

#### **Step 4: See Knowledge Base Learning**
```bash
# Visual demonstration of learning
python tests/visual_demo.py

# Simple knowledge base test
python tests/simple_demo.py
```

### **🔧 Option 2: Production Deployment**

#### **Step 1: Configure Environment**
```bash
# Copy and edit environment file
cp .env.example .env

# Edit with your actual API keys and settings
notepad .env
```

**Required `.env` settings:**
```bash
# Required for AI Analysis
OPENAI_API_KEY=your_actual_openai_api_key

# Optional: Team Notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK
SMTP_SERVER=smtp.gmail.com
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
TEAM_EMAIL_RECIPIENTS=team@company.com,sre@company.com
```

#### **Step 2: Start Production Server**
```bash
# Start on all interfaces (for external access)
python webhook_server.py --host 0.0.0.0 --port 8000

# Or run in background (Linux/Mac)
nohup python webhook_server.py --host 0.0.0.0 --port 8000 > sre-agent.log 2>&1 &
```

#### **Step 3: Configure PagerDuty Webhook**
1. **Go to PagerDuty**: Integrations → Webhooks → Add New
2. **Webhook Settings**:
   - **Name**: `SRE Auto-Fix Agent`
   - **Webhook URL**: `http://your-server:8000/webhook/pagerduty`
   - **Events**: ✅ Incident Triggered, ✅ Incident Acknowledged, ✅ Incident Resolved
3. **Save and Test**

#### **Step 4: Verify Production Setup**
```bash
# Check server status
curl http://your-server:8000/health

# Monitor active incidents
curl http://your-server:8000/incidents

# View knowledge base statistics
curl http://your-server:8000/stats
```

### **🐳 Option 3: Docker Deployment**

#### **Step 1: Create Dockerfile**
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "webhook_server.py", "--host", "0.0.0.0"]
```

#### **Step 2: Build and Run**
```bash
# Build Docker image
docker build -t sre-agent .

# Run container
docker run -d -p 8000:8000 --env-file .env sre-agent

# Check logs
docker logs -f <container_id>
```

### **🖥️ Option 4: Windows Service**

#### **Step 1: Create Service Script**
Create `run_sre_agent.bat`:
```batch
@echo off
cd /d "C:\Users\ADMIN\CascadeProjects\agentic-sre-system"
python webhook_server.py --port 8000
```

#### **Step 2: Install as Windows Service**
```bash
# Using NSSM (Non-Sucking Service Manager)
nssm install "SRE Agent" "C:\path\to\run_sre_agent.bat"
nssm start "SRE Agent"
```

### **📊 Monitoring Your Running System**

#### **Health Check Endpoints:**
```bash
# Basic health
curl http://localhost:8000/

# Detailed health
curl http://localhost:8000/health

# Active incidents
curl http://localhost:8000/incidents

# System statistics
curl http://localhost:8000/stats
```

#### **Log Monitoring:**
```bash
# View server logs in real-time
tail -f sre-agent.log

# Or on Windows
Get-Content -Wait -Path sre-agent.log
```

### **🛑 How to Stop the System**

#### **Stop Development Server:**
- Press `Ctrl+C` in the terminal running the server

#### **Stop Production Server:**
```bash
# Find and kill process
ps aux | grep webhook_server
kill <process_id>

# Or if running in background
kill %1

# Windows
taskkill /F /IM python.exe
```

#### **Stop Docker Container:**
```bash
docker stop <container_id>
docker rm <container_id>
```

### **🔄 Common Running Scenarios**

#### **Development Mode:**
```bash
# Terminal 1: Start server
python webhook_server.py --port 8000

# Terminal 2: Test functionality
python tests/test_webhook_format.py
```

#### **Testing Mode:**
```bash
# Quick test without full server
python tests/visual_demo.py
python tests/simple_demo.py
```

#### **Production Mode:**
```bash
# Production server with logging
python webhook_server.py --host 0.0.0.0 --port 8000 > production.log 2>&1 &
```

### **✅ Verification Checklist**

Before using your SRE Agent in production, verify:

- [ ] **Server starts successfully**: `python webhook_server.py --port 8000`
- [ ] **Health check passes**: `curl http://localhost:8000/health`
- [ ] **Webhook receives data**: `python tests/test_webhook_format.py`
- [ ] **Knowledge base learns**: `python tests/visual_demo.py`
- [ ] **Environment variables set**: Check `.env` file
- [ ] **PagerDuty webhook configured**: Test with real PagerDuty alert
- [ ] **Team notifications work**: Check Slack/Email/Teams

### **🚨 Troubleshooting Running Issues**

#### **Port Already in Use:**
```bash
# Find what's using port 8000
netstat -an | grep 8000

# Use different port
python webhook_server.py --port 8001
```

#### **Permission Denied:**
```bash
# Check file permissions
ls -la webhook_server.py

# Run with appropriate permissions
sudo python webhook_server.py --port 8000
```

#### **Environment Variables Missing:**
```bash
# Check environment
echo $OPENAI_API_KEY

# Load environment file
export $(cat .env | xargs)
python webhook_server.py --port 8000
```

#### **Connection Issues:**
```bash
# Test local connectivity
curl http://localhost:8000/health

# Test remote connectivity
curl http://your-server-ip:8000/health

# Check firewall settings
telnet your-server-ip 8000
```

---

**🎉 Your SRE Agent is now running!** 

**Next Steps:**
1. Keep the server running in one terminal
2. Configure PagerDuty webhook to point to your server
3. Test with real incidents
4. Monitor the learning and automation in action

## 🎯 Quick Start Guide

### **Step 1: Start Your SRE Agent**
```bash
python webhook_server.py --port 8000
```
You'll see:
```
========================================
SRE AGENT WEBHOOK RECEIVER
========================================
Starting server on http://0.0.0.0:8000
Your SRE Agent will now automatically fix issues!
========================================
```

### **Step 2: Configure PagerDuty Webhook**
1. Go to PagerDuty → Integrations → Webhooks → Add New
2. Set Webhook URL: `http://your-server:8000/webhook/pagerduty`
3. Select events: "Incident Triggered", "Acknowledged", "Resolved"
4. Save and test

### **Step 3: Test the System**
```bash
# Test webhook formats
python tests/test_webhook_format.py

# Test full incident scenarios
python tests/test_webhook.py --url http://localhost:8000/webhook/pagerduty

# See knowledge base learning
python tests/visual_demo.py
```

## 🧠 Learning Flow & Human Interaction

### **📚 Knowledge Base Learning Flow**

The SRE Agent continuously learns from every incident to improve future responses:

```
Incident Occurs → Process & Resolve → Extract Patterns → Update Knowledge Base → Future Incidents Benefit
```

#### **🔄 Learning Cycle Steps:**

1. **Incident Processing & Logging**
   ```
   Alert Received → Log Incident → Analyze → Execute → Log Actions → Log Outcomes → Store Results
   ```

2. **Pattern Extraction from Logs**
   ```
   Mine Incident Logs → Extract Action Logs → Analyze Outcome Logs → Identify Patterns → Store for Future
   ```

3. **Knowledge Storage from Logs**
   ```
   Process Log Data → Track Solution Effectiveness → Update Pattern Statistics → Calculate Cost Savings
   ```

4. **Future Matching from Logged Patterns**
   ```
   New Alert → Search Logged Patterns → Find Best Solution → Apply with Confidence → Log Results
   ```

#### **🗂️ Comprehensive Logging System:**

##### **What Gets Logged:**
- **Every Incident**: All alerts, timestamps, severity, source, metadata
- **Every Action**: Automatic executions, manual interventions, human approvals
- **Every Outcome**: Success/failure, resolution time, cost impact, lessons learned
- **Every Decision**: Risk assessments, AI vs knowledge choices, human inputs

##### **Log Structure:**
```json
{
  "incident_log": {
    "id": "inc-001",
    "timestamp": "2024-01-01T12:00:00Z",
    "alert": {...},
    "severity": "critical",
    "source": "pagerduty"
  },
  "action_log": {
    "incident_id": "inc-001",
    "actions": [
      {"type": "automatic", "action": "restart_service", "success": true},
      {"type": "human_approval", "action": "increase_memory", "approved": true}
    ]
  },
  "outcome_log": {
    "incident_id": "inc-001",
    "resolution_time": 180,
    "status": "resolved",
    "cost_saved": 25.0,
    "knowledge_created": true
  }
}
```

##### **Knowledge Extraction from Logs:**
```python
# Pattern: CPU incidents with database connections
pattern = {
    "keywords": ["cpu", "database", "connection"],
    "incidents": 15,
    "success_rate": 0.93,
    "avg_resolution": 3.2,
    "best_actions": ["increase_db_pool", "restart_service"],
    "cost_savings": 450.0
}
```

##### **Log-to-Knowledge Pipeline:**
```
Raw Logs → Structured Processing → Pattern Mining → Effectiveness Analysis → Knowledge Base Storage
```

#### **📊 Learning Components:**

##### **Pattern Recognition**
- **Keyword Extraction**: Removes stop words, extracts meaningful terms
- **Incident Classification**: CPU, Memory, Database, Network, Security, Performance
- **Similarity Scoring**: Multi-factor matching (message 40% + source 15% + severity 15% + service 20% + metrics 10%)
- **Success Tracking**: Resolution rates, time metrics, effectiveness scores

##### **Solution Effectiveness**
- **Success Rate**: Percentage of successful resolutions
- **Resolution Time**: Average time to fix similar incidents
- **Cost Savings**: Time saved, money saved, AI calls avoided
- **Automation Level**: Manual, Partially Automated, Fully Automated

##### **Learning Analytics**
- **Health Score**: Overall knowledge base quality (0-100%)
- **Trend Analysis**: Automation trends, performance improvements
- **Recommendations**: AI-generated improvement suggestions
- **Cluster Analysis**: Groups similar incidents for pattern identification

#### **🎯 Learning Example:**

**First Incident:**
```
Alert: "CRITICAL: High CPU usage on web-server-01 - Database connections failing"
Actions: Increased DB pool, restarted server, verified connectivity
Result: Resolved in 5 minutes
Stored: Pattern "cpu+database+critical" with 100% success rate
Notification: "🤖 AI Analysis: New incident resolved and learned"
```

**Similar Future Incident:**
```
Alert: "CRITICAL: High CPU usage on web-server-02 - Database connections failing"  
Knowledge Base: Found 99% similar incident with proven solution
Action: Automatically apply same solution
Result: Resolved in 2 minutes (learned optimization)
Notification: "🧠 Knowledge Applied: Used learned solution (99% match) - saved 3 minutes!"
```

#### **📢 Knowledge-Based Notifications:**

When the system finds and uses knowledge from the knowledge base, it sends special notifications:

##### **Knowledge Found Alert**
```
🧠 KNOWLEDGE BASE MATCH FOUND
├── Incident: High CPU on web-server-02
├── Similarity: 99% match with incident inc-001
├── Solution Applied: Increased DB pool from 100→200
├── Expected Resolution: 2 minutes
├── Confidence: 95% (based on 5 previous successes)
└── Cost Savings: ~$15 (AI call avoided)
```

##### **Learning Notification**
```
📚 NEW PATTERN LEARNED
├── Incident Type: cpu_database_critical
├── Pattern: cpu+database+critical+web-api
├── Solution: DB pool increase + service restart
├── Success Rate: 100% (5/5 incidents)
├── Avg Resolution: 3.2 minutes
└── Future Automation: Enabled
```

##### **Continuous Improvement Alert**
```
🚀 KNOWLEDGE BASE IMPROVED
├── Total Patterns: 47
├── Success Rate: 94% (up from 89%)
├── Avg Resolution: 2.8 minutes (down from 4.1)
├── AI Calls Saved: 23 this month
└── Cost Savings: $345 this month
```

### **👥 Human Interaction Flow**

The SRE Agent includes humans in the loop when necessary for safety and complex decisions:

```
Incident → Auto-Assess → Risk Analysis → [Decision Point] → Auto-Fix OR Human Approval
```

#### **🛡️ Safety & Human-in-the-Loop Triggers:**

##### **Automatic Execution (No Human Needed)**
- **Risk Score < 0.3**: Low-risk actions
- **Proven Solutions**: 90%+ success rate in knowledge base
- **Standard Remedies**: Restart services, clear cache, scale resources
- **Examples**: 
  - CPU high → Restart service
  - Memory leak → Increase memory limits
  - Disk full → Clear temporary files

##### **Human Approval Required (Risk Score 0.3-0.8)**
- **Medium Risk**: Potential impact on multiple services
- **New Solutions**: No history in knowledge base
- **Complex Actions**: Database changes, configuration updates
- **Examples**:
  - Database schema changes
  - Load balancer reconfiguration  
  - Security policy updates

##### **Human Intervention Required (Risk Score > 0.8)**
- **High Risk**: Critical infrastructure changes
- **Unknown Patterns**: No similar incidents found
- **Potential Data Loss**: Actions that might affect data
- **Examples**:
  - Database deletion or major changes
  - Production certificate updates
  - Network routing changes

#### **📢 Human Notification Channels:**

##### **Immediate Alerts**
- **Slack**: Real-time incident notifications
- **Email**: Detailed incident reports and action summaries
- **Teams**: Microsoft Teams integration for enterprise environments

##### **Approval Workflows**
```
1. Agent detects high-risk action
2. Sends approval request with details:
   - Incident summary
   - Proposed action
   - Risk assessment
   - Potential impact
3. Human reviews and approves/rejects
4. Agent executes based on decision
5. Results are logged and learned from
```

#### **🔄 Human Learning Integration:**

##### **Feedback Loop**
```
Human Action → Agent Observes → Pattern Extraction → Future Automation
```

- **Manual Resolutions**: When humans fix incidents, agent learns the pattern
- **Approval Decisions**: Human approval/rejection teaches risk assessment
- **Custom Actions**: New solutions added to knowledge base
- **Performance Metrics**: Human feedback improves solution quality

##### **Collaborative Features**
- **Incident History**: Complete log of all incidents and resolutions
- **Solution Reviews**: Humans can rate and improve automated solutions
- **Pattern Validation**: Humans can confirm or reject identified patterns
- **Knowledge Curation**: Manual cleanup and organization of learned patterns

#### **🎯 Human Interaction Examples:**

##### **Example 1: Automatic Resolution**
```
Incident: High memory usage on api-service
Risk Score: 0.2 (Low)
Action: Automatically restart pod and increase memory
Human: Notified after resolution for awareness
Result: Resolved in 2 minutes, pattern learned
```

##### **Example 2: Human Approval**
```
Incident: Database connection pool exhausted
Risk Score: 0.6 (Medium)
Action: Proposed connection pool increase from 100 to 200
Human: Receives Slack notification, reviews impact, approves
Result: Action executed, success pattern stored for future automation
```

##### **Example 3: Human Intervention**
```
Incident: Critical security breach detected
Risk Score: 0.9 (High)
Action: Immediate human alert with full context
Human: Takes manual control, investigates, resolves
Result: Manual action logged, security pattern learned for future detection
```

#### **📊 Human Interaction Metrics:**

- **Automation Rate**: Percentage of incidents resolved without human intervention
- **Approval Rate**: Percentage of human requests that are approved
- **Intervention Time**: Average time for humans to respond to critical incidents
- **Collaboration Score**: Effectiveness of human-AI teamwork

### **🎛️ Configuration of Human Interaction:**

#### **Environment Variables**
```bash
# Risk thresholds for human interaction
MAX_RISK_THRESHOLD=0.8          # Above this requires human intervention
APPROVAL_THRESHOLD=0.5         # Above this requires human approval

# Human notification settings
HUMAN_NOTIFICATION_CHANNELS=slack,email  # Channels for human alerts
URGENT_ESCALATION_TIMEOUT=300   # Seconds before urgent escalation
```

#### **Customization Options**
- **Risk Assessment**: Customize risk scoring for your environment
- **Approval Workflows**: Define who can approve different types of actions
- **Notification Preferences**: Choose channels and urgency levels
- **Learning Sensitivity**: Adjust how aggressively the system learns from human actions

---

## 📊 Detailed Workflow & Function Flows

### **🔄 Main Incident Processing Flow**

```
PagerDuty Alert → Webhook Server → SRE Workflow → Resolution → Team Notification
```

### **1. Webhook Server Functions**

#### **`PagerDutyWebhookReceiver.__init__()`**
- **Purpose**: Initializes the SRE system components
- **What it does**: 
  - Creates AgenticSRESystem instance
  - Sets up tracking for active incidents
- **Called when**: Server starts

#### **`parse_pagerduty_alert(webhook_data)`**
- **Purpose**: Converts PagerDuty webhook to internal alert format
- **What it does**:
  1. Extracts incident information from webhook
  2. Maps severity levels (critical→CRITICAL, error→HIGH, etc.)
  3. Extracts metrics from alert body (CPU%, memory%, etc.)
  4. Creates structured alert object
- **Example**: 
  - Input: `{"incident": {"title": "High CPU", "severity": "critical"}}`
  - Output: `Alert(id="...", severity=AlertSeverity.CRITICAL, ...)`

#### **`process_pagerduty_incident(webhook_data)`**
- **Purpose**: Main incident processing coordinator
- **What it does**:
  1. Parses webhook data into alert format
  2. Checks if incident already being processed
  3. Calls SRE system to process the alert
  4. Handles errors and logging
  5. Returns processing results
- **Flow**: Webhook → Parse → Process → Return Result

### **2. SRE Workflow Functions (LangGraph)**

#### **`_build_workflow()`**
- **Purpose**: Creates the incident response workflow graph
- **What it does**:
  1. Defines workflow steps (nodes)
  2. Connects steps with conditional logic
  3. Sets up memory for state persistence
- **Workflow Steps**:
  ```
  analyze_alert → check_knowledge_base → [conditional] → 
  gather_context → assess_situation → recommend_actions → 
  assess_risks → [conditional] → execute_actions → 
  verify_resolution → learn_and_update
  ```

#### **`_analyze_alert(state)`**
- **Purpose**: Initial alert processing and categorization
- **What it does**:
  1. Sets incident status to "investigating"
  2. Determines urgency from severity level
  3. Updates timestamp
- **Example**: Critical alerts → high urgency, Medium alerts → medium urgency

#### **`_check_knowledge_base(state)`**
- **Purpose**: Searches for similar past incidents
- **What it does**:
  1. Calls knowledge base to find similar incidents
  2. Compares message content, source, severity, service
  3. Calculates similarity score (0-100%)
  4. If similarity > 80% and has good solution → use it
  5. Otherwise → proceed to AI analysis
- **Decision Logic**:
  ```
  IF similar_incidents_found AND similarity > 80%:
      Use knowledge base solution
  ELSE:
      Use AI analysis + notify team
  ```

#### **`_gather_context(state)`**
- **Purpose**: Collects additional data from monitoring systems
- **What it does**:
  1. Fetches service health status via MCP
  2. Gets recent metrics (CPU, memory, etc.)
  3. Retrieves relevant logs
  4. Stores all context data for AI analysis
- **Example**: For CPU alert → gets CPU metrics, service health, error logs

#### **`_assess_situation(state)`**
- **Purpose**: AI-powered incident analysis
- **What it does**:
  1. Sends alert data and context to OpenAI
  2. Asks AI to identify root cause
  3. Gets confidence score and risk assessment
  4. Updates incident with AI findings
- **AI Prompt**: "You are an expert SRE. Analyze this incident and identify root cause..."
- **Output**: `{"root_cause": "Database pool exhaustion", "confidence": 0.85, ...}`

#### **`_recommend_actions(state)`**
- **Purpose**: Gets AI-recommended remediation actions
- **What it does**:
  1. Sends incident analysis to OpenAI
  2. Requests specific remediation steps
  3. Gets prioritized action list
  4. Stores recommendations for risk assessment
- **Example Output**: `["Increase DB pool size", "Restart services", "Monitor for 5 mins"]`

#### **`_assess_risks(state)`**
- **Purpose**: Evaluates risks of recommended actions
- **What it does**:
  1. For each action, asks AI to assess risk
  2. Gets risk score (0-1) and potential side effects
  3. Determines if action needs human approval
  4. Sets approval requirements
- **Risk Logic**:
  ```
  IF risk_score > 0.8 OR requires_approval:
      Set human_approval_required = True
  ```

#### **`_should_execute(state)`**
- **Purpose**: Decides whether to execute actions automatically
- **What it does**:
  1. Checks maximum risk score of all actions
  2. If high risk → requires manual approval
  3. If medium risk → recommends human review
  4. If low risk → executes automatically
- **Decision Tree**:
  ```
  risk > 0.8 → "approve" (human required)
  risk > 0.6 → "manual" (human recommended)  
  else → "execute" (automatic)
  ```

#### **`_execute_actions(state)`**
- **Purpose**: Executes remediation actions
- **What it does**:
  1. For each recommended action:
     - Parses action command
     - Calls MCP client to execute
     - Records success/failure
  2. Updates incident with execution results
- **Example**: "restart api-server" → MCP call to restart service

#### **`_verify_resolution(state)`**
- **Purpose**: Confirms incident is resolved
- **What it does**:
  1. Checks service health again
  2. Validates metrics are back to normal
  3. Updates incident status to "resolved" if fixed
  4. If not resolved → marks for manual investigation

#### **`_learn_and_update(state)`**
- **Purpose**: Learns from incident and updates knowledge base
- **What it does**:
  1. Extracts learning data (pattern, solution, effectiveness)
  2. If incident resolved → adds to knowledge base
  3. Updates pattern recognition
  4. Broadcasts final status to team
- **Learning**: "High CPU + DB errors → Increase DB connections" → stored for future

### **3. Knowledge Base Functions**

#### **`search_similar_incidents(alert, threshold)`**
- **Purpose**: Finds similar past incidents
- **What it does**:
  1. Compares alert message keywords
  2. Matches source and severity
  3. Checks service/metadata
  4. Calculates similarity score
  5. Returns incidents above threshold
- **Scoring**: 
  ```
  Message similarity: 40%
  Source match: 20%
  Severity match: 20%
  Service match: 20%
  Total = 0-100%
  ```

#### **`add_incident_solution(incident, solution)`**
- **Purpose**: Stores successful incident resolution
- **What it does**:
  1. Saves incident data and alert
  2. Stores solution with effectiveness rating
  3. Updates pattern recognition
  4. Saves to JSON knowledge base
- **Pattern Learning**: Extracts keywords like "database", "cpu", "memory"

### **4. Team Broadcasting Functions**

#### **`broadcast_incident(incident, message_type)`**
- **Purpose**: Sends notifications to team channels
- **What it does**:
  1. Formats message for each channel (Slack, Email, Teams)
  2. Sends to all configured channels
  3. Tracks delivery success
  4. Logs broadcast history
- **Message Types**: "new_incident", "kb_solution_found", "ai_analysis_required", "resolved"

#### **`_broadcast_slack(message)`**
- **Purpose**: Sends formatted message to Slack
- **What it does**:
  1. Creates Slack payload with colors and formatting
  2. Sends via webhook URL
  3. Handles errors gracefully

## 🧪 Testing & Development

### **Test Files Location**
All testing files are organized in the `/tests` folder:

```
tests/
├── test_webhook.py          # Full PagerDuty simulation
├── test_webhook_format.py   # JSON format testing
├── visual_demo.py           # Step-by-step demonstration
├── simple_demo.py           # Basic knowledge base demo
└── README.md                # Test documentation
```

### **Running Tests**
```bash
# Test webhook functionality
python tests/test_webhook.py --url http://localhost:8000/webhook/pagerduty

# Test different webhook formats
python tests/test_webhook_format.py

# See knowledge base learning in action
python tests/visual_demo.py

# Quick functionality test
python tests/simple_demo.py
```

## 📊 Monitoring & Endpoints

### **Health Check Endpoints**
- `GET /` - Basic health check
- `GET /health` - Detailed system status
- `GET /incidents` - Currently processing incidents
- `GET /stats` - Knowledge base statistics

### **Example Health Check**
```bash
curl http://localhost:8000/health
```
Response:
```json
{
  "status": "healthy",
  "sre_system": "initialized",
  "active_incidents": 0,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## 🔄 Complete Incident Example

### **Scenario**: High CPU Alert from PagerDuty

1. **PagerDuty sends webhook**:
   ```json
   {
     "type": "incident.trigger",
     "incident": {
       "id": "PD123",
       "title": "High CPU on web-server-01",
       "severity": "critical"
     }
   }
   ```

2. **Webhook Server receives** → `POST /webhook/pagerduty`

3. **SRE Workflow processes**:
   ```
   analyze_alert → check_knowledge_base → gather_context → 
   assess_situation → recommend_actions → assess_risks → 
   execute_actions → verify_resolution → learn_and_update
   ```

4. **Knowledge Base Check**:
   - Finds similar incident (95% similarity)
   - Uses known solution: "Scale database connections"

5. **Automatic Execution**:
   - Executes MCP command: increase_db_pool_size
   - Restarts affected services
   - Monitors for 5 minutes

6. **Team Notification**:
   - Slack: "✅ Incident PD123 resolved using KB solution"
   - Email: Summary with actions taken

7. **Learning**:
   - Stores success pattern
   - Updates confidence ratings
   - Improves future matching

**Total Time**: ~30 seconds vs manual hours

## 🛡️ Safety & Security

### **Risk Management**
- All actions assessed for risk before execution
- High-risk actions require human approval
- Automatic rollback plans for dangerous operations
- Circuit breakers prevent cascading failures

### **Data Protection**
- No sensitive data stored in plain text
- API keys in environment variables only
- Knowledge base stores patterns, not sensitive content

## 📈 Performance Metrics

Track these key metrics:
- **MTTD** (Mean Time to Detect): < 1 minute
- **MTTR** (Mean Time to Resolve): < 5 minutes for known issues
- **Knowledge Base Hit Rate**: Percentage resolved with existing solutions
- **Automation Rate**: Percentage of incidents handled without human intervention
- **AI Cost Savings**: Reduced API calls from knowledge base reuse

## 🚀 Production Deployment

### **Docker Deployment**
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "webhook_server.py", "--host", "0.0.0.0"]
```

### **Systemd Service**
```ini
[Unit]
Description=SRE Agent Webhook Server
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/sre-agent
ExecStart=/usr/bin/python3 webhook_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### **Environment Checklist**
- [ ] OpenAI API key configured
- [ ] PagerDuty webhook set up
- [ ] Team notification channels configured
- [ ] Knowledge base file permissions set
- [ ] Risk thresholds appropriate for environment
- [ ] Monitoring and logging configured

## 🆘 Troubleshooting

### **Common Issues**

**Server won't start**:
```bash
# Check port availability
netstat -an | grep 8000

# Use different port
python webhook_server.py --port 8001
```

**Webhook not working**:
```bash
# Test webhook format
python tests/test_webhook_format.py

# Check server logs for errors
curl http://localhost:8000/health
```

**Knowledge base not learning**:
```bash
# Check file permissions
ls -la knowledge_base.json

# Test knowledge base manually
python tests/simple_demo.py
```

### **Getting Help**
1. Check the test files for working examples
2. Review server logs for error messages
3. Test with `test_webhook_format.py` for connectivity
4. Check environment variables are set correctly

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Update documentation
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

---

**🎉 Your SRE Agent is now ready to automatically fix PagerDuty incidents 24/7!**

Start with `python webhook_server.py --port 8000` and configure your PagerDuty webhook to point to `http://your-server:8000/webhook/pagerduty`.
