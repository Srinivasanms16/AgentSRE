import os
from openai import AsyncOpenAI
from typing import Dict, Any, List, Optional
from structlog import get_logger
from .models import Alert, Incident

logger = get_logger()

class OpenAIClient:
    def __init__(self, api_key: str, model: str = "gpt-4-turbo-preview"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def analyze_alert(self, alert: Alert, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze alert and provide initial assessment"""
        prompt = f"""
        You are an expert SRE analyzing a production alert. Provide a detailed analysis.

        Alert Details:
        - Source: {alert.source}
        - Severity: {alert.severity}
        - Message: {alert.message}
        - Timestamp: {alert.timestamp}
        - Metrics: {alert.metrics}
        - Logs: {alert.logs[:5]}  # First 5 log entries

        Context:
        - Service Health: {context.get('service_health', {})}
        - Recent Metrics: {context.get('recent_metrics', {})}

        Provide analysis in JSON format:
        {{
            "root_cause_hypothesis": "Most likely cause",
            "confidence": 0.8,
            "risk_score": 0.7,
            "urgency": "high|medium|low",
            "affected_components": ["component1", "component2"],
            "recommended_investigations": ["check_x", "verify_y"],
            "potential_impacts": ["impact1", "impact2"]
        }}
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert SRE assistant. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = response.choices[0].message.content
            return eval(result)  # Parse JSON response
        except Exception as e:
            logger.error("Failed to analyze alert", error=str(e))
            return {"root_cause_hypothesis": "Analysis failed", "confidence": 0.0, "risk_score": 0.5}

    async def recommend_actions(self, incident: Incident, analysis: Dict[str, Any]) -> List[str]:
        """Recommend remediation actions based on analysis"""
        prompt = f"""
        Based on the incident analysis, recommend specific remediation actions.

        Incident Summary:
        - Alert: {incident.alert.message}
        - Root Cause Hypothesis: {analysis.get('root_cause_hypothesis', 'Unknown')}
        - Confidence: {analysis.get('confidence', 0.0)}
        - Risk Score: {analysis.get('risk_score', 0.0)}
        - Affected Components: {analysis.get('affected_components', [])}

        Recommend 3-5 specific actions in order of priority.
        Consider:
        1. Immediate mitigation
        2. Root cause resolution
        3. Prevention of recurrence

        Format as JSON array:
        ["action1", "action2", "action3"]
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert SRE. Provide actionable recommendations as JSON array."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            result = response.choices[0].message.content
            return eval(result)
        except Exception as e:
            logger.error("Failed to recommend actions", error=str(e))
            return ["Manual investigation required"]

    async def assess_risk(self, action: str, incident: Incident) -> Dict[str, Any]:
        """Assess risk of executing a specific action"""
        prompt = f"""
        Assess the risk of executing this action for the incident:

        Action: {action}
        Incident: {incident.alert.message}
        Severity: {incident.alert.severity}
        Affected Service: {incident.alert.metadata.get('service', 'unknown')}

        Provide risk assessment:
        {{
            "risk_score": 0.3,
            "potential_side_effects": ["effect1", "effect2"],
            "rollback_plan": "How to undo if things go wrong",
            "requires_approval": true,
            "estimated_impact": "low|medium|high"
        }}
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a cautious SRE. Assess risks carefully. Respond with JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = response.choices[0].message.content
            return eval(result)
        except Exception as e:
            logger.error("Failed to assess risk", error=str(e))
            return {"risk_score": 0.5, "requires_approval": True, "potential_side_effects": ["Unknown"]}
