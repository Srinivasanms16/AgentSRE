#!/usr/bin/env python3
"""
Comprehensive Logging System for SRE Agent
Logs all events to build knowledge base for future use
"""
import json
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
from structlog import get_logger

logger = get_logger()

class LoggingSystem:
    """Comprehensive logging system for knowledge extraction"""
    
    def __init__(self, log_directory: str = "logs"):
        self.log_directory = Path(log_directory)
        self.log_directory.mkdir(exist_ok=True)
        
        # Log file paths
        self.incident_log_file = self.log_directory / "incidents.jsonl"
        self.action_log_file = self.log_directory / "actions.jsonl"
        self.outcome_log_file = self.log_directory / "outcomes.jsonl"
        self.decision_log_file = self.log_directory / "decisions.jsonl"
        
        # In-memory buffers for performance
        self.incident_buffer: List[Dict] = []
        self.action_buffer: List[Dict] = []
        self.outcome_buffer: List[Dict] = []
        self.decision_buffer: List[Dict] = []
        
        # Buffer size limits
        self.buffer_limit = 100
        
    async def log_incident(self, incident_data: Dict[str, Any]):
        """Log incident data"""
        incident_log = {
            "timestamp": datetime.now().isoformat(),
            "log_type": "incident",
            "incident_id": incident_data.get("id"),
            "alert": incident_data.get("alert"),
            "severity": incident_data.get("severity"),
            "source": incident_data.get("source"),
            "metadata": incident_data.get("metadata", {}),
            "raw_data": incident_data
        }
        
        self.incident_buffer.append(incident_log)
        await self._flush_if_needed("incident")
        
        logger.info("Incident logged", incident_id=incident_data.get("id"))
    
    async def log_action(self, incident_id: str, action_data: Dict[str, Any]):
        """Log action execution"""
        action_log = {
            "timestamp": datetime.now().isoformat(),
            "log_type": "action",
            "incident_id": incident_id,
            "action_type": action_data.get("type", "automatic"),  # automatic, manual, human_approval
            "action": action_data.get("action"),
            "parameters": action_data.get("parameters", {}),
            "success": action_data.get("success", False),
            "execution_time": action_data.get("execution_time"),
            "error": action_data.get("error"),
            "human_input": action_data.get("human_input"),
            "risk_score": action_data.get("risk_score"),
            "raw_data": action_data
        }
        
        self.action_buffer.append(action_log)
        await self._flush_if_needed("action")
        
        logger.info("Action logged", incident_id=incident_id, action=action_data.get("action"))
    
    async def log_outcome(self, incident_id: str, outcome_data: Dict[str, Any]):
        """Log incident outcome"""
        outcome_log = {
            "timestamp": datetime.now().isoformat(),
            "log_type": "outcome",
            "incident_id": incident_id,
            "status": outcome_data.get("status"),  # resolved, failed, investigating
            "resolution_time": outcome_data.get("resolution_time"),
            "success": outcome_data.get("success", False),
            "cost_saved": outcome_data.get("cost_saved", 0.0),
            "ai_calls_saved": outcome_data.get("ai_calls_saved", 0),
            "knowledge_created": outcome_data.get("knowledge_created", False),
            "knowledge_used": outcome_data.get("knowledge_used", False),
            "lessons_learned": outcome_data.get("lessons_learned", []),
            "error_details": outcome_data.get("error_details"),
            "raw_data": outcome_data
        }
        
        self.outcome_buffer.append(outcome_log)
        await self._flush_if_needed("outcome")
        
        logger.info("Outcome logged", incident_id=incident_id, status=outcome_data.get("status"))
    
    async def log_decision(self, incident_id: str, decision_data: Dict[str, Any]):
        """Log decision making process"""
        decision_log = {
            "timestamp": datetime.now().isoformat(),
            "log_type": "decision",
            "incident_id": incident_id,
            "decision_type": decision_data.get("type"),  # ai_analysis, knowledge_match, human_intervention
            "decision": decision_data.get("decision"),
            "confidence": decision_data.get("confidence"),
            "risk_assessment": decision_data.get("risk_assessment"),
            "alternatives": decision_data.get("alternatives", []),
            "chosen_path": decision_data.get("chosen_path"),
            "human_required": decision_data.get("human_required", False),
            "human_decision": decision_data.get("human_decision"),
            "reasoning": decision_data.get("reasoning"),
            "raw_data": decision_data
        }
        
        self.decision_buffer.append(decision_log)
        await self._flush_if_needed("decision")
        
        logger.info("Decision logged", incident_id=incident_id, decision=decision_data.get("decision"))
    
    async def _flush_if_needed(self, log_type: str):
        """Flush buffers to disk if needed"""
        if log_type == "incident" and len(self.incident_buffer) >= self.buffer_limit:
            await self._flush_incidents()
        elif log_type == "action" and len(self.action_buffer) >= self.buffer_limit:
            await self._flush_actions()
        elif log_type == "outcome" and len(self.outcome_buffer) >= self.buffer_limit:
            await self._flush_outcomes()
        elif log_type == "decision" and len(self.decision_buffer) >= self.buffer_limit:
            await self._flush_decisions()
    
    async def _flush_incidents(self):
        """Flush incident buffer to file"""
        if not self.incident_buffer:
            return
        
        with open(self.incident_log_file, 'a') as f:
            for log in self.incident_buffer:
                f.write(json.dumps(log, default=str) + '\n')
        
        logger.info("Flushed incident logs", count=len(self.incident_buffer))
        self.incident_buffer.clear()
    
    async def _flush_actions(self):
        """Flush action buffer to file"""
        if not self.action_buffer:
            return
        
        with open(self.action_log_file, 'a') as f:
            for log in self.action_buffer:
                f.write(json.dumps(log, default=str) + '\n')
        
        logger.info("Flushed action logs", count=len(self.action_buffer))
        self.action_buffer.clear()
    
    async def _flush_outcomes(self):
        """Flush outcome buffer to file"""
        if not self.outcome_buffer:
            return
        
        with open(self.outcome_log_file, 'a') as f:
            for log in self.outcome_buffer:
                f.write(json.dumps(log, default=str) + '\n')
        
        logger.info("Flushed outcome logs", count=len(self.outcome_buffer))
        self.outcome_buffer.clear()
    
    async def _flush_decisions(self):
        """Flush decision buffer to file"""
        if not self.decision_buffer:
            return
        
        with open(self.decision_log_file, 'a') as f:
            for log in self.decision_buffer:
                f.write(json.dumps(log, default=str) + '\n')
        
        logger.info("Flushed decision logs", count=len(self.decision_buffer))
        self.decision_buffer.clear()
    
    async def flush_all(self):
        """Flush all buffers to disk"""
        await asyncio.gather(
            self._flush_incidents(),
            self._flush_actions(),
            self._flush_outcomes(),
            self._flush_decisions()
        )
    
    async def get_logs_for_incident(self, incident_id: str) -> Dict[str, List[Dict]]:
        """Get all logs for a specific incident"""
        logs = {
            "incidents": [],
            "actions": [],
            "outcomes": [],
            "decisions": []
        }
        
        # Read incident logs
        if self.incident_log_file.exists():
            with open(self.incident_log_file, 'r') as f:
                for line in f:
                    log = json.loads(line.strip())
                    if log.get("incident_id") == incident_id:
                        logs["incidents"].append(log)
        
        # Read action logs
        if self.action_log_file.exists():
            with open(self.action_log_file, 'r') as f:
                for line in f:
                    log = json.loads(line.strip())
                    if log.get("incident_id") == incident_id:
                        logs["actions"].append(log)
        
        # Read outcome logs
        if self.outcome_log_file.exists():
            with open(self.outcome_log_file, 'r') as f:
                for line in f:
                    log = json.loads(line.strip())
                    if log.get("incident_id") == incident_id:
                        logs["outcomes"].append(log)
        
        # Read decision logs
        if self.decision_log_file.exists():
            with open(self.decision_log_file, 'r') as f:
                for line in f:
                    log = json.loads(line.strip())
                    if log.get("incident_id") == incident_id:
                        logs["decisions"].append(log)
        
        return logs
    
    async def get_recent_logs(self, log_type: str, limit: int = 100) -> List[Dict]:
        """Get recent logs of a specific type"""
        logs = []
        log_file = None
        
        if log_type == "incident":
            log_file = self.incident_log_file
        elif log_type == "action":
            log_file = self.action_log_file
        elif log_type == "outcome":
            log_file = self.outcome_log_file
        elif log_type == "decision":
            log_file = self.decision_log_file
        
        if not log_file or not log_file.exists():
            return logs
        
        with open(log_file, 'r') as f:
            for line in f:
                logs.append(json.loads(line.strip()))
        
        # Return most recent logs
        logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return logs[:limit]
    
    async def get_log_statistics(self) -> Dict[str, Any]:
        """Get statistics about logged data"""
        stats = {
            "total_incidents": 0,
            "total_actions": 0,
            "total_outcomes": 0,
            "total_decisions": 0,
            "successful_resolutions": 0,
            "failed_resolutions": 0,
            "automatic_actions": 0,
            "manual_actions": 0,
            "knowledge_based_decisions": 0,
            "ai_based_decisions": 0,
            "total_cost_saved": 0.0,
            "total_ai_calls_saved": 0
        }
        
        # Count incidents
        if self.incident_log_file.exists():
            with open(self.incident_log_file, 'r') as f:
                for line in f:
                    stats["total_incidents"] += 1
        
        # Count actions
        if self.action_log_file.exists():
            with open(self.action_log_file, 'r') as f:
                for line in f:
                    log = json.loads(line.strip())
                    stats["total_actions"] += 1
                    if log.get("action_type") == "automatic":
                        stats["automatic_actions"] += 1
                    else:
                        stats["manual_actions"] += 1
        
        # Count outcomes
        if self.outcome_log_file.exists():
            with open(self.outcome_log_file, 'r') as f:
                for line in f:
                    log = json.loads(line.strip())
                    stats["total_outcomes"] += 1
                    if log.get("status") == "resolved":
                        stats["successful_resolutions"] += 1
                    else:
                        stats["failed_resolutions"] += 1
                    stats["total_cost_saved"] += log.get("cost_saved", 0)
                    stats["total_ai_calls_saved"] += log.get("ai_calls_saved", 0)
        
        # Count decisions
        if self.decision_log_file.exists():
            with open(self.decision_log_file, 'r') as f:
                for line in f:
                    log = json.loads(line.strip())
                    stats["total_decisions"] += 1
                    if log.get("decision_type") == "knowledge_match":
                        stats["knowledge_based_decisions"] += 1
                    elif log.get("decision_type") == "ai_analysis":
                        stats["ai_based_decisions"] += 1
        
        return stats

# Global logging system instance
logging_system = LoggingSystem()
