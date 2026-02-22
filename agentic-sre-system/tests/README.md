# Tests Folder

This folder contains all testing, demo, and development utilities for the SRE Agent, organized by purpose.

## 📁 Directory Structure:

```
tests/
├── 📁 unit/                    # Unit tests for individual components
│   └── test_workflow.py        # Unit tests for SRE workflow logic
├── 📁 integration/             # Integration tests for full workflows
│   ├── test_webhook.py         # Full PagerDuty webhook simulation tests
│   └── test_webhook_format.py  # Tests different webhook JSON formats
├── 📁 demos/                   # Demonstration scripts
│   ├── simple_demo.py          # Basic knowledge base demonstration
│   ├── visual_demo.py          # Visual step-by-step demo with clear output
│   ├── run_demo.py             # Original demo script
│   ├── enhanced_learning_demo.py # Enhanced learning capabilities demo
│   ├── comprehensive_logging_demo.py # Comprehensive logging system demo
│   └── mcp_openai_demo.py      # MCP OpenAI SDK integration demo
├── 📁 setup/                   # Setup and deployment utilities
│   ├── setup_guide.py          # Quick setup and testing guide
│   └── deploy_sre_agent.py     # Deployment instructions and examples
├── 📁 data/                    # Sample data and knowledge bases
│   ├── demo_knowledge_base.json # Sample knowledge base with incidents
│   └── visual_demo_kb.json     # Knowledge base from visual demo
└── README.md                   # This file
```

## 🚀 How to Run Tests & Demos:

### **🧪 Unit Tests:**
```bash
# Run unit tests
python tests/unit/test_workflow.py
```

### **🔗 Integration Tests:**
```bash
# Run webhook integration tests (requires server running)
python tests/integration/test_webhook.py --url http://localhost:8000/webhook/pagerduty

# Run webhook format tests
python tests/integration/test_webhook_format.py
```

### **🎮 Demos:**
```bash
# Basic knowledge base demo
python tests/demos/simple_demo.py

# Visual step-by-step demo
python tests/demos/visual_demo.py

# Enhanced learning demo
python tests/demos/enhanced_learning_demo.py

# Comprehensive logging demo
python tests/demos/comprehensive_logging_demo.py

# MCP OpenAI integration demo
python tests/demos/mcp_openai_demo.py

# Original demo
python tests/demos/run_demo.py
```

### **⚙️ Setup & Deployment:**
```bash
# Quick setup guide
python tests/setup/setup_guide.py

# Deployment guide
python tests/setup/deploy_sre_agent.py
```

## 📋 Test Scenarios & Demos:

### **🧪 Unit Tests:**
- **Workflow Logic**: Test individual workflow components
- **Decision Making**: Validate risk assessment and decision logic
- **Knowledge Base**: Test pattern matching and storage

### **🔗 Integration Tests:**
- **Webhook Processing**: Full PagerDuty webhook handling
- **End-to-End Workflow**: Complete incident response flow
- **API Integration**: Test all external service integrations

### **🎮 Demonstrations:**
- **Simple Demo**: Basic knowledge base functionality
- **Visual Demo**: Step-by-step incident resolution
- **Enhanced Learning**: Advanced pattern recognition and learning
- **Comprehensive Logging**: Complete logging and knowledge extraction
- **MCP OpenAI Integration**: OpenAI SDK integration with MCP server for intelligent tool calling

### **⚙️ Setup Tools:**
- **Setup Guide**: Quick environment setup and testing
- **Deployment Guide**: Production deployment instructions

## 📊 Sample Data:

### **Knowledge Base Samples:**
- `demo_knowledge_base.json`: Pre-populated with sample incidents
- `visual_demo_kb.json`: Generated from visual demo runs

## 🎯 Recommended Testing Workflow:

### **1. Initial Setup:**
```bash
# Run setup guide first
python tests/setup/setup_guide.py
```

### **2. Start the System:**
```bash
# Start webhook server
python webhook_server.py --port 8000
```

### **3. Run Tests:**
```bash
# Test webhook functionality
python tests/integration/test_webhook.py --url http://localhost:8000/webhook/pagerduty

# Test workflow logic
python tests/unit/test_workflow.py
```

### **4. Explore Demos:**
```bash
# See enhanced learning
python tests/demos/enhanced_learning_demo.py

# Check logging system
python tests/demos/comprehensive_logging_demo.py
```

## 🔍 What Each Demo Shows:

### **simple_demo.py**
- Basic knowledge base operations
- Incident storage and retrieval
- Simple pattern matching

### **visual_demo.py**
- Step-by-step incident processing
- Clear console output
- Knowledge base interaction

### **enhanced_learning_demo.py**
- Advanced pattern recognition
- Similarity scoring algorithms
- Learning analytics and insights

### **comprehensive_logging_demo.py**
- Complete event logging
- Knowledge extraction from logs
- Pattern mining and timeline analysis

### **mcp_openai_demo.py**
- OpenAI SDK integration with MCP server
- Intelligent function calling and tool selection
- AI-driven context gathering and analysis

## 📈 Test Coverage:

- ✅ **Webhook Processing**: Full PagerDuty integration
- ✅ **Knowledge Base**: Storage, retrieval, and learning
- ✅ **Workflow Logic**: Decision making and risk assessment
- ✅ **Logging System**: Comprehensive event logging
- ✅ **Pattern Extraction**: Knowledge mining from historical data
- ✅ **Team Broadcasting**: Notification system testing

## 🐛 Troubleshooting:

### **Common Issues:**
1. **Port 8000 in use**: Change webhook server port
2. **Missing dependencies**: Run `pip install -r requirements.txt`
3. **Environment variables**: Copy `.env.example` to `.env`

### **Test Failures:**
- Check server is running for integration tests
- Verify API keys in `.env` file
- Ensure log directory permissions

## � Adding New Tests:

1. **Unit Tests**: Add to `tests/unit/`
2. **Integration Tests**: Add to `tests/integration/`
3. **Demo Scripts**: Add to `tests/demos/`
4. **Sample Data**: Add to `tests/data/`

Follow existing naming conventions and include proper documentation.

### **Webhook Tests:**
- ✅ Critical CPU incidents
- ✅ Database connection issues
- ✅ High memory warnings
- ✅ Different JSON formats

### **Knowledge Base Tests:**
- ✅ Similar incident detection
- ✅ Pattern learning
- ✅ Solution reuse
- ✅ Statistics tracking

### **Integration Tests:**
- ✅ End-to-end incident processing
- ✅ Team broadcasting
- ✅ AI analysis fallback

## 🔧 Configuration:

Most test scripts will automatically:
1. Import from the parent `src/` directory
2. Create sample knowledge base files
3. Clean up after testing

## 📝 Notes:

- All test files are self-contained
- No external API keys required for basic tests
- Knowledge base files are created automatically
- Tests use `localhost:8000` by default

Run these tests to verify your SRE Agent is working correctly before deploying to production!
