"""
TRI Calculator
Calculates TRI (Trust, Reliability, Integrity) scores for Work Orders
"""

import math
from typing import Dict, List, Any, Optional
from backend.core.wo.trading_schema import WorkOrder, WOStatus


class TRICalculator:
    """
    TRI Score Calculator
    Computes Trust, Reliability, and Integrity metrics for TRI Black-Box system
    """

    def __init__(self):
        self.weights = {
            "trust": 0.4,
            "reliability": 0.35,
            "integrity": 0.25
        }

    def calculate_tri_score(self, wo: WorkOrder) -> float:
        """
        Calculate overall TRI score for a Work Order

        Args:
            wo: Work Order to score

        Returns:
            TRI score between 0.0 and 1.0
        """
        trust_score = self._calculate_trust(wo)
        reliability_score = self._calculate_reliability(wo)
        integrity_score = self._calculate_integrity(wo)

        tri_score = (
            self.weights["trust"] * trust_score +
            self.weights["reliability"] * reliability_score +
            self.weights["integrity"] * integrity_score
        )

        return round(tri_score, 4)

    def _calculate_trust(self, wo: WorkOrder) -> float:
        """
        Calculate Trust component
        Based on execution consistency and agent performance

        Args:
            wo: Work Order

        Returns:
            Trust score (0.0-1.0)
        """
        if not wo.execution_metrics:
            return 0.5  # Neutral score for no execution data

        metrics = wo.execution_metrics

        # Execution success rate
        success_rate = metrics.get("success_rate", 0.5)

        # Agent confidence score
        agent_confidence = metrics.get("agent_confidence", 0.5)

        # Risk-adjusted performance
        risk_adjusted_return = metrics.get("risk_adjusted_return", 0.0)
        risk_score = min(1.0, max(0.0, risk_adjusted_return + 0.5))  # Normalize to 0-1

        trust_score = (success_rate * 0.4 + agent_confidence * 0.3 + risk_score * 0.3)
        return min(1.0, max(0.0, trust_score))

    def _calculate_reliability(self, wo: WorkOrder) -> float:
        """
        Calculate Reliability component
        Based on system stability and consistent performance

        Args:
            wo: Work Order

        Returns:
            Reliability score (0.0-1.0)
        """
        if not wo.execution_metrics:
            return 0.5

        metrics = wo.execution_metrics

        # System uptime/downtime ratio
        uptime_ratio = metrics.get("uptime_ratio", 1.0)

        # Error rate (inverse)
        error_rate = metrics.get("error_rate", 0.0)
        error_score = max(0.0, 1.0 - error_rate * 2)  # Penalize errors heavily

        # Latency consistency
        latency_variance = metrics.get("latency_variance", 0.0)
        latency_score = max(0.0, 1.0 - latency_variance / 1000)  # Normalize variance

        reliability_score = (uptime_ratio * 0.4 + error_score * 0.4 + latency_score * 0.2)
        return min(1.0, max(0.0, reliability_score))

    def _calculate_integrity(self, wo: WorkOrder) -> float:
        """
        Calculate Integrity component
        Based on audit compliance and data consistency

        Args:
            wo: Work Order

        Returns:
            Integrity score (0.0-1.0)
        """
        # Audit trail completeness
        audit_completeness = min(1.0, len(wo.audit_trail) / 10)  # Expect at least 10 audit entries

        # Status progression logic
        status_integrity = self._check_status_integrity(wo)

        # Metadata consistency
        metadata_integrity = self._check_metadata_integrity(wo)

        integrity_score = (audit_completeness * 0.4 + status_integrity * 0.3 + metadata_integrity * 0.3)
        return min(1.0, max(0.0, integrity_score))

    def _check_status_integrity(self, wo: WorkOrder) -> float:
        """
        Check if status transitions are logical

        Args:
            wo: Work Order

        Returns:
            Status integrity score (0.0-1.0)
        """
        valid_transitions = {
            WOStatus.PENDING: [WOStatus.ASSIGNED, WOStatus.CANCELLED],
            WOStatus.ASSIGNED: [WOStatus.EXECUTING, WOStatus.CANCELLED],
            WOStatus.EXECUTING: [WOStatus.COMPLETED, WOStatus.FAILED],
            WOStatus.COMPLETED: [],
            WOStatus.FAILED: [WOStatus.PENDING],  # Can retry
            WOStatus.CANCELLED: []
        }

        if not wo.audit_trail:
            return 0.5  # Neutral for no history

        # Check each status transition in audit trail
        valid_transitions_count = 0
        total_transitions = 0

        previous_status = WOStatus.PENDING
        for entry in wo.audit_trail:
            if "status" in entry.updates:
                new_status = WOStatus(entry.updates["status"])
                if new_status in valid_transitions.get(previous_status, []):
                    valid_transitions_count += 1
                total_transitions += 1
                previous_status = new_status

        if total_transitions == 0:
            return 1.0

        return valid_transitions_count / total_transitions

    def _check_metadata_integrity(self, wo: WorkOrder) -> float:
        """
        Check metadata consistency across audit trail

        Args:
            wo: Work Order

        Returns:
            Metadata integrity score (0.0-1.0)
        """
        if not wo.audit_trail:
            return 1.0  # No trail to check

        # Check for required metadata fields
        required_fields = ["timestamp_ns", "updates"]
        integrity_score = 0.0

        for entry in wo.audit_trail:
            field_completeness = sum(1 for field in required_fields if field in entry.__dict__)
            integrity_score += field_completeness / len(required_fields)

        return integrity_score / len(wo.audit_trail) if wo.audit_trail else 1.0

    def calculate_batch_tri_scores(self, wos: List[WorkOrder]) -> Dict[str, float]:
        """
        Calculate TRI scores for multiple Work Orders

        Args:
            wos: List of Work Orders

        Returns:
            Dictionary mapping WO IDs to TRI scores
        """
        return {wo.id: self.calculate_tri_score(wo) for wo in wos}

    def get_tri_breakdown(self, wo: WorkOrder) -> Dict[str, float]:
        """
        Get detailed TRI score breakdown

        Args:
            wo: Work Order

        Returns:
            Dictionary with individual component scores and overall TRI
        """
        trust = self._calculate_trust(wo)
        reliability = self._calculate_reliability(wo)
        integrity = self._calculate_integrity(wo)

        tri_score = (
            self.weights["trust"] * trust +
            self.weights["reliability"] * reliability +
            self.weights["integrity"] * integrity
        )

        return {
            "trust": round(trust, 4),
            "reliability": round(reliability, 4),
            "integrity": round(integrity, 4),
            "tri_score": round(tri_score, 4),
            "weights": self.weights
        }