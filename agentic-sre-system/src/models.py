from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    IDENTIFIED = "identified"
    RESOLVED = "resolved"

class Alert(BaseModel):
    id: str
    source: str
    severity: AlertSeverity
    message: str
    timestamp: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)
    metrics: Dict[str, float] = Field(default_factory=dict)
    logs: List[str] = Field(default_factory=list)

class Incident(BaseModel):
    id: str
    alert: Alert
    status: IncidentStatus
    root_cause: Optional[str] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    recommended_actions: List[str] = Field(default_factory=list)
    executed_actions: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    requires_approval: bool = False
    approved_by: Optional[str] = None

class SREState(BaseModel):
    incident: Incident
    analysis_results: Dict[str, Any] = Field(default_factory=dict)
    decision: Optional[str] = None
    next_action: Optional[str] = None
    human_input_required: bool = False
    learning_data: Dict[str, Any] = Field(default_factory=dict)
