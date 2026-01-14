"""
In-Memory Work Order Store
Thread-safe storage for TRI Black-Box Work Orders
"""

import time
import threading
from typing import Dict, List, Optional, Any
from backend.core.wo.trading_schema import WorkOrder, WOType, WOStatus, WOSpec


class InMemoryWOStore:
    """
    In-memory storage for Work Orders with thread safety
    """

    def __init__(self):
        self._store: Dict[str, WorkOrder] = {}
        self._lock = threading.RLock()

    def create_wo(self, wo_data: Dict[str, Any]) -> str:
        """
        Create a new Work Order

        Args:
            wo_data: Work Order data dictionary

        Returns:
            Work Order ID
        """
        with self._lock:
            wo_id = wo_data.get("id", f"wo_{int(time.time_ns())}")

            spec = WOSpec(
                product_id=wo_data["spec"].get("product_id", ""),
                agent_requirements=wo_data["spec"].get("agent_requirements", []),
                capital_allocation=wo_data["spec"].get("capital_allocation", 0.0),
                risk_parameters=wo_data["spec"].get("risk_parameters", {}),
                evolution_targets=wo_data["spec"].get("evolution_targets", {}),
                metadata=wo_data["spec"].get("metadata", {})
            )

            wo = WorkOrder(
                id=wo_id,
                type=WOType(wo_data.get("type", "strategy")),
                spec=spec,
                status=WOStatus(wo_data.get("status", "pending")),
                created_timestamp_ns=time.time_ns(),
                updated_timestamp_ns=time.time_ns()
            )

            self._store[wo_id] = wo
            return wo_id

    def get_wo(self, wo_id: str) -> Optional[WorkOrder]:
        """
        Get Work Order by ID

        Args:
            wo_id: Work Order ID

        Returns:
            WorkOrder object or None if not found
        """
        with self._lock:
            return self._store.get(wo_id)

    def update_wo(self, wo_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update Work Order

        Args:
            wo_id: Work Order ID
            updates: Fields to update

        Returns:
            True if updated, False if not found
        """
        with self._lock:
            wo = self._store.get(wo_id)
            if not wo:
                return False

            # Update status if provided
            if "status" in updates:
                wo.status = WOStatus(updates["status"])

            # Update assigned agent if provided
            if "assigned_agent_id" in updates:
                wo.assigned_agent_id = updates["assigned_agent_id"]

            # Update execution metrics if provided
            if "execution_metrics" in updates:
                wo.execution_metrics.update(updates["execution_metrics"])

            # Update TRI score if provided
            if "tri_score" in updates:
                wo.tri_score = updates["tri_score"]

            # Add to audit trail
            audit_entry = {
                "timestamp_ns": time.time_ns(),
                "updates": updates
            }
            wo.audit_trail.append(audit_entry)

            wo.updated_timestamp_ns = time.time_ns()
            return True

    def delete_wo(self, wo_id: str) -> bool:
        """
        Delete Work Order

        Args:
            wo_id: Work Order ID

        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            if wo_id in self._store:
                del self._store[wo_id]
                return True
            return False

    def get_all_wo_ids(self) -> List[str]:
        """Get all Work Order IDs"""
        with self._lock:
            return list(self._store.keys())

    def get_wos_by_type(self, wo_type: WOType) -> List[WorkOrder]:
        """
        Get Work Orders by type

        Args:
            wo_type: Work Order type

        Returns:
            List of WorkOrder objects
        """
        with self._lock:
            return [wo for wo in self._store.values() if wo.type == wo_type]

    def get_wos_by_status(self, status: WOStatus) -> List[WorkOrder]:
        """
        Get Work Orders by status

        Args:
            status: Work Order status

        Returns:
            List of WorkOrder objects
        """
        with self._lock:
            return [wo for wo in self._store.values() if wo.status == status]

    def get_pending_wos(self) -> List[WorkOrder]:
        """Get all pending Work Orders"""
        return self.get_wos_by_status(WOStatus.PENDING)

    def clear_store(self) -> None:
        """Clear all Work Orders (for testing/reset)"""
        with self._lock:
            self._store.clear()

    def get_store_stats(self) -> Dict[str, Any]:
        """Get store statistics"""
        with self._lock:
            total_wos = len(self._store)
            status_counts = {}
            type_counts = {}

            for wo in self._store.values():
                status_counts[wo.status.value] = status_counts.get(wo.status.value, 0) + 1
                type_counts[wo.type.value] = type_counts.get(wo.type.value, 0) + 1

            return {
                "total_work_orders": total_wos,
                "status_distribution": status_counts,
                "type_distribution": type_counts,
                "timestamp_ns": time.time_ns()
            }