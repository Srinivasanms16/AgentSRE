import asyncio
import aiohttp
import json
from typing import Dict, Any, List, Optional
from structlog import get_logger

logger = get_logger()

class MCPClient:
    def __init__(self, server_url: str, api_key: str):
        self.server_url = server_url
        self.api_key = api_key
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def get_metrics(self, query: str, time_range: str = "5m") -> Dict[str, Any]:
        """Fetch metrics from Prometheus via MCP"""
        try:
            async with self.session.get(
                f"{self.server_url}/metrics",
                params={"query": query, "time_range": time_range}
            ) as response:
                response.raise_for_status()
                return await response.json()
        except Exception as e:
            logger.error("Failed to fetch metrics", error=str(e), query=query)
            return {}

    async def get_logs(self, service: str, level: str = "error", limit: int = 100) -> List[str]:
        """Fetch logs from Elasticsearch via MCP"""
        try:
            async with self.session.get(
                f"{self.server_url}/logs",
                params={"service": service, "level": level, "limit": limit}
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data.get("logs", [])
        except Exception as e:
            logger.error("Failed to fetch logs", error=str(e), service=service)
            return []

    async def get_traces(self, trace_id: str) -> Dict[str, Any]:
        """Fetch traces from Jaeger via MCP"""
        try:
            async with self.session.get(
                f"{self.server_url}/traces/{trace_id}"
            ) as response:
                response.raise_for_status()
                return await response.json()
        except Exception as e:
            logger.error("Failed to fetch traces", error=str(e), trace_id=trace_id)
            return {}

    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute remediation action via MCP"""
        try:
            async with self.session.post(
                f"{self.server_url}/actions",
                json={"action": action, "parameters": parameters}
            ) as response:
                response.raise_for_status()
                return await response.json()
        except Exception as e:
            logger.error("Failed to execute action", error=str(e), action=action)
            return {"success": False, "error": str(e)}

    async def get_service_health(self, service: str) -> Dict[str, Any]:
        """Get overall service health status"""
        try:
            async with self.session.get(
                f"{self.server_url}/health/{service}"
            ) as response:
                response.raise_for_status()
                return await response.json()
        except Exception as e:
            logger.error("Failed to get service health", error=str(e), service=service)
            return {"status": "unknown", "error": str(e)}
