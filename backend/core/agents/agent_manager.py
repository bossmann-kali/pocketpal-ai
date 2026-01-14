"""
Agent Manager
Manages TRI Black-Box agents and their lifecycle
"""

import time
import uuid
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class AgentType(Enum):
    """Agent Types"""
    STRATEGY = "strategy"
    EXECUTION = "execution"
    CAPITAL = "capital"
    MONITORING = "monitoring"


class AgentStatus(Enum):
    """Agent Status"""
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"


@dataclass
class Agent:
    """TRI Black-Box Agent"""
    id: str
    agent_type: AgentType
    specializations: List[str] = field(default_factory=list)
    status: AgentStatus = AgentStatus.IDLE
    total_executions: int = 0
    successful_executions: int = 0
    performance_score: float = 0.0
    last_active_timestamp_ns: int = field(default_factory=lambda: time.time_ns())
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def success_rate(self) -> float:
        """Calculate success rate"""
        if self.total_executions == 0:
            return 0.0
        return self.successful_executions / self.total_executions

    def get_performance_score(self) -> float:
        """
        Calculate overall performance score

        Returns:
            Performance score between 0.0 and 1.0
        """
        if self.total_executions == 0:
            return 0.5  # Neutral score for new agents

        # Base score from success rate
        base_score = self.success_rate

        # Activity bonus (recent activity is better)
        current_time = time.time_ns()
        time_since_active = current_time - self.last_active_timestamp_ns
        day_ns = 24 * 60 * 60 * 1_000_000_000

        # Agents active within last day get full activity score
        activity_score = 1.0 if time_since_active < day_ns else max(0.0, 1.0 - (time_since_active / (7 * day_ns)))

        # Combine scores (70% success rate, 30% activity)
        performance_score = (base_score * 0.7) + (activity_score * 0.3)

        return round(performance_score, 4)

    def execute_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task

        Args:
            task_data: Task data dictionary

        Returns:
            Execution result
        """
        self.status = AgentStatus.BUSY
        self.last_active_timestamp_ns = time.time_ns()

        try:
            # Simulate task execution based on agent type
            result = self._execute_task_logic(task_data)

            # Update statistics
            self.total_executions += 1
            if result.get("success", False):
                self.successful_executions += 1

            self.performance_score = self.get_performance_score()

            return result

        finally:
            self.status = AgentStatus.IDLE

    def _execute_task_logic(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute task logic based on agent type

        Args:
            task_data: Task data

        Returns:
            Execution result
        """
        task_type = task_data.get("type", "unknown")

        if self.agent_type == AgentType.STRATEGY:
            return self._execute_strategy_task(task_data)
        elif self.agent_type == AgentType.EXECUTION:
            return self._execute_execution_task(task_data)
        elif self.agent_type == AgentType.CAPITAL:
            return self._execute_capital_task(task_data)
        elif self.agent_type == AgentType.MONITORING:
            return self._execute_monitoring_task(task_data)
        else:
            return {
                "success": False,
                "error": f"Unknown agent type: {self.agent_type}",
                "timestamp_ns": time.time_ns()
            }

    def _execute_strategy_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute strategy analysis task"""
        # Simulate strategy analysis
        analysis_score = task_data.get("analysis_complexity", 0.5)
        success_probability = min(0.95, 0.7 + analysis_score * 0.2)

        import random
        success = random.random() < success_probability

        return {
            "success": success,
            "strategy_recommendations": [
                "Diversify asset allocation",
                "Implement risk management protocols",
                "Monitor market indicators"
            ] if success else [],
            "confidence_score": round(random.uniform(0.6, 0.9), 4) if success else 0.0,
            "execution_time_ms": random.randint(500, 2000),
            "timestamp_ns": time.time_ns()
        }

    def _execute_execution_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute trade execution task"""
        # Simulate trade execution
        import random
        success = random.random() < 0.85  # 85% success rate

        return {
            "success": success,
            "trades_executed": random.randint(1, 10) if success else 0,
            "execution_price": round(random.uniform(100, 200), 2) if success else 0.0,
            "slippage": round(random.uniform(0.01, 0.05), 4) if success else 0.0,
            "execution_time_ms": random.randint(100, 500),
            "timestamp_ns": time.time_ns()
        }

    def _execute_capital_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute capital allocation task"""
        # Simulate capital optimization
        import random
        success = random.random() < 0.8  # 80% success rate

        return {
            "success": success,
            "optimal_allocation": {
                "equities": round(random.uniform(0.4, 0.6), 4),
                "bonds": round(random.uniform(0.2, 0.4), 4),
                "cash": round(random.uniform(0.1, 0.2), 4)
            } if success else {},
            "expected_return": round(random.uniform(0.05, 0.12), 4) if success else 0.0,
            "risk_score": round(random.uniform(0.1, 0.3), 4) if success else 0.0,
            "execution_time_ms": random.randint(300, 1000),
            "timestamp_ns": time.time_ns()
        }

    def _execute_monitoring_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute system monitoring task"""
        # Simulate system monitoring
        import random
        success = random.random() < 0.95  # 95% success rate

        return {
            "success": success,
            "system_health": round(random.uniform(0.8, 1.0), 4) if success else 0.0,
            "alerts_detected": random.randint(0, 3) if success else 0,
            "performance_metrics": {
                "cpu_usage": round(random.uniform(20, 70), 2),
                "memory_usage": round(random.uniform(30, 80), 2),
                "network_latency": round(random.uniform(10, 50), 2)
            } if success else {},
            "execution_time_ms": random.randint(50, 200),
            "timestamp_ns": time.time_ns()
        }


class AgentManager:
    """
    Manages the lifecycle of all TRI Black-Box agents
    """

    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.agent_types_created: Dict[AgentType, int] = {}

    def create_agent(self, agent_type: AgentType, specializations: Optional[List[str]] = None) -> Agent:
        """
        Create a new agent

        Args:
            agent_type: Type of agent to create
            specializations: Agent specializations

        Returns:
            Created Agent instance
        """
        # Generate unique ID
        type_count = self.agent_types_created.get(agent_type, 0) + 1
        self.agent_types_created[agent_type] = type_count

        agent_id = f"{agent_type.value}_agent_{type_count}"

        # Default specializations based on type
        if not specializations:
            specializations = [agent_type.value]

        agent = Agent(
            id=agent_id,
            agent_type=agent_type,
            specializations=specializations,
            metadata={
                "created_timestamp_ns": time.time_ns(),
                "version": "1.2.0"
            }
        )

        self.agents[agent_id] = agent
        return agent

    def create_default_agents(self) -> None:
        """Create default set of agents for TRI system"""
        # Strategy agents
        for i in range(2):
            self.create_agent(AgentType.STRATEGY, ["strategy", "analysis"])

        # Execution agents
        for i in range(3):
            self.create_agent(AgentType.EXECUTION, ["execution", "trading"])

        # Capital agents
        for i in range(2):
            self.create_agent(AgentType.CAPITAL, ["capital", "allocation"])

        # Monitoring agent
        self.create_agent(AgentType.MONITORING, ["monitoring", "health"])

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """
        Get agent by ID

        Args:
            agent_id: Agent ID

        Returns:
            Agent instance or None if not found
        """
        return self.agents.get(agent_id)

    def get_agents_by_type(self, agent_type: AgentType) -> List[Agent]:
        """
        Get all agents of a specific type

        Args:
            agent_type: Agent type to filter by

        Returns:
            List of agents of the specified type
        """
        return [agent for agent in self.agents.values() if agent.agent_type == agent_type]

    def get_available_agents(self, specializations: Optional[List[str]] = None) -> List[Agent]:
        """
        Get available (idle) agents, optionally filtered by specializations

        Args:
            specializations: Required specializations

        Returns:
            List of available agents
        """
        available_agents = [agent for agent in self.agents.values() if agent.status == AgentStatus.IDLE]

        if specializations:
            available_agents = [
                agent for agent in available_agents
                if any(spec in agent.specializations for spec in specializations)
            ]

        return available_agents

    def get_all_agents(self) -> List[Agent]:
        """Get all agents"""
        return list(self.agents.values())

    def get_agent_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics for all agents"""
        if not self.agents:
            return {"error": "No agents available"}

        total_agents = len(self.agents)
        active_agents = sum(1 for agent in self.agents.values() if agent.status == AgentStatus.BUSY)
        idle_agents = sum(1 for agent in self.agents.values() if agent.status == AgentStatus.IDLE)

        avg_performance = sum(agent.get_performance_score() for agent in self.agents.values()) / total_agents
        avg_success_rate = sum(agent.success_rate for agent in self.agents.values()) / total_agents

        type_distribution = {}
        for agent in self.agents.values():
            agent_type = agent.agent_type.value
            type_distribution[agent_type] = type_distribution.get(agent_type, 0) + 1

        return {
            "total_agents": total_agents,
            "active_agents": active_agents,
            "idle_agents": idle_agents,
            "average_performance_score": round(avg_performance, 4),
            "average_success_rate": round(avg_success_rate, 4),
            "type_distribution": type_distribution,
            "timestamp_ns": time.time_ns()
        }

    def remove_agent(self, agent_id: str) -> bool:
        """
        Remove an agent

        Args:
            agent_id: Agent ID to remove

        Returns:
            True if removed, False if not found
        """
        if agent_id in self.agents:
            del self.agents[agent_id]
            return True
        return False

    def reset_agent_stats(self, agent_id: str) -> bool:
        """
        Reset performance statistics for an agent

        Args:
            agent_id: Agent ID

        Returns:
            True if reset, False if agent not found
        """
        agent = self.get_agent(agent_id)
        if agent:
            agent.total_executions = 0
            agent.successful_executions = 0
            agent.performance_score = 0.0
            return True
        return False