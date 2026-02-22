# Knowledge Base and Team Broadcast Features

## Overview

The SRE system now includes intelligent knowledge base analysis and team broadcasting capabilities. When an incident occurs, the system first checks the knowledge base for similar incidents and their solutions. If a good match is found, it uses the existing solution. Otherwise, it falls back to AI analysis and broadcasts the incident to the team.

## How It Works

### 1. Knowledge Base Analysis

1. **Similarity Search**: When a new alert comes in, the system searches the knowledge base for similar incidents based on:
   - Alert message content and keywords
   - Alert source and severity
   - Service/metadata information

2. **Solution Matching**: If similar incidents are found with high similarity (>80%), the system:
   - Uses the previous root cause analysis
   - Applies the previously successful actions
   - Sets confidence based on historical success rates

3. **Fallback to AI**: If no good match is found, the system proceeds with AI analysis and broadcasts to the team.

### 2. Team Broadcasting

The system automatically notifies the team through multiple channels:

- **New Incidents**: Immediate broadcast when incidents are created
- **Knowledge Base Solutions**: Notifies when using existing solutions
- **AI Analysis Required**: Alerts team when AI analysis is needed
- **Resolution**: Final status updates when incidents are resolved

## Configuration

### Environment Variables

```bash
# Knowledge Base
KNOWLEDGE_BASE_PATH=knowledge_base.json

# Slack Integration
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK

# Email Integration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
TEAM_EMAIL_RECIPIENTS=team@company.com,sre@company.com

# Microsoft Teams Integration
TEAMS_WEBHOOK_URL=https://outlook.office.com/webhook/YOUR/TEAMS/WEBHOOK
```

## Knowledge Base Structure

The knowledge base stores:

- **Incidents**: Historical incident data with alerts and resolutions
- **Solutions**: Successful actions and their effectiveness
- **Patterns**: Recurring patterns and their success rates

### Example Knowledge Base Entry

```json
{
  "incidents": [
    {
      "id": "inc-20240101-001",
      "alert": {
        "source": "prometheus",
        "severity": "high",
        "message": "High CPU usage detected on web-server-01",
        "metadata": {"service": "web-api"}
      },
      "root_cause": "Database connection pool exhaustion",
      "confidence": 0.85,
      "status": "resolved"
    }
  ],
  "solutions": {
    "inc-20240101-001": {
      "recommended_actions": [
        "Increase database connection pool size",
        "Restart affected API instances"
      ],
      "executed_actions": [
        "✓ Increase database connection pool size",
        "✓ Restart affected API instances"
      ],
      "effectiveness": 1.0,
      "tags": ["prometheus", "web-api"]
    }
  },
  "patterns": {
    "database": {
      "count": 5,
      "success_rate": 0.8,
      "solutions": [...]
    }
  }
}
```

## Workflow Integration

The enhanced workflow includes these new steps:

1. **analyze_alert** - Initial alert processing
2. **check_knowledge_base** - Search for similar incidents
3. **Conditional Logic**:
   - If good match found → Use knowledge base solution
   - If no match → Use AI analysis and broadcast to team
4. **gather_context** - Collect monitoring data
5. **assess_situation** - AI analysis (if needed)
6. **recommend_actions** - Suggest remediation steps
7. **assess_risks** - Evaluate action risks
8. **execute_actions** - Perform remediation
9. **verify_resolution** - Confirm fix
10. **learn_and_update** - Add successful solutions to knowledge base

## Benefits

- **Faster Resolution**: Reuse successful solutions from similar incidents
- **Consistency**: Apply proven solutions consistently
- **Team Awareness**: Keep team informed of incidents and resolutions
- **Continuous Learning**: System improves with each resolved incident
- **Reduced AI Costs**: Minimize AI usage when solutions already exist

## Usage Examples

### Using the Enhanced System

```python
from src.main import AgenticSRESystem

# Initialize with knowledge base and broadcasting
sre_system = AgenticSRESystem()

# Process an alert
result = await sre_system.process_alert(alert_data)

# Check if knowledge base was used
if result['analysis_results'].get('knowledge_base_used'):
    print(f"Used knowledge base solution with {result['analysis_results']['kb_similarity']:.2f} similarity")
else:
    print("Used AI analysis - team was notified")
```

### Manual Knowledge Base Management

```python
from src.knowledge_base import KnowledgeBaseClient

# Initialize knowledge base
kb = KnowledgeBaseClient()

# Search for similar incidents
similar = await kb.search_similar_incidents(alert, threshold=0.7)

# Get statistics
stats = await kb.get_statistics()
print(f"Resolution rate: {stats['resolution_rate']:.2%}")
```

## Monitoring and Analytics

The system tracks:

- **Knowledge Base Hit Rate**: Percentage of incidents resolved using existing solutions
- **Solution Effectiveness**: Success rates of stored solutions
- **Team Engagement**: Broadcast delivery and response rates
- **Learning Progress**: Growth of the knowledge base over time

This creates a smart, self-improving SRE system that learns from experience and keeps the team informed every step of the way.
