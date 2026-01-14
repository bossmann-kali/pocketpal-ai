"""
Trading Schema for TRI Black-Box Work Orders
Data models and schemas for Work Order management
"""

import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class WOType(Enum):
    """Work Order Types"""
    STRATEGY = "strategy"
    EXECUTION = "execution"
    CAPITAL = "capital"
    MONITORING = "monitoring"
    EVOLUTION = "evolution"


class WOStatus(Enum):
    """Work Order Status"""
    PENDING = "pending"
    ASSIGNED = "assigned"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class WOSpec:
    """Work Order Specification"""
    product_id: str = ""
    agent_requirements: List[str] = field(default_factory=list)
    capital_allocation: float = 0.0
    risk_parameters: Dict[str, Any] = field(default_factory=dict)
    evolution_targets: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditEntry:
    """Audit trail entry"""
    timestamp_ns: int
    updates: Dict[str, Any]


@dataclass
class WorkOrder:
    """TRI Black-Box Work Order"""
    id: str
    type: WOType
    spec: WOSpec
    status: WOStatus = WOStatus.PENDING
    assigned_agent_id: Optional[str] = None
    execution_metrics: Dict[str, Any] = field(default_factory=dict)
    tri_score: Optional[float] = None
    audit_trail: List[AuditEntry] = field(default_factory=list)
    created_timestamp_ns: int = field(default_factory=lambda: time.time_ns())
    updated_timestamp_ns: int = field(default_factory=lambda: time.time_ns())

    def update_status(self, new_status: WOStatus, agent_id: Optional[str] = None) -> None:
        """
        Update Work Order status with audit trail

        Args:
            new_status: New status
            agent_id: Agent performing the update
        """
        self.status = new_status
        if agent_id:
            self.assigned_agent_id = agent_id

        audit_entry = AuditEntry(
            timestamp_ns=time.time_ns(),
            updates={
                "status": new_status.value,
                "agent_id": agent_id
            }
        )
        self.audit_trail.append(audit_entry)
        self.updated_timestamp_ns = time.time_ns()

    def add_execution_metrics(self, metrics: Dict[str, Any]) -> None:
        """
        Add execution metrics

        Args:
            metrics: Execution metrics dictionary
        """
        self.execution_metrics.update(metrics)

        audit_entry = AuditEntry(
            timestamp_ns=time.time_ns(),
            updates={"execution_metrics": metrics}
        )
        self.audit_trail.append(audit_entry)
        self.updated_timestamp_ns = time.time_ns()

    def set_tri_score(self, score: float) -> None:
        """
        Set TRI score

        Args:
            score: TRI score value
        """
        self.tri_score = score

        audit_entry = AuditEntry(
            timestamp_ns=time.time_ns(),
            updates={"tri_score": score}
        )
        self.audit_trail.append(audit_entry)
        self.updated_timestamp_ns = time.time_ns()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation"""
        return {
            "id": self.id,
            "type": self.type.value,
            "spec": {
                "product_id": self.spec.product_id,
                "agent_requirements": self.spec.agent_requirements,
                "capital_allocation": self.spec.capital_allocation,
                "risk_parameters": self.spec.risk_parameters,
                "evolution_targets": self.spec.evolution_targets,
                "metadata": self.spec.metadata
            },
            "status": self.status.value,
            "assigned_agent_id": self.assigned_agent_id,
            "execution_metrics": self.execution_metrics,
            "tri_score": self.tri_score,
            "audit_trail": [
                {
                    "timestamp_ns": entry.timestamp_ns,
                    "updates": entry.updates
                } for entry in self.audit_trail
            ],
            "created_timestamp_ns": self.created_timestamp_ns,
            "updated_timestamp_ns": self.updated_timestamp_ns
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorkOrder':
        """Create WorkOrder from dictionary"""
        spec = WOSpec(
            product_id=data["spec"]["product_id"],
            agent_requirements=data["spec"]["agent_requirements"],
            capital_allocation=data["spec"]["capital_allocation"],
            risk_parameters=data["spec"]["risk_parameters"],
            evolution_targets=data["spec"]["evolution_targets"],
            metadata=data["spec"]["metadata"]
        )

        audit_trail = [
            AuditEntry(
                timestamp_ns=entry["timestamp_ns"],
                updates=entry["updates"]
            ) for entry in data["audit_trail"]
        ]

        return cls(
            id=data["id"],
            type=WOType(data["type"]),
            spec=spec,
            status=WOStatus(data["status"]),
            assigned_agent_id=data.get("assigned_agent_id"),
            execution_metrics=data["execution_metrics"],
            tri_score=data.get("tri_score"),
            audit_trail=audit_trail,
            created_timestamp_ns=data["created_timestamp_ns"],
            updated_timestamp_ns=data["updated_timestamp_ns"]
        )