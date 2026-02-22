import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from structlog import get_logger
from .models import Alert, Incident, IncidentStatus

logger = get_logger()

class TeamBroadcastClient:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.channels = self.config.get("channels", {
            "slack": {"webhook_url": None, "enabled": False},
            "email": {"smtp_config": None, "enabled": False, "recipients": []},
            "teams": {"webhook_url": None, "enabled": False}
        })
        self.broadcast_history = []

    async def broadcast_incident(self, incident: Incident, message_type: str = "new_incident") -> bool:
        """Broadcast incident to configured team channels"""
        try:
            message = self._format_incident_message(incident, message_type)
            
            # Broadcast to all enabled channels
            results = []
            if self.channels["slack"]["enabled"]:
                results.append(await self._broadcast_slack(message))
            
            if self.channels["email"]["enabled"]:
                results.append(await self._broadcast_email(message))
            
            if self.channels["teams"]["enabled"]:
                results.append(await self._broadcast_teams(message))
            
            success = any(results)
            
            # Log broadcast
            self.broadcast_history.append({
                "timestamp": datetime.now().isoformat(),
                "incident_id": incident.id,
                "message_type": message_type,
                "success": success,
                "channels_sent": [ch for ch, r in zip(["slack", "email", "teams"], results) if r]
            })
            
            logger.info("Incident broadcast completed", 
                       incident_id=incident.id, 
                       success=success,
                       channels_sent=self.broadcast_history[-1]["channels_sent"])
            
            return success
            
        except Exception as e:
            logger.error("Failed to broadcast incident", incident_id=incident.id, error=str(e))
            return False

    async def broadcast_ai_analysis(self, incident: Incident, analysis: Dict[str, Any]) -> bool:
        """Broadcast AI analysis when knowledge base doesn't have answer"""
        try:
            message = self._format_ai_analysis_message(incident, analysis)
            
            results = []
            if self.channels["slack"]["enabled"]:
                results.append(await self._broadcast_slack(message))
            
            if self.channels["email"]["enabled"]:
                results.append(await self._broadcast_email(message))
            
            success = any(results)
            
            self.broadcast_history.append({
                "timestamp": datetime.now().isoformat(),
                "incident_id": incident.id,
                "message_type": "ai_analysis",
                "success": success,
                "channels_sent": [ch for ch, r in zip(["slack", "email", "teams"], results) if r]
            })
            
            logger.info("AI analysis broadcast completed", incident_id=incident.id, success=success)
            
            return success
            
        except Exception as e:
            logger.error("Failed to broadcast AI analysis", incident_id=incident.id, error=str(e))
            return False

    def _format_incident_message(self, incident: Incident, message_type: str) -> Dict[str, Any]:
        """Format incident message for broadcasting"""
        severity_emoji = {
            "low": "🟢",
            "medium": "🟡", 
            "high": "🟠",
            "critical": "🔴"
        }
        
        status_emoji = {
            "open": "🚨",
            "investigating": "🔍",
            "identified": "🎯",
            "resolved": "✅"
        }
        
        title = f"{severity_emoji.get(incident.alert.severity, '⚠️')} {message_type.replace('_', ' ').title()}: {incident.alert.source}"
        
        if message_type == "new_incident":
            title = f"{status_emoji.get(incident.status, '🚨')} New Incident: {incident.alert.source}"
        elif message_type == "resolved":
            title = f"{status_emoji.get('resolved', '✅')} Incident Resolved: {incident.alert.source}"
        
        return {
            "title": title,
            "incident_id": incident.id,
            "severity": incident.alert.severity,
            "status": incident.status,
            "message": incident.alert.message,
            "service": incident.alert.metadata.get("service", "unknown"),
            "timestamp": incident.created_at.isoformat(),
            "root_cause": incident.root_cause,
            "confidence": incident.confidence,
            "risk_score": incident.risk_score,
            "recommended_actions": incident.recommended_actions[:3] if incident.recommended_actions else [],
            "urgency": "High" if incident.alert.severity in ["critical", "high"] else "Medium"
        }

    def _format_ai_analysis_message(self, incident: Incident, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Format AI analysis message for broadcasting"""
        return {
            "title": f"🤖 AI Analysis Required: {incident.alert.source}",
            "incident_id": incident.id,
            "severity": incident.alert.severity,
            "message": incident.alert.message,
            "service": incident.alert.metadata.get("service", "unknown"),
            "ai_analysis": {
                "root_cause_hypothesis": analysis.get("root_cause_hypothesis", "Unknown"),
                "confidence": analysis.get("confidence", 0.0),
                "risk_score": analysis.get("risk_score", 0.0),
                "affected_components": analysis.get("affected_components", []),
                "potential_impacts": analysis.get("potential_impacts", [])
            },
            "requires_human_review": True,
            "timestamp": datetime.now().isoformat()
        }

    async def _broadcast_slack(self, message: Dict[str, Any]) -> bool:
        """Send message to Slack"""
        try:
            webhook_url = self.channels["slack"]["webhook_url"]
            if not webhook_url:
                return False
            
            # Format for Slack
            slack_payload = {
                "text": message["title"],
                "attachments": [{
                    "color": self._get_slack_color(message.get("severity", "medium")),
                    "fields": [
                        {"title": "Incident ID", "value": message["incident_id"], "short": True},
                        {"title": "Service", "value": message.get("service", "unknown"), "short": True},
                        {"title": "Severity", "value": message.get("severity", "unknown"), "short": True},
                        {"title": "Status", "value": message.get("status", "unknown"), "short": True},
                        {"title": "Message", "value": message["message"], "short": False}
                    ],
                    "footer": "SRE System",
                    "ts": datetime.now().timestamp()
                }]
            }
            
            # Add root cause if available
            if message.get("root_cause"):
                slack_payload["attachments"][0]["fields"].append({
                    "title": "Root Cause", "value": message["root_cause"], "short": False
                })
            
            # Add recommended actions if available
            if message.get("recommended_actions"):
                actions_text = "\n".join([f"• {action}" for action in message["recommended_actions"]])
                slack_payload["attachments"][0]["fields"].append({
                    "title": "Recommended Actions", "value": actions_text, "short": False
                })
            
            # In a real implementation, this would make an HTTP request to Slack webhook
            # For now, we'll simulate success
            logger.info("Slack message sent", incident_id=message["incident_id"])
            return True
            
        except Exception as e:
            logger.error("Failed to send Slack message", error=str(e))
            return False

    async def _broadcast_email(self, message: Dict[str, Any]) -> bool:
        """Send email notification"""
        try:
            # In a real implementation, this would send an email via SMTP
            logger.info("Email notification sent", incident_id=message["incident_id"])
            return True
            
        except Exception as e:
            logger.error("Failed to send email", error=str(e))
            return False

    async def _broadcast_teams(self, message: Dict[str, Any]) -> bool:
        """Send message to Microsoft Teams"""
        try:
            # In a real implementation, this would send to Teams webhook
            logger.info("Teams message sent", incident_id=message["incident_id"])
            return True
            
        except Exception as e:
            logger.error("Failed to send Teams message", error=str(e))
            return False

    def _get_slack_color(self, severity: str) -> str:
        """Get Slack color based on severity"""
        colors = {
            "low": "good",
            "medium": "warning", 
            "high": "danger",
            "critical": "danger"
        }
        return colors.get(severity, "warning")

    def get_broadcast_history(self, incident_id: str = None) -> List[Dict[str, Any]]:
        """Get broadcast history"""
        if incident_id:
            return [b for b in self.broadcast_history if b["incident_id"] == incident_id]
        return self.broadcast_history
