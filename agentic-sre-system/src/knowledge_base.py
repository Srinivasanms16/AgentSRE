import json
import asyncio
import re
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from structlog import get_logger
from .models import Alert, Incident

logger = get_logger()

class KnowledgeBaseClient:
    def __init__(self, storage_path: str = "knowledge_base.json"):
        self.storage_path = storage_path
        self.knowledge_base = self._load_knowledge_base()

    def _load_knowledge_base(self) -> Dict[str, Any]:
        """Load knowledge base from storage"""
        try:
            with open(self.storage_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                "incidents": [],
                "solutions": {},
                "patterns": {},
                "solution_effectiveness": {},
                "incident_clusters": {},
                "learning_metrics": {
                    "total_incidents_processed": 0,
                    "successful_automations": 0,
                    "ai_analyses_avoided": 0,
                    "avg_resolution_time": 0,
                    "knowledge_base_hits": 0
                },
                "last_updated": datetime.now().isoformat()
            }

    def _save_knowledge_base(self):
        """Save knowledge base to storage"""
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.knowledge_base, f, indent=2, default=str)
        except Exception as e:
            logger.error("Failed to save knowledge base", error=str(e))

    async def search_similar_incidents(self, alert: Alert, threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Search for similar incidents in the knowledge base with enhanced matching"""
        similar_incidents = []
        
        for incident in self.knowledge_base.get("incidents", []):
            similarity_score = await self._calculate_enhanced_similarity(alert, incident["alert"])
            
            if similarity_score >= threshold:
                solution = self.knowledge_base.get("solutions", {}).get(incident["id"], {})
                effectiveness = self.knowledge_base.get("solution_effectiveness", {}).get(incident["id"], {}).get("success_rate", 0.0)
                
                similar_incidents.append({
                    "incident": incident,
                    "similarity": similarity_score,
                    "solution": solution,
                    "effectiveness": effectiveness,
                    "confidence": incident.get("confidence", 0.0),
                    "resolution_time": self._calculate_resolution_time(incident)
                })
        
        # Sort by similarity and effectiveness (highest first)
        similar_incidents.sort(key=lambda x: (x["similarity"] * x["effectiveness"]), reverse=True)
        
        # Update learning metrics
        if similar_incidents:
            self.knowledge_base["learning_metrics"]["knowledge_base_hits"] += 1
            self._save_knowledge_base()
        
        return similar_incidents

    async def _calculate_enhanced_similarity(self, current_alert: Alert, stored_alert: Dict[str, Any]) -> float:
        """Calculate enhanced similarity between current alert and stored alert"""
        score = 0.0
        
        # 1. Message similarity with keyword extraction (40% weight)
        message_similarity = self._calculate_message_similarity(current_alert.message, stored_alert["message"])
        score += message_similarity * 0.4
        
        # 2. Source matching (15% weight)
        if current_alert.source == stored_alert["source"]:
            score += 0.15
        
        # 3. Severity matching (15% weight)
        if current_alert.severity == stored_alert["severity"]:
            score += 0.15
        
        # 4. Service/metadata matching (20% weight)
        current_service = current_alert.metadata.get("service", "")
        stored_service = stored_alert.get("metadata", {}).get("service", "")
        if current_service and stored_service and current_service == stored_service:
            score += 0.2
        
        # 5. Metrics similarity (10% weight)
        metrics_similarity = self._calculate_metrics_similarity(current_alert.metrics, stored_alert.get("metrics", {}))
        score += metrics_similarity * 0.1
        
        return min(score, 1.0)

    def _calculate_message_similarity(self, message1: str, message2: str) -> float:
        """Calculate message similarity using keyword extraction and patterns"""
        # Extract meaningful keywords (remove common words)
        keywords1 = self._extract_keywords(message1.lower())
        keywords2 = self._extract_keywords(message2.lower())
        
        if not keywords1 or not keywords2:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = set(keywords1).intersection(set(keywords2))
        union = set(keywords1).union(set(keywords2))
        
        if not union:
            return 0.0
        
        return len(intersection) / len(union)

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

    def _calculate_metrics_similarity(self, metrics1: Dict[str, float], metrics2: Dict[str, float]) -> float:
        """Calculate similarity between metrics"""
        if not metrics1 or not metrics2:
            return 0.0
        
        common_metrics = set(metrics1.keys()).intersection(set(metrics2.keys()))
        if not common_metrics:
            return 0.0
        
        similarities = []
        for metric in common_metrics:
            val1, val2 = metrics1[metric], metrics2[metric]
            if val1 == val2:
                similarities.append(1.0)
            else:
                # Normalize difference (0-1 scale)
                max_val = max(abs(val1), abs(val2))
                if max_val > 0:
                    diff = abs(val1 - val2) / max_val
                    similarities.append(1.0 - diff)
        
        return sum(similarities) / len(similarities) if similarities else 0.0

    def _calculate_resolution_time(self, incident: Dict[str, Any]) -> float:
        """Calculate resolution time in minutes"""
        if incident.get("resolved_at") and incident.get("created_at"):
            try:
                created = datetime.fromisoformat(incident["created_at"])
                resolved = datetime.fromisoformat(incident["resolved_at"])
                return (resolved - created).total_seconds() / 60  # Convert to minutes
            except:
                return 0.0
        return 0.0

    async def get_solution_for_incident(self, incident_id: str) -> Optional[Dict[str, Any]]:
        """Get solution for a specific incident from knowledge base"""
        return self.knowledge_base.get("solutions", {}).get(incident_id)

    async def add_incident_solution(self, incident: Incident, solution: Dict[str, Any]):
        """Add a new incident and its solution to the knowledge base with enhanced learning"""
        # Update learning metrics
        self.knowledge_base["learning_metrics"]["total_incidents_processed"] += 1
        
        incident_data = {
            "id": incident.id,
            "alert": {
                "id": incident.alert.id,
                "source": incident.alert.source,
                "severity": incident.alert.severity,
                "message": incident.alert.message,
                "timestamp": incident.alert.timestamp.isoformat(),
                "metadata": incident.alert.metadata,
                "metrics": incident.alert.metrics,
                "logs": incident.alert.logs
            },
            "root_cause": incident.root_cause,
            "confidence": incident.confidence,
            "risk_score": incident.risk_score,
            "status": incident.status,
            "created_at": incident.created_at.isoformat(),
            "resolved_at": datetime.now().isoformat() if incident.status == "resolved" else None,
            "extracted_keywords": self._extract_keywords(incident.alert.message),
            "incident_type": self._classify_incident_type(incident.alert.message),
            "complexity_score": self._calculate_complexity_score(incident)
        }
        
        # Add to incidents list
        self.knowledge_base["incidents"].append(incident_data)
        
        # Calculate solution effectiveness
        effectiveness = self._calculate_solution_effectiveness(incident, solution)
        
        # Add solution with enhanced tracking
        self.knowledge_base["solutions"][incident.id] = {
            "recommended_actions": incident.recommended_actions,
            "executed_actions": incident.executed_actions,
            "successful_actions": self._identify_successful_actions(incident.executed_actions),
            "solution_summary": solution.get("summary", ""),
            "effectiveness": effectiveness,
            "success_rate": effectiveness["success_rate"],
            "lessons_learned": solution.get("lessons_learned", []),
            "tags": solution.get("tags", []),
            "automation_level": self._calculate_automation_level(incident),
            "resolution_time_minutes": self._calculate_resolution_time(incident_data),
            "cost_savings": self._estimate_cost_savings(incident, effectiveness),
            "reusable_patterns": self._extract_reusable_patterns(incident, solution)
        }
        
        # Track solution effectiveness over time
        if incident.id not in self.knowledge_base.get("solution_effectiveness", {}):
            self.knowledge_base["solution_effectiveness"][incident.id] = {}
        
        self.knowledge_base["solution_effectiveness"][incident.id] = {
            "success_rate": effectiveness["success_rate"],
            "confidence_score": effectiveness["confidence_score"],
            "resolution_time": effectiveness["resolution_time"],
            "user_satisfaction": effectiveness.get("user_satisfaction", 0.0),
            "last_used": datetime.now().isoformat(),
            "usage_count": 0,
            "success_count": 0
        }
        
        # Update advanced patterns
        await self._update_advanced_patterns(incident, solution)
        
        # Update incident clusters
        await self._update_incident_clusters(incident)
        
        # Update learning metrics
        if incident.status == "resolved":
            self.knowledge_base["learning_metrics"]["successful_automations"] += 1
            if effectiveness["success_rate"] > 0.8:
                self.knowledge_base["learning_metrics"]["ai_analyses_avoided"] += 1
        
        # Update average resolution time
        await self._update_average_resolution_time(incident_data)
        
        # Save to storage
        self.knowledge_base["last_updated"] = datetime.now().isoformat()
        self._save_knowledge_base()
        
        logger.info("Added incident to knowledge base with enhanced learning", 
                   incident_id=incident.id, 
                   effectiveness=effectiveness["success_rate"],
                   incident_type=incident_data["incident_type"])

    def _calculate_solution_effectiveness(self, incident: Incident, solution: Dict[str, Any]) -> Dict[str, float]:
        """Calculate comprehensive solution effectiveness"""
        effectiveness = {
            "success_rate": 0.0,
            "confidence_score": incident.confidence,
            "resolution_time": 0.0,
            "action_success_rate": 0.0,
            "risk_mitigation": 0.0
        }
        
        # Success rate based on incident status
        if incident.status == "resolved":
            effectiveness["success_rate"] = 1.0
        elif incident.status == "investigating":
            effectiveness["success_rate"] = 0.5
        else:
            effectiveness["success_rate"] = 0.0
        
        # Action success rate
        if incident.executed_actions:
            successful = len(self._identify_successful_actions(incident.executed_actions))
            effectiveness["action_success_rate"] = successful / len(incident.executed_actions)
        
        # Risk mitigation (lower risk score = better mitigation)
        if incident.risk_score is not None:
            effectiveness["risk_mitigation"] = max(0.0, 1.0 - incident.risk_score)
        
        return effectiveness

    def _identify_successful_actions(self, executed_actions: List[str]) -> List[str]:
        """Identify successful actions from executed actions"""
        successful = []
        success_indicators = ["✓", "success", "completed", "resolved", "fixed", "restored"]
        
        for action in executed_actions:
            action_lower = action.lower()
            if any(indicator in action_lower for indicator in success_indicators):
                successful.append(action)
        
        return successful

    def _classify_incident_type(self, message: str) -> str:
        """Classify incident type based on message content"""
        message_lower = message.lower()
        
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
        for incident_type, keywords in type_patterns.items():
            score = sum(1 for keyword in keywords if keyword in message_lower)
            if score > 0:
                type_scores[incident_type] = score
        
        # Return the type with highest score
        if type_scores:
            return max(type_scores, key=type_scores.get)
        
        return "general"

    def _calculate_complexity_score(self, incident: Incident) -> float:
        """Calculate incident complexity score (0-1)"""
        complexity = 0.0
        
        # Base complexity from severity
        severity_weights = {"low": 0.2, "medium": 0.4, "high": 0.6, "critical": 0.8}
        complexity += severity_weights.get(incident.alert.severity.lower(), 0.3)
        
        # Complexity from number of metrics
        if incident.alert.metrics:
            complexity += min(len(incident.alert.metrics) * 0.1, 0.2)
        
        # Complexity from number of logs
        if incident.alert.logs:
            complexity += min(len(incident.alert.logs) * 0.05, 0.2)
        
        # Complexity from risk score
        if incident.risk_score:
            complexity += incident.risk_score * 0.2
        
        return min(complexity, 1.0)

    def _calculate_automation_level(self, incident: Incident) -> str:
        """Calculate automation level of the incident response"""
        if not incident.executed_actions:
            return "manual"
        
        successful_auto = len([a for a in incident.executed_actions if "auto" in a.lower() or "script" in a.lower()])
        total_actions = len(incident.executed_actions)
        
        if successful_auto / total_actions >= 0.8:
            return "fully_automated"
        elif successful_auto / total_actions >= 0.4:
            return "partially_automated"
        else:
            return "mostly_manual"

    def _estimate_cost_savings(self, incident: Incident, effectiveness: Dict[str, Any]) -> Dict[str, float]:
        """Estimate cost savings from automated resolution"""
        # Base cost assumptions (in minutes/hours)
        manual_resolution_time = 60  # 1 hour average manual resolution
        automated_resolution_time = effectiveness.get("resolution_time", 5)
        
        time_saved = manual_resolution_time - automated_resolution_time
        engineer_cost_per_minute = 2.0  # $120/hour
        
        return {
            "time_saved_minutes": max(0, time_saved),
            "cost_saved_usd": max(0, time_saved * engineer_cost_per_minute),
            "ai_calls_saved": 1 if effectiveness["success_rate"] > 0.8 else 0
        }

    def _extract_reusable_patterns(self, incident: Incident, solution: Dict[str, Any]) -> List[str]:
        """Extract reusable patterns from incident and solution"""
        patterns = []
        
        # Extract from root cause
        if incident.root_cause:
            patterns.append(f"root_cause: {incident.root_cause}")
        
        # Extract from successful actions
        successful_actions = self._identify_successful_actions(incident.executed_actions)
        for action in successful_actions:
            # Generalize action patterns
            action_pattern = re.sub(r'\b\d+\b', 'N', action)  # Replace numbers with N
            action_pattern = re.sub(r'\b\w+-\w+\b', 'SERVICE', action_pattern)  # Replace service names
            patterns.append(f"action: {action_pattern}")
        
        # Extract from solution summary
        if solution.get("summary"):
            summary_keywords = self._extract_keywords(solution["summary"])
            if summary_keywords:
                patterns.append(f"solution_keywords: {' '.join(summary_keywords[:5])}")
        
        return patterns

    async def _update_advanced_patterns(self, incident: Incident, solution: Dict[str, Any]):
        """Update advanced pattern recognition based on new incident"""
        # Extract keywords from alert message
        keywords = self._extract_keywords(incident.alert.message)
        incident_type = self._classify_incident_type(incident.alert.message)
        
        for keyword in keywords:
            if keyword not in self.knowledge_base["patterns"]:
                self.knowledge_base["patterns"][keyword] = {
                    "count": 0,
                    "incidents": [],
                    "solutions": [],
                    "success_rate": 0.0,
                    "avg_resolution_time": 0.0,
                    "incident_types": {},
                    "contexts": []
                }
            
            pattern = self.knowledge_base["patterns"][keyword]
            pattern["count"] += 1
            pattern["incidents"].append(incident.id)
            
            # Handle incident types counting
            if incident_type not in pattern["incident_types"]:
                pattern["incident_types"][incident_type] = 0
            pattern["incident_types"][incident_type] += 1
            
            # Add context (service, source)
            context = {
                "service": incident.alert.metadata.get("service", ""),
                "source": incident.alert.source,
                "severity": incident.alert.severity
            }
            pattern["contexts"].append(context)
            
            # Add solution info
            success = incident.status == "resolved"
            pattern["solutions"].append({
                "incident_id": incident.id,
                "solution": solution.get("summary", ""),
                "success": success,
                "resolution_time": self._calculate_resolution_time({
                    "created_at": incident.created_at.isoformat(),
                    "resolved_at": datetime.now().isoformat() if incident.status == "resolved" else None
                })
            })
            
            # Update success rate
            successful = len([s for s in pattern["solutions"] if s["success"]])
            pattern["success_rate"] = successful / len(pattern["solutions"])
            
            # Update average resolution time
            resolution_times = [s["resolution_time"] for s in pattern["solutions"] if s["resolution_time"] > 0]
            if resolution_times:
                pattern["avg_resolution_time"] = sum(resolution_times) / len(resolution_times)

    async def _update_incident_clusters(self, incident: Incident):
        """Update incident clustering for pattern recognition"""
        # Create cluster key based on incident characteristics
        cluster_key = self._generate_cluster_key(incident)
        
        if cluster_key not in self.knowledge_base["incident_clusters"]:
            self.knowledge_base["incident_clusters"][cluster_key] = {
                "incidents": [],
                "common_patterns": [],
                "best_solutions": [],
                "success_rate": 0.0,
                "avg_resolution_time": 0.0,
                "last_updated": datetime.now().isoformat()
            }
        
        cluster = self.knowledge_base["incident_clusters"][cluster_key]
        cluster["incidents"].append(incident.id)
        cluster["last_updated"] = datetime.now().isoformat()
        
        # Update cluster success rate
        resolved_count = len([
            inc_id for inc_id in cluster["incidents"]
            if any(inc["id"] == inc_id and inc.get("status") == "resolved" 
                  for inc in self.knowledge_base["incidents"])
        ])
        cluster["success_rate"] = resolved_count / len(cluster["incidents"])

    def _generate_cluster_key(self, incident: Incident) -> str:
        """Generate cluster key for incident grouping"""
        # Key components: type + service + severity
        incident_type = self._classify_incident_type(incident.alert.message)
        service = incident.alert.metadata.get("service", "unknown")
        severity = incident.alert.severity
        
        return f"{incident_type}_{service}_{severity}"

    async def _update_average_resolution_time(self, incident_data: Dict[str, Any]):
        """Update average resolution time metric"""
        resolved_incidents = [
            inc for inc in self.knowledge_base["incidents"]
            if inc.get("status") == "resolved" and inc.get("resolved_at")
        ]
        
        if resolved_incidents:
            resolution_times = [
                self._calculate_resolution_time(inc) for inc in resolved_incidents
            ]
            resolution_times = [rt for rt in resolution_times if rt > 0]
            
            if resolution_times:
                avg_time = sum(resolution_times) / len(resolution_times)
                self.knowledge_base["learning_metrics"]["avg_resolution_time"] = avg_time

    async def get_learning_insights(self) -> Dict[str, Any]:
        """Get comprehensive learning insights and recommendations"""
        insights = {
            "learning_metrics": self.knowledge_base.get("learning_metrics", {}),
            "top_patterns": self._get_top_patterns(),
            "incident_type_distribution": self._get_incident_type_distribution(),
            "automation_trends": self._get_automation_trends(),
            "recommendations": self._generate_learning_recommendations(),
            "cost_savings": self._calculate_total_cost_savings(),
            "knowledge_base_health": self._assess_knowledge_base_health()
        }
        
        return insights

    def _get_top_patterns(self) -> List[Dict[str, Any]]:
        """Get top performing patterns"""
        patterns = self.knowledge_base.get("patterns", {})
        
        top_patterns = []
        for keyword, data in patterns.items():
            if data["count"] >= 2:  # At least 2 occurrences
                top_patterns.append({
                    "keyword": keyword,
                    "frequency": data["count"],
                    "success_rate": data["success_rate"],
                    "avg_resolution_time": data["avg_resolution_time"],
                    "incident_types": dict(sorted(data["incident_types"].items(), key=lambda x: x[1], reverse=True)[:3])
                })
        
        # Sort by frequency and success rate
        top_patterns.sort(key=lambda x: (x["frequency"] * x["success_rate"]), reverse=True)
        return top_patterns[:10]  # Top 10 patterns

    def _get_incident_type_distribution(self) -> Dict[str, int]:
        """Get distribution of incident types"""
        type_counts = Counter()
        
        for incident in self.knowledge_base.get("incidents", []):
            incident_type = incident.get("incident_type", "general")
            type_counts[incident_type] += 1
        
        return dict(type_counts)

    def _get_automation_trends(self) -> Dict[str, Any]:
        """Analyze automation trends"""
        automation_levels = Counter()
        
        for solution in self.knowledge_base.get("solutions", {}).values():
            level = solution.get("automation_level", "manual")
            automation_levels[level] += 1
        
        total = sum(automation_levels.values())
        if total == 0:
            return {"fully_automated": 0, "partially_automated": 0, "mostly_manual": 0}
        
        return {
            level: count / total for level, count in automation_levels.items()
        }

    def _generate_learning_recommendations(self) -> List[str]:
        """Generate learning recommendations based on knowledge base analysis"""
        recommendations = []
        
        metrics = self.knowledge_base.get("learning_metrics", {})
        incidents = self.knowledge_base.get("incidents", [])
        
        # Low automation rate
        if metrics.get("successful_automations", 0) / max(metrics.get("total_incidents_processed", 1), 1) < 0.5:
            recommendations.append("Consider automating more common incident types")
        
        # Low knowledge base hit rate
        if metrics.get("knowledge_base_hits", 0) / max(metrics.get("total_incidents_processed", 1), 1) < 0.3:
            recommendations.append("Improve incident classification for better knowledge base matching")
        
        # High resolution time
        if metrics.get("avg_resolution_time", 0) > 30:
            recommendations.append("Focus on reducing resolution time for common incidents")
        
        # Low success rate patterns
        low_success_patterns = [
            k for k, v in self.knowledge_base.get("patterns", {}).items()
            if v["success_rate"] < 0.5 and v["count"] >= 3
        ]
        if low_success_patterns:
            recommendations.append(f"Review solutions for patterns: {', '.join(low_success_patterns[:3])}")
        
        return recommendations

    def _calculate_total_cost_savings(self) -> Dict[str, float]:
        """Calculate total cost savings from knowledge base"""
        total_savings = {
            "time_saved_minutes": 0,
            "cost_saved_usd": 0,
            "ai_calls_saved": 0
        }
        
        for solution in self.knowledge_base.get("solutions", {}).values():
            cost_savings = solution.get("cost_savings", {})
            total_savings["time_saved_minutes"] += cost_savings.get("time_saved_minutes", 0)
            total_savings["cost_saved_usd"] += cost_savings.get("cost_saved_usd", 0)
            total_savings["ai_calls_saved"] += cost_savings.get("ai_calls_saved", 0)
        
        return total_savings

    def _assess_knowledge_base_health(self) -> Dict[str, Any]:
        """Assess overall knowledge base health"""
        incidents = self.knowledge_base.get("incidents", [])
        solutions = self.knowledge_base.get("solutions", {})
        patterns = self.knowledge_base.get("patterns", {})
        
        total_incidents = len(incidents)
        resolved_incidents = len([i for i in incidents if i.get("status") == "resolved"])
        
        health_score = 0.0
        
        # Resolution rate (40% weight)
        if total_incidents > 0:
            resolution_rate = resolved_incidents / total_incidents
            health_score += resolution_rate * 0.4
        
        # Solution coverage (30% weight)
        if total_incidents > 0:
            solution_coverage = len(solutions) / total_incidents
            health_score += solution_coverage * 0.3
        
        # Pattern diversity (20% weight)
        if len(patterns) > 0:
            pattern_score = min(len(patterns) / 50, 1.0)  # Max 50 patterns for full score
            health_score += pattern_score * 0.2
        
        # Learning activity (10% weight)
        metrics = self.knowledge_base.get("learning_metrics", {})
        if metrics.get("total_incidents_processed", 0) > 10:
            health_score += 0.1
        
        return {
            "health_score": min(health_score, 1.0),
            "total_incidents": total_incidents,
            "resolved_incidents": resolved_incidents,
            "resolution_rate": resolved_incidents / max(total_incidents, 1),
            "solution_coverage": len(solutions) / max(total_incidents, 1),
            "pattern_count": len(patterns),
            "health_status": "excellent" if health_score > 0.8 else "good" if health_score > 0.6 else "needs_improvement"
        }

    async def get_statistics(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        incidents = self.knowledge_base.get("incidents", [])
        solutions = self.knowledge_base.get("solutions", {})
        
        total_incidents = len(incidents)
        resolved_incidents = len([i for i in incidents if i.get("status") == "resolved"])
        
        return {
            "total_incidents": total_incidents,
            "resolved_incidents": resolved_incidents,
            "resolution_rate": resolved_incidents / total_incidents if total_incidents > 0 else 0,
            "total_patterns": len(self.knowledge_base.get("patterns", {})),
            "last_updated": self.knowledge_base.get("last_updated")
        }
