"""
System Cohesion Loop
Operational integrity monitoring for TRI Black-Box system
"""

import time
from typing import Dict, List, Any, Optional
from backend.config.inmemory_uma import InMemoryUMA
from backend.core.wo.inmemory_store import InMemoryWOStore
from backend.core.agents.agent_manager import AgentManager
from backend.core.tri.calculator import TRICalculator


class SystemCohesionLoop:
    """
    System Cohesion Loop for operational integrity
    Monitors and maintains system stability and cohesion
    """

    def __init__(self):
        self.cohesion_checks: List[Dict[str, Any]] = []
        self.last_check_timestamp_ns: Optional[int] = None
        self.cohesion_thresholds = {
            "min_tri_score": 0.7,
            "max_error_rate": 0.05,
            "min_agent_availability": 0.8,
            "max_wo_backlog": 10
        }

    def run_cohesion_check(self, uma: Optional[InMemoryUMA] = None,
                          wo_store: Optional[InMemoryWOStore] = None,
                          agent_manager: Optional[AgentManager] = None) -> Dict[str, Any]:
        """
        Run comprehensive system cohesion check

        Args:
            uma: UMA instance for audit data
            wo_store: Work Order store
            agent_manager: Agent manager

        Returns:
            Cohesion check results
        """
        check_timestamp = time.time_ns()

        results = {
            "timestamp_ns": check_timestamp,
            "checks": {},
            "overall_cohesion": 0.0,
            "recommendations": []
        }

        # Deterministic integrity check
        deterministic_score = self._check_deterministic_integrity(uma)
        results["checks"]["deterministic_integrity"] = deterministic_score

        # Audit cohesion check
        audit_score = self._check_audit_cohesion(uma)
        results["checks"]["audit_cohesion"] = audit_score

        # Policy cohesion check
        policy_score = self._check_policy_cohesion(wo_store)
        results["checks"]["policy_cohesion"] = policy_score

        # Evolution stability check
        evolution_score = self._check_evolution_stability(wo_store, agent_manager)
        results["checks"]["evolution_stability"] = evolution_score

        # Capital stability check
        capital_score = self._check_capital_stability(wo_store)
        results["checks"]["capital_stability"] = capital_score

        # Health monitor check
        health_score = self._check_health_monitor(agent_manager, wo_store)
        results["checks"]["health_monitor"] = health_score

        # Calculate overall cohesion
        weights = {
            "deterministic_integrity": 0.2,
            "audit_cohesion": 0.2,
            "policy_cohesion": 0.15,
            "evolution_stability": 0.15,
            "capital_stability": 0.15,
            "health_monitor": 0.15
        }

        overall_cohesion = sum(
            results["checks"][check] * weights[check]
            for check in weights.keys()
        )

        results["overall_cohesion"] = round(overall_cohesion, 4)

        # Generate recommendations
        results["recommendations"] = self._generate_recommendations(results["checks"])

        # Store check results
        self.cohesion_checks.append(results)
        self.last_check_timestamp_ns = check_timestamp

        return results

    def _check_deterministic_integrity(self, uma: Optional[InMemoryUMA]) -> float:
        """
        Check deterministic integrity of the system

        Args:
            uma: UMA instance

        Returns:
            Integrity score (0.0-1.0)
        """
        if not uma:
            return 0.5

        logs = uma.run_logs
        if not logs:
            return 1.0  # No logs means no issues

        # Check for timestamp ordering (deterministic execution)
        timestamps = [log.timestamp_ns for log in logs]
        is_ordered = all(timestamps[i] <= timestamps[i+1] for i in range(len(timestamps)-1))

        # Check for duplicate timestamps (should be unique)
        unique_timestamps = len(set(timestamps))
        duplicate_ratio = 1.0 - (unique_timestamps / len(timestamps))

        # Check metadata consistency
        metadata_consistent = all(
            log.user_metadata.name == "Kenyell Marie JordanMiller"
            for log in logs
        )

        deterministic_score = (
            (1.0 if is_ordered else 0.0) * 0.4 +
            (1.0 - duplicate_ratio) * 0.4 +
            (1.0 if metadata_consistent else 0.0) * 0.2
        )

        return round(deterministic_score, 4)

    def _check_audit_cohesion(self, uma: Optional[InMemoryUMA]) -> float:
        """
        Check audit trail cohesion

        Args:
            uma: UMA instance

        Returns:
            Audit cohesion score (0.0-1.0)
        """
        if not uma:
            return 0.5

        logs = uma.run_logs
        if not logs:
            return 1.0

        # Check for required fields in each log entry
        required_fields = ["wo_id", "agent_id", "metrics", "timestamp_ns", "user_metadata"]
        field_completeness = 0.0

        for log in logs:
            log_dict = log.__dict__ if hasattr(log, '__dict__') else log
            present_fields = sum(1 for field in required_fields if field in log_dict)
            field_completeness += present_fields / len(required_fields)

        avg_completeness = field_completeness / len(logs) if logs else 1.0

        # Check for reasonable timestamp ranges (within last 24 hours)
        current_time = time.time_ns()
        day_ns = 24 * 60 * 60 * 1_000_000_000
        recent_logs = sum(1 for log in logs if current_time - log.timestamp_ns < day_ns)
        recency_score = recent_logs / len(logs) if logs else 1.0

        audit_score = (avg_completeness * 0.7 + recency_score * 0.3)
        return round(audit_score, 4)

    def _check_policy_cohesion(self, wo_store: Optional[InMemoryWOStore]) -> float:
        """
        Check policy cohesion across Work Orders

        Args:
            wo_store: Work Order store

        Returns:
            Policy cohesion score (0.0-1.0)
        """
        if not wo_store:
            return 0.5

        wo_ids = wo_store.get_all_wo_ids()
        if not wo_ids:
            return 1.0

        # Check for consistent policy application
        policy_consistency = 0.0
        total_checks = 0

        for wo_id in wo_ids:
            wo = wo_store.get_wo(wo_id)
            if not wo:
                continue

            # Check if WO has required policy fields
            has_capital_allocation = wo.spec.capital_allocation >= 0
            has_risk_parameters = bool(wo.spec.risk_parameters)
            has_agent_requirements = bool(wo.spec.agent_requirements)

            policy_completeness = sum([has_capital_allocation, has_risk_parameters, has_agent_requirements]) / 3
            policy_consistency += policy_completeness
            total_checks += 1

        avg_policy_consistency = policy_consistency / total_checks if total_checks > 0 else 1.0
        return round(avg_policy_consistency, 4)

    def _check_evolution_stability(self, wo_store: Optional[InMemoryWOStore],
                                 agent_manager: Optional[AgentManager]) -> float:
        """
        Check evolution stability

        Args:
            wo_store: Work Order store
            agent_manager: Agent manager

        Returns:
            Evolution stability score (0.0-1.0)
        """
        if not wo_store or not agent_manager:
            return 0.5

        # Check agent performance stability
        agents = agent_manager.get_all_agents()
        if not agents:
            return 0.5

        performance_stability = 0.0
        for agent in agents:
            if agent.total_executions > 0:
                # Higher executions with good success rate = stable evolution
                stability_score = min(1.0, agent.success_rate * (agent.total_executions / 10))
                performance_stability += stability_score

        avg_stability = performance_stability / len(agents) if agents else 0.5

        # Check WO completion rate
        wo_ids = wo_store.get_all_wo_ids()
        completed_wos = len(wo_store.get_wos_by_status(wo_store.get_wos_by_status.__globals__['WOStatus'].COMPLETED))
        completion_rate = completed_wos / len(wo_ids) if wo_ids else 1.0

        evolution_score = (avg_stability * 0.6 + completion_rate * 0.4)
        return round(evolution_score, 4)

    def _check_capital_stability(self, wo_store: Optional[InMemoryWOStore]) -> float:
        """
        Check capital allocation stability

        Args:
            wo_store: Work Order store

        Returns:
            Capital stability score (0.0-1.0)
        """
        if not wo_store:
            return 0.5

        wo_ids = wo_store.get_all_wo_ids()
        if not wo_ids:
            return 1.0

        total_allocation = 0.0
        allocations = []

        for wo_id in wo_ids:
            wo = wo_store.get_wo(wo_id)
            if wo:
                allocation = wo.spec.capital_allocation
                total_allocation += allocation
                allocations.append(allocation)

        if not allocations:
            return 1.0

        # Check allocation distribution (should not be too concentrated)
        max_allocation = max(allocations)
        concentration_ratio = max_allocation / total_allocation if total_allocation > 0 else 0

        # Lower concentration is better (more balanced allocation)
        balance_score = 1.0 - min(1.0, concentration_ratio * 2)

        # Check for reasonable allocation ranges
        reasonable_allocations = sum(1 for a in allocations if 0 <= a <= 1000000)  # Reasonable bounds
        reasonableness_score = reasonable_allocations / len(allocations)

        capital_score = (balance_score * 0.6 + reasonableness_score * 0.4)
        return round(capital_score, 4)

    def _check_health_monitor(self, agent_manager: Optional[AgentManager],
                            wo_store: Optional[InMemoryWOStore]) -> float:
        """
        Check system health monitoring

        Args:
            agent_manager: Agent manager
            wo_store: Work Order store

        Returns:
            Health monitor score (0.0-1.0)
        """
        if not agent_manager or not wo_store:
            return 0.5

        # Check agent availability
        agents = agent_manager.get_all_agents()
        available_agents = sum(1 for agent in agents if agent.status.name == "IDLE")
        availability_rate = available_agents / len(agents) if agents else 0.0

        # Check WO backlog
        pending_wos = len(wo_store.get_pending_wos())
        backlog_score = max(0.0, 1.0 - (pending_wos / self.cohesion_thresholds["max_wo_backlog"]))

        # Check agent performance
        avg_performance = sum(agent.get_performance_score() for agent in agents) / len(agents) if agents else 0.0

        health_score = (
            availability_rate * 0.4 +
            backlog_score * 0.3 +
            avg_performance * 0.3
        )

        return round(health_score, 4)

    def _generate_recommendations(self, check_results: Dict[str, float]) -> List[str]:
        """
        Generate recommendations based on check results

        Args:
            check_results: Results from cohesion checks

        Returns:
            List of recommendations
        """
        recommendations = []

        for check_name, score in check_results.items():
            if score < 0.7:  # Threshold for recommendations
                if check_name == "deterministic_integrity":
                    recommendations.append("Review timestamp ordering and metadata consistency in audit logs")
                elif check_name == "audit_cohesion":
                    recommendations.append("Ensure all audit log entries contain required fields and recent timestamps")
                elif check_name == "policy_cohesion":
                    recommendations.append("Standardize policy application across all Work Orders")
                elif check_name == "evolution_stability":
                    recommendations.append("Monitor agent performance and Work Order completion rates")
                elif check_name == "capital_stability":
                    recommendations.append("Balance capital allocation across Work Orders to prevent concentration")
                elif check_name == "health_monitor":
                    recommendations.append("Increase agent availability and reduce Work Order backlog")

        if not recommendations:
            recommendations.append("System cohesion is optimal - continue monitoring")

        return recommendations

    def get_cohesion_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get cohesion check history

        Args:
            limit: Maximum number of historical checks to return

        Returns:
            List of cohesion check results
        """
        return self.cohesion_checks[-limit:] if self.cohesion_checks else []

    def get_latest_cohesion_score(self) -> Optional[float]:
        """
        Get latest overall cohesion score

        Returns:
            Latest cohesion score or None if no checks performed
        """
        if not self.cohesion_checks:
            return None
        return self.cohesion_checks[-1]["overall_cohesion"]