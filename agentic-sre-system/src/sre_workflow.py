import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from structlog import get_logger

from .models import Alert, Incident, SREState, IncidentStatus, AlertSeverity
from .mcp_openai_client import MCPOpenAIClient
from .openai_client import OpenAIClient
from .knowledge_base import KnowledgeBaseClient
from .team_broadcast import TeamBroadcastClient
from .logging_system import logging_system

logger = get_logger()

class SREWorkflow:
    def __init__(self, mcp_openai_client: MCPOpenAIClient, openai_client: OpenAIClient, 
                 knowledge_base: KnowledgeBaseClient = None, team_broadcast: TeamBroadcastClient = None,
                 max_risk_threshold: float = 0.8):
        self.mcp_client = mcp_openai_client
        self.openai_client = openai_client
        self.knowledge_base = knowledge_base or KnowledgeBaseClient()
        self.team_broadcast = team_broadcast or TeamBroadcastClient()
        self.max_risk_threshold = max_risk_threshold
        self.logging_system = logging_system
        
        # Initialize memory first
        self.memory = MemorySaver()
        
        # Build the workflow graph
        self.workflow = self._build_workflow()
        
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for incident response"""
        workflow = StateGraph(SREState)
        
        # Add nodes
        workflow.add_node("analyze_alert", self._analyze_alert)
        workflow.add_node("check_knowledge_base", self._check_knowledge_base)
        workflow.add_node("gather_context", self._gather_context)
        workflow.add_node("assess_situation", self._assess_situation)
        workflow.add_node("recommend_actions", self._recommend_actions)
        workflow.add_node("assess_risks", self._assess_risks)
        workflow.add_node("execute_actions", self._execute_actions)
        workflow.add_node("verify_resolution", self._verify_resolution)
        workflow.add_node("learn_and_update", self._learn_and_update)
        
        # Add edges
        workflow.set_entry_point("analyze_alert")
        workflow.add_edge("analyze_alert", "check_knowledge_base")
        workflow.add_conditional_edges(
            "check_knowledge_base",
            self._should_use_knowledge_base,
            {
                "use_kb": "recommend_actions",
                "use_ai": "gather_context"
            }
        )
        workflow.add_edge("gather_context", "assess_situation")
        workflow.add_edge("assess_situation", "recommend_actions")
        workflow.add_edge("recommend_actions", "assess_risks")
        
        # Conditional edges
        workflow.add_conditional_edges(
            "assess_risks",
            self._should_execute,
            {
                "execute": "execute_actions",
                "manual": END,
                "approve": END
            }
        )
        workflow.add_edge("execute_actions", "verify_resolution")
        workflow.add_edge("verify_resolution", "learn_and_update")
        workflow.add_edge("learn_and_update", END)
        
        return workflow.compile(checkpointer=self.memory)

    async def _analyze_alert(self, state: SREState) -> SREState:
        """Initial alert analysis"""
        logger.info("Analyzing alert", incident_id=state.incident.id)
        
        # Log the incident
        await self.logging_system.log_incident({
            "id": state.incident.id,
            "alert": {
                "id": state.incident.alert.id,
                "source": state.incident.alert.source,
                "severity": state.incident.alert.severity.value,
                "message": state.incident.alert.message,
                "timestamp": state.incident.alert.timestamp.isoformat(),
                "metadata": state.incident.alert.metadata,
                "metrics": state.incident.alert.metrics,
                "logs": state.incident.alert.logs
            },
            "severity": state.incident.alert.severity.value,
            "source": state.incident.alert.source,
            "metadata": state.incident.alert.metadata
        })
        
        # Basic alert processing
        state.incident.status = IncidentStatus.INVESTIGATING
        state.incident.updated_at = datetime.now()
        
        # Determine urgency from severity
        if state.incident.alert.severity in [AlertSeverity.CRITICAL, AlertSeverity.HIGH]:
            state.analysis_results["urgency"] = "high"
        else:
            state.analysis_results["urgency"] = "medium"
        
        # Log the analysis decision
        await self.logging_system.log_decision(state.incident.id, {
            "type": "initial_analysis",
            "decision": "investigating",
            "confidence": 0.8,
            "risk_assessment": {
                "severity": state.incident.alert.severity.value,
                "urgency": state.analysis_results["urgency"]
            },
            "reasoning": f"Initial analysis based on alert severity: {state.incident.alert.severity.value}",
            "chosen_path": "knowledge_base_check"
        })
            
        return state

    async def _check_knowledge_base(self, state: SREState) -> SREState:
        """Check knowledge base for similar incidents and solutions"""
        logger.info("Checking knowledge base", incident_id=state.incident.id)
        
        # Search for similar incidents
        similar_incidents = await self.knowledge_base.search_similar_incidents(
            state.incident.alert, threshold=0.6
        )
        
        state.analysis_results["similar_incidents"] = similar_incidents
        
        # Log the knowledge base search
        await self.logging_system.log_decision(state.incident.id, {
            "type": "knowledge_match",
            "decision": "search_completed",
            "confidence": 0.9,
            "alternatives": [
                {"option": "use_knowledge_base", "available": len(similar_incidents) > 0},
                {"option": "use_ai_analysis", "available": True}
            ],
            "reasoning": f"Found {len(similar_incidents)} similar incidents in knowledge base",
            "chosen_path": "use_kb" if similar_incidents else "use_ai"
        })
        
        # If we found similar incidents with good solutions, use them
        if similar_incidents and similar_incidents[0]["similarity"] > 0.8:
            best_match = similar_incidents[0]
            solution = best_match["solution"]
            
            if solution and solution.get("success_rate", 0) > 0.7:
                # Use knowledge base solution
                state.incident.root_cause = best_match["incident"]["root_cause"]
                state.incident.confidence = best_match["incident"]["confidence"]
                state.incident.recommended_actions = solution.get("recommended_actions", [])
                state.incident.status = IncidentStatus.IDENTIFIED
                state.analysis_results["knowledge_base_used"] = True
                state.analysis_results["kb_similarity"] = best_match["similarity"]
                
                logger.info("Using knowledge base solution", 
                           incident_id=state.incident.id,
                           similarity=best_match["similarity"])
                
                # Log knowledge base usage
                await self.logging_system.log_decision(state.incident.id, {
                    "type": "knowledge_match",
                    "decision": "use_kb_solution",
                    "confidence": best_match["similarity"],
                    "risk_assessment": {
                        "similarity": best_match["similarity"],
                        "success_rate": solution.get("success_rate", 0),
                        "effectiveness": best_match.get("effectiveness", 0)
                    },
                    "reasoning": f"Found {best_match['similarity']:.1%} similar incident with {solution.get('success_rate', 0):.1%} success rate",
                    "chosen_path": "execute_actions"
                })
                
                # Broadcast to team that we're using KB solution
                await self.team_broadcast.broadcast_incident(
                    state.incident, "kb_solution_found"
                )
        
        return state

    def _should_use_knowledge_base(self, state: SREState) -> str:
        """Decide whether to use knowledge base or AI analysis"""
        similar_incidents = state.analysis_results.get("similar_incidents", [])
        
        if (similar_incidents and 
            similar_incidents[0]["similarity"] > 0.8 and 
            similar_incidents[0]["solution"]):
            return "use_kb"
        else:
            # Broadcast to team that we need AI analysis
            asyncio.create_task(
                self.team_broadcast.broadcast_incident(state.incident, "ai_analysis_required")
            )
            return "use_ai"

    async def _gather_context(self, state: SREState) -> SREState:
        """Gather additional context from monitoring systems using OpenAI-powered MCP"""
        logger.info("Gathering context", incident_id=state.incident.id)
        
        alert = state.incident.alert
        service = alert.metadata.get("service", "unknown")
        
        # Use OpenAI to intelligently gather context
        context_data = {
            "service": service,
            "severity": alert.severity.value,
            "metrics": alert.metrics or {},
            "logs": alert.logs or []
        }
        
        # Let OpenAI analyze and gather the most relevant context
        try:
            analysis = await self.mcp_client.analyze_with_context(
                incident_description=alert.message,
                context_data=context_data
            )
            
            # Extract relevant information from the analysis
            state.analysis_results["ai_context_analysis"] = analysis.get("analysis", "")
            state.analysis_results["tool_calls_made"] = analysis.get("tool_calls", [])
            
            # Process tool call results
            for tool_call in analysis.get("tool_calls", []):
                function_name = tool_call["function"]
                result = tool_call["result"]
                
                if function_name == "get_service_health":
                    state.analysis_results["service_health"] = result
                elif function_name == "get_service_metrics":
                    state.analysis_results["recent_metrics"] = result
                elif function_name == "get_service_logs":
                    state.analysis_results["recent_logs"] = result.get("logs", [])
                elif function_name == "list_services":
                    state.analysis_results["related_services"] = result.get("services", [])
            
            logger.info("Context gathered via OpenAI", incident_id=state.incident.id, 
                       tools_used=len(analysis.get("tool_calls", [])))
            
        except Exception as e:
            logger.error("Failed to gather context via OpenAI", error=str(e), incident_id=state.incident.id)
            # Fallback to basic context
            state.analysis_results["service_health"] = {"status": "unknown"}
            state.analysis_results["recent_metrics"] = {}
            state.analysis_results["recent_logs"] = []
        
        state.incident.updated_at = datetime.now()
        return state

    async def _assess_situation(self, state: SREState) -> SREState:
        """Use AI to assess the situation and identify root cause"""
        logger.info("Assessing situation", incident_id=state.incident.id)
        
        # Get AI analysis
        analysis = await self.openai_client.analyze_alert(
            state.incident.alert, 
            state.analysis_results
        )
        
        # Update incident with analysis
        state.incident.root_cause = analysis.get("root_cause_hypothesis", "Unknown")
        state.incident.confidence = analysis.get("confidence", 0.0)
        state.incident.risk_score = analysis.get("risk_score", 0.5)
        state.incident.status = IncidentStatus.IDENTIFIED
        
        state.analysis_results.update(analysis)
        state.incident.updated_at = datetime.now()
        
        # Broadcast AI analysis to team
        await self.team_broadcast.broadcast_ai_analysis(state.incident, analysis)
        
        return state

    async def _recommend_actions(self, state: SREState) -> SREState:
        """Get AI-recommended remediation actions"""
        logger.info("Recommending actions", incident_id=state.incident.id)
        
        actions = await self.openai_client.recommend_actions(
            state.incident, 
            state.analysis_results
        )
        
        state.incident.recommended_actions = actions
        state.incident.updated_at = datetime.now()
        
        return state

    async def _assess_risks(self, state: SREState) -> SREState:
        """Assess risks for recommended actions"""
        logger.info("Assessing risks", incident_id=state.incident.id)
        
        risk_assessments = []
        max_action_risk = 0.0
        
        for action in state.incident.recommended_actions:
            risk = await self.openai_client.assess_risk(action, state.incident)
            risk_assessments.append(risk)
            max_action_risk = max(max_action_risk, risk.get("risk_score", 0.0))
            
            # Check if action requires approval
            if risk.get("requires_approval", False) or risk.get("risk_score", 0.0) > self.max_risk_threshold:
                state.incident.requires_approval = True
        
        state.analysis_results["risk_assessments"] = risk_assessments
        state.analysis_results["max_action_risk"] = max_action_risk
        state.incident.updated_at = datetime.now()
        
        return state

    def _should_execute(self, state: SREState) -> str:
        """Decide whether to execute actions automatically"""
        max_risk = state.analysis_results.get("max_action_risk", 0.0)
        
        if state.incident.requires_approval or max_risk > self.max_risk_threshold:
            state.human_input_required = True
            return "approve"
        elif max_risk > 0.6:
            state.human_input_required = True
            return "manual"
        else:
            return "execute"

    async def _execute_actions(self, state: SREState) -> SREState:
        """Execute remediation actions"""
        logger.info("Executing actions", incident_id=state.incident.id)
        
        for i, action in enumerate(state.incident.recommended_actions):
            start_time = datetime.now()
            action_success = False
            error_message = None
            
            try:
                # Parse action to determine MCP command
                action_parts = action.split()
                command = action_parts[0] if action_parts else action
                
                # Extract service from incident context
                service = state.incident.alert.metadata.get("service", "unknown")
                parameters = {
                    "action": command,
                    "service": service,
                    "description": action
                }
                
                result = await self.mcp_client.execute_action(command, parameters)
                execution_time = (datetime.now() - start_time).total_seconds()
                
                if result.get("success", False):
                    state.incident.executed_actions.append(f"✓ {action}")
                    action_success = True
                    logger.info("Action executed successfully via OpenAI MCP", action=action, result=result)
                else:
                    error_message = result.get('error', 'Unknown error')
                    state.incident.executed_actions.append(f"✗ {action}: {error_message}")
                    logger.error("Action failed via OpenAI MCP", action=action, error=error_message)
                
                # Log the action execution
                await self.logging_system.log_action(state.incident.id, {
                    "type": "automatic",
                    "action": action,
                    "parameters": parameters,
                    "success": action_success,
                    "execution_time": execution_time,
                    "error": error_message,
                    "risk_score": state.analysis_results.get("max_action_risk", 0.0),
                    "result": result
                })
                    
            except Exception as e:
                execution_time = (datetime.now() - start_time).total_seconds()
                error_message = str(e)
                state.incident.executed_actions.append(f"✗ {action}: {error_message}")
                logger.error("Action execution error via OpenAI MCP", action=action, error=error_message)
                
                # Log the failed action
                await self.logging_system.log_action(state.incident.id, {
                    "type": "automatic",
                    "action": action,
                    "parameters": {"description": action},
                    "success": False,
                    "execution_time": execution_time,
                    "error": error_message,
                    "risk_score": state.analysis_results.get("max_action_risk", 0.0)
                })
        
        state.incident.updated_at = datetime.now()
        return state

    async def _verify_resolution(self, state: SREState) -> SREState:
        """Verify that the incident has been resolved using OpenAI MCP"""
        logger.info("Verifying resolution", incident_id=state.incident.id)
        
        # Check service health again using OpenAI MCP
        service = state.incident.alert.metadata.get("service", "unknown")
        if service != "unknown":
            try:
                health = await self.mcp_client.get_service_health(service)
                state.analysis_results["post_action_health"] = health
                
                # Simple resolution check
                if health.get("status") == "healthy":
                    state.incident.status = IncidentStatus.RESOLVED
                    logger.info("Incident resolved via OpenAI MCP", incident_id=state.incident.id)
                else:
                    logger.warning("Incident not fully resolved via OpenAI MCP", incident_id=state.incident.id, health=health)
                    
            except Exception as e:
                logger.error("Failed to verify resolution via OpenAI MCP", error=str(e), incident_id=state.incident.id)
                # Assume not resolved if we can't check
                state.incident.status = IncidentStatus.INVESTIGATING
        
        state.incident.updated_at = datetime.now()
        return state

    async def _learn_and_update(self, state: SREState) -> SREState:
        """Learn from the incident and update knowledge base"""
        logger.info("Learning from incident", incident_id=state.incident.id)
        
        # Calculate resolution time and cost savings
        resolution_time = (datetime.now() - state.incident.created_at).total_seconds()
        knowledge_used = state.analysis_results.get("knowledge_base_used", False)
        
        # Estimate cost savings
        cost_saved = 0.0
        ai_calls_saved = 0
        
        if knowledge_used:
            # If we used knowledge base, we saved an AI call
            ai_calls_saved = 1
            cost_saved = 15.0  # Estimated cost of AI analysis
        
        if state.incident.status == IncidentStatus.RESOLVED:
            # Additional savings from faster resolution
            cost_saved += resolution_time / 60 * 2.0  # $2 per minute saved
        
        # Store learning data
        state.learning_data = {
            "alert_pattern": state.incident.alert.message,
            "root_cause": state.incident.root_cause,
            "successful_actions": [a for a in state.incident.executed_actions if a.startswith("✓")],
            "confidence": state.incident.confidence,
            "risk_score": state.incident.risk_score,
            "resolution_time": resolution_time
        }
        
        # Log the incident outcome
        await self.logging_system.log_outcome(state.incident.id, {
            "status": state.incident.status.value,
            "resolution_time": resolution_time,
            "success": state.incident.status == IncidentStatus.RESOLVED,
            "cost_saved": cost_saved,
            "ai_calls_saved": ai_calls_saved,
            "knowledge_created": state.incident.status == IncidentStatus.RESOLVED,
            "knowledge_used": knowledge_used,
            "lessons_learned": [f"Action {action} was effective" for action in state.learning_data["successful_actions"]],
            "learning_data": state.learning_data
        })
        
        # Add to knowledge base if incident was resolved
        if state.incident.status == IncidentStatus.RESOLVED:
            solution = {
                "summary": f"Resolved {state.incident.root_cause}",
                "effectiveness": len(state.learning_data["successful_actions"]) / max(len(state.incident.executed_actions), 1),
                "lessons_learned": [f"Action {action} was effective" for action in state.learning_data["successful_actions"]],
                "tags": [state.incident.alert.source, state.incident.alert.metadata.get("service", "unknown")]
            }
            
            await self.knowledge_base.add_incident_solution(state.incident, solution)
            logger.info("Added solution to knowledge base", incident_id=state.incident.id)
        
        # Broadcast final status
        await self.team_broadcast.broadcast_incident(state.incident, "resolved")
        
        # Flush all logs to ensure they're saved
        await self.logging_system.flush_all()
        
        return state

    async def process_incident(self, incident: Incident) -> SREState:
        """Process an incident from start to finish"""
        initial_state = SREState(incident=incident)
        
        # Broadcast new incident to team
        await self.team_broadcast.broadcast_incident(incident, "new_incident")
        
        # Run the workflow
        config = {"configurable": {"thread_id": incident.id}}
        final_state = await self.workflow.ainvoke(initial_state, config=config)
        
        return final_state
