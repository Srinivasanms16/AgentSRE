#!/usr/bin/env python3
"""
MCP Client with OpenAI SDK Integration
Uses OpenAI's function calling and tools to interact with MCP server
"""
import asyncio
import json
from typing import Dict, Any, List, Optional
from openai import AsyncOpenAI
from structlog import get_logger

logger = get_logger()

class MCPOpenAIClient:
    """MCP Client using OpenAI SDK for better integration"""
    
    def __init__(self, openai_client: AsyncOpenAI, mcp_server_url: str, mcp_api_key: str):
        self.openai_client = openai_client
        self.mcp_server_url = mcp_server_url
        self.mcp_api_key = mcp_api_key
        
        # Define MCP tools for OpenAI function calling
        self.mcp_tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_service_metrics",
                    "description": "Get metrics for a specific service from monitoring system",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "service": {
                                "type": "string",
                                "description": "Name of the service to get metrics for"
                            },
                            "metric_type": {
                                "type": "string",
                                "description": "Type of metric (cpu, memory, disk, network)",
                                "enum": ["cpu", "memory", "disk", "network"]
                            },
                            "time_range": {
                                "type": "string",
                                "description": "Time range for metrics (5m, 15m, 1h, 24h)",
                                "default": "5m"
                            }
                        },
                        "required": ["service", "metric_type"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_service_logs",
                    "description": "Get logs for a specific service from logging system",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "service": {
                                "type": "string",
                                "description": "Name of the service to get logs for"
                            },
                            "log_level": {
                                "type": "string",
                                "description": "Log level to filter by",
                                "enum": ["error", "warn", "info", "debug"],
                                "default": "error"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of log entries to return",
                                "default": 50
                            }
                        },
                        "required": ["service"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_service_health",
                    "description": "Get overall health status of a service",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "service": {
                                "type": "string",
                                "description": "Name of the service to check health for"
                            }
                        },
                        "required": ["service"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "execute_action",
                    "description": "Execute a remediation action on a service",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "action": {
                                "type": "string",
                                "description": "Action to execute (restart_service, scale_service, clear_cache, etc.)"
                            },
                            "service": {
                                "type": "string",
                                "description": "Target service for the action"
                            },
                            "parameters": {
                                "type": "object",
                                "description": "Additional parameters for the action",
                                "properties": {
                                    "scale_to": {
                                        "type": "integer",
                                        "description": "Target scale for scale_service action"
                                    },
                                    "timeout": {
                                        "type": "integer",
                                        "description": "Timeout in seconds for the action"
                                    }
                                }
                            }
                        },
                        "required": ["action", "service"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_services",
                    "description": "List all available services and their status",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "status_filter": {
                                "type": "string",
                                "description": "Filter by service status",
                                "enum": ["healthy", "unhealthy", "degraded", "all"],
                                "default": "all"
                            }
                        }
                    }
                }
            }
        ]
    
    async def get_metrics(self, service: str, metric_type: str, time_range: str = "5m") -> Dict[str, Any]:
        """Get metrics using OpenAI function calling"""
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a monitoring assistant. Use the get_service_metrics function to fetch metrics."
                    },
                    {
                        "role": "user", 
                        "content": f"Get {metric_type} metrics for {service} service over the last {time_range}"
                    }
                ],
                tools=self.mcp_tools,
                tool_choice={"type": "function", "function": {"name": "get_service_metrics"}}
            )
            
            # Extract function call and execute it
            tool_call = response.choices[0].message.tool_calls[0]
            return await self._execute_mcp_function(tool_call)
            
        except Exception as e:
            logger.error("Failed to get metrics via OpenAI", error=str(e), service=service)
            return {}
    
    async def get_logs(self, service: str, log_level: str = "error", limit: int = 50) -> List[str]:
        """Get logs using OpenAI function calling"""
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a log analysis assistant. Use the get_service_logs function to fetch logs."
                    },
                    {
                        "role": "user",
                        "content": f"Get {log_level} logs for {service} service (limit {limit})"
                    }
                ],
                tools=self.mcp_tools,
                tool_choice={"type": "function", "function": {"name": "get_service_logs"}}
            )
            
            tool_call = response.choices[0].message.tool_calls[0]
            result = await self._execute_mcp_function(tool_call)
            return result.get("logs", [])
            
        except Exception as e:
            logger.error("Failed to get logs via OpenAI", error=str(e), service=service)
            return []
    
    async def get_service_health(self, service: str) -> Dict[str, Any]:
        """Get service health using OpenAI function calling"""
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a health monitoring assistant. Use the get_service_health function to check service status."
                    },
                    {
                        "role": "user",
                        "content": f"Check the health status of {service} service"
                    }
                ],
                tools=self.mcp_tools,
                tool_choice={"type": "function", "function": {"name": "get_service_health"}}
            )
            
            tool_call = response.choices[0].message.tool_calls[0]
            return await self._execute_mcp_function(tool_call)
            
        except Exception as e:
            logger.error("Failed to get service health via OpenAI", error=str(e), service=service)
            return {"status": "unknown", "error": str(e)}
    
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute action using OpenAI function calling"""
        try:
            service = parameters.get("service", "unknown")
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a remediation assistant. Use the execute_action function to perform remediation actions."
                    },
                    {
                        "role": "user",
                        "content": f"Execute {action} action on {service} service with parameters: {parameters}"
                    }
                ],
                tools=self.mcp_tools,
                tool_choice={"type": "function", "function": {"name": "execute_action"}}
            )
            
            tool_call = response.choices[0].message.tool_calls[0]
            return await self._execute_mcp_function(tool_call)
            
        except Exception as e:
            logger.error("Failed to execute action via OpenAI", error=str(e), action=action)
            return {"success": False, "error": str(e)}
    
    async def list_services(self, status_filter: str = "all") -> List[Dict[str, Any]]:
        """List services using OpenAI function calling"""
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a service inventory assistant. Use the list_services function to get service information."
                    },
                    {
                        "role": "user",
                        "content": f"List all services with status filter: {status_filter}"
                    }
                ],
                tools=self.mcp_tools,
                tool_choice={"type": "function", "function": {"name": "list_services"}}
            )
            
            tool_call = response.choices[0].message.tool_calls[0]
            result = await self._execute_mcp_function(tool_call)
            return result.get("services", [])
            
        except Exception as e:
            logger.error("Failed to list services via OpenAI", error=str(e))
            return []
    
    async def _execute_mcp_function(self, tool_call) -> Dict[str, Any]:
        """Execute the actual MCP function call"""
        import aiohttp
        
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        
        # Map OpenAI function names to MCP endpoints
        endpoint_map = {
            "get_service_metrics": "/metrics",
            "get_service_logs": "/logs", 
            "get_service_health": "/health",
            "execute_action": "/actions",
            "list_services": "/services"
        }
        
        endpoint = endpoint_map.get(function_name)
        if not endpoint:
            return {"error": f"Unknown function: {function_name}"}
        
        try:
            async with aiohttp.ClientSession(
                headers={"Authorization": f"Bearer {self.mcp_api_key}"}
            ) as session:
                async with session.post(
                    f"{self.mcp_server_url}{endpoint}",
                    json=arguments
                ) as response:
                    response.raise_for_status()
                    return await response.json()
                    
        except Exception as e:
            logger.error("MCP function execution failed", error=str(e), function=function_name)
            return {"error": str(e)}
    
    async def analyze_with_context(self, incident_description: str, context_data: Dict[str, Any]) -> Dict[str, Any]:
        """Use OpenAI to analyze incident with MCP context"""
        try:
            # Build context message
            context_message = f"""
            Incident Description: {incident_description}
            
            Available Context:
            - Service: {context_data.get('service', 'unknown')}
            - Severity: {context_data.get('severity', 'unknown')}
            - Metrics: {context_data.get('metrics', {})}
            - Recent Logs: {context_data.get('logs', [])[:5]}  # Last 5 logs
            """
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert SRE incident analyzer. 
                        Analyze the incident description and context to:
                        1. Identify the root cause
                        2. Assess the impact severity
                        3. Recommend immediate actions
                        4. Suggest monitoring checks
                        
                        Use the available MCP tools to gather additional information if needed."""
                    },
                    {
                        "role": "user",
                        "content": context_message
                    }
                ],
                tools=self.mcp_tools,
                tool_choice="auto"  # Let OpenAI decide which tools to use
            )
            
            # Process the response and any tool calls
            analysis = {
                "analysis": response.choices[0].message.content,
                "tool_calls": []
            }
            
            if response.choices[0].message.tool_calls:
                for tool_call in response.choices[0].message.tool_calls:
                    result = await self._execute_mcp_function(tool_call)
                    analysis["tool_calls"].append({
                        "function": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                        "result": result
                    })
            
            return analysis
            
        except Exception as e:
            logger.error("Failed to analyze incident with OpenAI", error=str(e))
            return {"error": str(e)}

# Factory function to create MCP OpenAI client
def create_mcp_openai_client(openai_client: AsyncOpenAI, mcp_server_url: str, mcp_api_key: str) -> MCPOpenAIClient:
    """Create and return an MCP OpenAI client"""
    return MCPOpenAIClient(openai_client, mcp_server_url, mcp_api_key)
