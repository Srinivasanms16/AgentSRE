#!/usr/bin/env python3
"""
Knowledge Extraction System
Processes logs to extract patterns and build knowledge base
"""
import json
import asyncio
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from collections import defaultdict, Counter
from pathlib import Path
from structlog import get_logger

from .logging_system import logging_system
from .models import Alert, Incident

logger = get_logger()

class KnowledgeExtractor:
    """Extracts knowledge from logs to build patterns"""
    
    def __init__(self, log_directory: str = "logs"):
        self.log_directory = Path(log_directory)
        
    async def extract_patterns_from_logs(self, days_back: int = 30) -> List[Dict[str, Any]]:
        """Extract patterns from recent logs"""
        logger.info("Extracting patterns from logs", days_back=days_back)
        
        # Get recent logs
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        incidents = await self._get_recent_incidents(cutoff_date)
        actions = await self._get_recent_actions(cutoff_date)
        outcomes = await self._get_recent_outcomes(cutoff_date)
        
        # Extract patterns
        patterns = []
        
        # Pattern 1: Successful action patterns
        successful_patterns = await self._extract_successful_action_patterns(incidents, actions, outcomes)
        patterns.extend(successful_patterns)
        
        # Pattern 2: Incident type patterns
        incident_patterns = await self._extract_incident_type_patterns(incidents, outcomes)
        patterns.extend(incident_patterns)
        
        # Pattern 3: Time-based patterns
        time_patterns = await self._extract_time_patterns(incidents, outcomes)
        patterns.extend(time_patterns)
        
        # Pattern 4: Service-specific patterns
        service_patterns = await self._extract_service_patterns(incidents, actions, outcomes)
        patterns.extend(service_patterns)
        
        logger.info("Pattern extraction completed", patterns_found=len(patterns))
        return patterns
    
    async def _get_recent_incidents(self, cutoff_date: datetime) -> List[Dict]:
        """Get recent incidents from logs"""
        incidents = []
        incident_log_file = self.log_directory / "incidents.jsonl"
        
        if not incident_log_file.exists():
            return incidents
        
        with open(incident_log_file, 'r') as f:
            for line in f:
                try:
                    log = json.loads(line.strip())
                    log_time = datetime.fromisoformat(log.get("timestamp", ""))
                    if log_time >= cutoff_date:
                        incidents.append(log)
                except Exception as e:
                    logger.warning("Failed to parse incident log", error=str(e))
        
        return incidents
    
    async def _get_recent_actions(self, cutoff_date: datetime) -> List[Dict]:
        """Get recent actions from logs"""
        actions = []
        action_log_file = self.log_directory / "actions.jsonl"
        
        if not action_log_file.exists():
            return actions
        
        with open(action_log_file, 'r') as f:
            for line in f:
                try:
                    log = json.loads(line.strip())
                    log_time = datetime.fromisoformat(log.get("timestamp", ""))
                    if log_time >= cutoff_date:
                        actions.append(log)
                except Exception as e:
                    logger.warning("Failed to parse action log", error=str(e))
        
        return actions
    
    async def _get_recent_outcomes(self, cutoff_date: datetime) -> List[Dict]:
        """Get recent outcomes from logs"""
        outcomes = []
        outcome_log_file = self.log_directory / "outcomes.jsonl"
        
        if not outcome_log_file.exists():
            return outcomes
        
        with open(outcome_log_file, 'r') as f:
            for line in f:
                try:
                    log = json.loads(line.strip())
                    log_time = datetime.fromisoformat(log.get("timestamp", ""))
                    if log_time >= cutoff_date:
                        outcomes.append(log)
                except Exception as e:
                    logger.warning("Failed to parse outcome log", error=str(e))
        
        return outcomes
    
    async def _extract_successful_action_patterns(self, incidents: List[Dict], actions: List[Dict], outcomes: List[Dict]) -> List[Dict[str, Any]]:
        """Extract patterns from successful actions"""
        patterns = []
        
        # Group successful outcomes by incident
        successful_incidents = {}
        for outcome in outcomes:
            if outcome.get("status") == "resolved" and outcome.get("success", False):
                incident_id = outcome.get("incident_id")
                successful_incidents[incident_id] = outcome
        
        # Find action sequences for successful incidents
        action_sequences = defaultdict(list)
        for action in actions:
            incident_id = action.get("incident_id")
            if incident_id in successful_incidents:
                action_sequences[incident_id].append(action)
        
        # Extract patterns from action sequences
        sequence_patterns = defaultdict(int)
        for incident_id, action_sequence in action_sequences.items():
            # Create action sequence signature
            sequence = []
            for action in sorted(action_sequence, key=lambda x: x.get("timestamp", "")):
                action_name = action.get("action", "unknown")
                sequence.append(action_name)
            
            if len(sequence) > 0:
                sequence_key = " → ".join(sequence)
                sequence_patterns[sequence_key] += 1
        
        # Create pattern objects
        for sequence, count in sequence_patterns.items():
            if count >= 2:  # Only consider patterns that appear at least twice
                pattern = {
                    "pattern_type": "action_sequence",
                    "pattern": sequence,
                    "occurrences": count,
                    "success_rate": 1.0,  # All are successful by definition
                    "confidence": min(count / 10, 1.0),  # Confidence based on frequency
                    "extracted_at": datetime.now().isoformat(),
                    "source": "successful_actions"
                }
                patterns.append(pattern)
        
        return patterns
    
    async def _extract_incident_type_patterns(self, incidents: List[Dict], outcomes: List[Dict]) -> List[Dict[str, Any]]:
        """Extract patterns based on incident types"""
        patterns = []
        
        # Group incidents by keywords and severity
        incident_groups = defaultdict(list)
        
        for incident in incidents:
            alert = incident.get("alert", {})
            message = alert.get("message", "").lower()
            severity = incident.get("severity", "")
            
            # Extract keywords
            keywords = self._extract_keywords(message)
            incident_type = self._classify_incident_type(keywords)
            
            group_key = f"{incident_type}_{severity}"
            incident_groups[group_key].append(incident)
        
        # Analyze each group
        for group_key, group_incidents in incident_groups.items():
            if len(group_incidents) >= 2:  # Only consider groups with multiple incidents
                incident_type, severity = group_key.split("_", 1)
                
                # Calculate success rate for this type
                incident_ids = [inc.get("incident_id") for inc in group_incidents]
                successful_count = 0
                
                for outcome in outcomes:
                    if outcome.get("incident_id") in incident_ids and outcome.get("status") == "resolved":
                        successful_count += 1
                
                success_rate = successful_count / len(incident_ids) if incident_ids else 0
                
                # Extract common keywords
                all_keywords = []
                for incident in group_incidents:
                    alert = incident.get("alert", {})
                    message = alert.get("message", "").lower()
                    keywords = self._extract_keywords(message)
                    all_keywords.extend(keywords)
                
                keyword_counts = Counter(all_keywords)
                common_keywords = [kw for kw, count in keyword_counts.most_common(5)]
                
                pattern = {
                    "pattern_type": "incident_type",
                    "incident_type": incident_type,
                    "severity": severity,
                    "occurrences": len(group_incidents),
                    "success_rate": success_rate,
                    "common_keywords": common_keywords,
                    "confidence": min(len(group_incidents) / 5, 1.0),
                    "extracted_at": datetime.now().isoformat(),
                    "source": "incident_classification"
                }
                patterns.append(pattern)
        
        return patterns
    
    async def _extract_time_patterns(self, incidents: List[Dict], outcomes: List[Dict]) -> List[Dict[str, Any]]:
        """Extract time-based patterns"""
        patterns = []
        
        # Group incidents by hour of day
        hour_groups = defaultdict(list)
        
        for incident in incidents:
            timestamp = incident.get("timestamp", "")
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp)
                    hour = dt.hour
                    hour_groups[hour].append(incident)
                except:
                    continue
        
        # Analyze time patterns
        for hour, hour_incidents in hour_groups.items():
            if len(hour_incidents) >= 3:  # Only consider significant patterns
                # Calculate resolution rate for this hour
                incident_ids = [inc.get("incident_id") for inc in hour_incidents]
                resolved_count = 0
                
                for outcome in outcomes:
                    if outcome.get("incident_id") in incident_ids and outcome.get("status") == "resolved":
                        resolved_count += 1
                
                resolution_rate = resolved_count / len(incident_ids) if incident_ids else 0
                
                pattern = {
                    "pattern_type": "time_based",
                    "hour_of_day": hour,
                    "occurrences": len(hour_incidents),
                    "resolution_rate": resolution_rate,
                    "confidence": min(len(hour_incidents) / 10, 1.0),
                    "extracted_at": datetime.now().isoformat(),
                    "source": "time_analysis"
                }
                patterns.append(pattern)
        
        return patterns
    
    async def _extract_service_patterns(self, incidents: List[Dict], actions: List[Dict], outcomes: List[Dict]) -> List[Dict[str, Any]]:
        """Extract service-specific patterns"""
        patterns = []
        
        # Group incidents by service
        service_groups = defaultdict(list)
        
        for incident in incidents:
            metadata = incident.get("metadata", {})
            service = metadata.get("service", "unknown")
            service_groups[service].append(incident)
        
        # Analyze each service
        for service, service_incidents in service_groups.items():
            if len(service_incidents) >= 2 and service != "unknown":
                # Find common actions for this service
                service_incident_ids = [inc.get("incident_id") for inc in service_incidents]
                service_actions = []
                
                for action in actions:
                    if action.get("incident_id") in service_incident_ids:
                        service_actions.append(action)
                
                # Count action types
                action_counts = Counter()
                successful_actions = Counter()
                
                for action in service_actions:
                    action_name = action.get("action", "unknown")
                    action_counts[action_name] += 1
                    if action.get("success", False):
                        successful_actions[action_name] += 1
                
                # Find most successful actions
                best_actions = []
                for action_name, count in action_counts.most_common(5):
                    success_count = successful_actions.get(action_name, 0)
                    success_rate = success_count / count if count > 0 else 0
                    
                    if success_rate > 0.7:  # Only consider actions with >70% success rate
                        best_actions.append({
                            "action": action_name,
                            "success_rate": success_rate,
                            "usage_count": count
                        })
                
                if best_actions:
                    pattern = {
                        "pattern_type": "service_specific",
                        "service": service,
                        "occurrences": len(service_incidents),
                        "best_actions": best_actions,
                        "confidence": min(len(service_incidents) / 5, 1.0),
                        "extracted_at": datetime.now().isoformat(),
                        "source": "service_analysis"
                    }
                    patterns.append(pattern)
        
        return patterns
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from text"""
        # Common words to ignore
        stop_words = {'the', 'is', 'at', 'which', 'on', 'and', 'a', 'an', 'as', 'are', 'was', 'were', 
                     'been', 'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 
                     'should', 'may', 'might', 'must', 'can', 'to', 'of', 'in', 'for', 'with', 'by', 
                     'from', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 
                     'between', 'among', 'under', 'over', 'up', 'down', 'out', 'off', 'again', 'further'}
        
        # Extract words and numbers
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out stop words and short words
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        return keywords
    
    def _classify_incident_type(self, keywords: List[str]) -> str:
        """Classify incident type based on keywords"""
        # Define incident type patterns
        type_patterns = {
            "cpu": ["cpu", "processor", "load", "usage"],
            "memory": ["memory", "ram", "oom", "out of memory"],
            "disk": ["disk", "storage", "space", "filesystem"],
            "network": ["network", "connection", "timeout", "latency"],
            "database": ["database", "db", "sql", "connection pool", "query"],
            "service": ["service", "application", "api", "endpoint"],
            "security": ["security", "auth", "unauthorized", "breach"],
            "performance": ["slow", "performance", "response time", "latency"]
        }
        
        # Count matches for each type
        type_scores = {}
        for incident_type, type_keywords in type_patterns.items():
            score = sum(1 for keyword in keywords if keyword in type_keywords)
            if score > 0:
                type_scores[incident_type] = score
        
        # Return the type with highest score
        if type_scores:
            return max(type_scores, key=type_scores.get)
        
        return "general"
    
    async def extract_incident_timeline(self, incident_id: str) -> Dict[str, Any]:
        """Extract complete timeline for an incident"""
        logs = await logging_system.get_logs_for_incident(incident_id)
        
        timeline = {
            "incident_id": incident_id,
            "events": [],
            "total_duration": 0,
            "actions_taken": 0,
            "human_interventions": 0
        }
        
        # Combine all logs and sort by timestamp
        all_events = []
        
        for incident_log in logs.get("incidents", []):
            all_events.append({
                "timestamp": incident_log.get("timestamp"),
                "type": "incident",
                "data": incident_log
            })
        
        for action_log in logs.get("actions", []):
            all_events.append({
                "timestamp": action_log.get("timestamp"),
                "type": "action",
                "data": action_log
            })
        
        for decision_log in logs.get("decisions", []):
            all_events.append({
                "timestamp": decision_log.get("timestamp"),
                "type": "decision",
                "data": decision_log
            })
        
        for outcome_log in logs.get("outcomes", []):
            all_events.append({
                "timestamp": outcome_log.get("timestamp"),
                "type": "outcome",
                "data": outcome_log
            })
        
        # Sort events by timestamp
        all_events.sort(key=lambda x: x.get("timestamp", ""))
        
        # Calculate metrics
        timeline["events"] = all_events
        
        if all_events:
            start_time = datetime.fromisoformat(all_events[0].get("timestamp"))
            end_time = datetime.fromisoformat(all_events[-1].get("timestamp"))
            timeline["total_duration"] = (end_time - start_time).total_seconds()
            
            for event in all_events:
                if event["type"] == "action":
                    timeline["actions_taken"] += 1
                    if event["data"].get("action_type") in ["manual", "human_approval"]:
                        timeline["human_interventions"] += 1
        
        return timeline

# Global knowledge extractor instance
knowledge_extractor = KnowledgeExtractor()
