"""
Runtime Cycle Script
Executes the complete TRI Black-Box runtime cycle
"""

import time
import random
from typing import Dict, List, Any, Optional

from backend.core.wo.inmemory_store import InMemoryWOStore
from backend.config.inmemory_uma import InMemoryUMA
from backend.core.agents.agent_manager import AgentManager, Agent
from backend.core.tri.calculator import TRICalculator
from backend.core.operational_integrity.systemcohesionloop import SystemCohesionLoop


def runtime_cycle(uma: InMemoryUMA, store: InMemoryWOStore, agents: List[Agent]) -> Dict[str, Any]:
    """
    Execute complete TRI runtime cycle

    Args:
        uma: Unified Metadata Architecture instance
        store: Work Order store
        agents: List of available agents

    Returns:
        Comprehensive runtime report
    """
    print("🔄 Starting TRI Runtime Cycle...")

    cycle_start_time = time.time_ns()
    report = {
        "cycle_start_timestamp_ns": cycle_start_time,
        "phases_completed": [],
        "tri_scores": {},
        "agent_performance": {},
        "capital_allocation": {},
        "operational_integrity": {},
        "evolution_stability": 0.0,
        "system_cohesion": 0.0,
        "overall_cohesion": 0.0,
        "recommendations": []
    }

    try:
        # Phase 1: Initialize TRI Calculator and System Cohesion
        print("📊 Phase 1: Initializing TRI Calculator...")
        tri_calculator = TRICalculator()
        system_cohesion = SystemCohesionLoop()
        report["phases_completed"].append("initialization")

        # Phase 2: Process Work Orders
        print("⚙️ Phase 2: Processing Work Orders...")
        wo_ids = store.get_all_wo_ids()
        processed_wos = 0

        for wo_id in wo_ids:
            wo = store.get_wo(wo_id)
            if not wo:
                continue

            # Assign agents based on requirements
            assigned_agents = _assign_agents_for_wo(wo, agents)
            if not assigned_agents:
                print(f"⚠️ No suitable agents found for WO: {wo_id}")
                continue

            # Execute WO with assigned agents
            execution_result = _execute_wo_cycle(wo, assigned_agents, uma)

            # Calculate and update TRI score
            tri_score = tri_calculator.calculate_tri_score(wo)
            store.update_wo(wo_id, {"tri_score": tri_score})

            # Record in UMA
            uma.record_run(wo_id, assigned_agents[0].id if assigned_agents else "unknown", {
                "tri_score": tri_score,
                "execution_success": execution_result.get("success", False),
                "agents_used": len(assigned_agents),
                "processing_time_ms": execution_result.get("processing_time_ms", 0)
            })

            report["tri_scores"][wo_id] = tri_score
            processed_wos += 1

        report["phases_completed"].append("work_order_processing")

        # Phase 3: Calculate Agent Performance
        print("🎯 Phase 3: Calculating Agent Performance...")
        agent_manager = AgentManager()
        # Reconstruct agent manager from agents list
        for agent in agents:
            agent_manager.agents[agent.id] = agent

        agent_stats = agent_manager.get_agent_performance_stats()
        report["agent_performance"] = agent_stats
        report["phases_completed"].append("agent_performance_calculation")

        # Phase 4: Optimize Capital Allocation
        print("💰 Phase 4: Optimizing Capital Allocation...")
        capital_allocation = _calculate_capital_allocation(store, tri_calculator)
        report["capital_allocation"] = capital_allocation
        report["phases_completed"].append("capital_optimization")

        # Phase 5: Run Operational Integrity Checks
        print("🔍 Phase 5: Running Operational Integrity Checks...")
        cohesion_report = system_cohesion.run_cohesion_check(uma, store, agent_manager)
        report["operational_integrity"] = cohesion_report["checks"]
        report["system_cohesion"] = cohesion_report["overall_cohesion"]
        report["overall_cohesion"] = cohesion_report["overall_cohesion"]
        report["recommendations"] = cohesion_report["recommendations"]
        report["phases_completed"].append("operational_integrity")

        # Phase 6: Evolution Stability Assessment
        print("🧬 Phase 6: Assessing Evolution Stability...")
        evolution_stability = _calculate_evolution_stability(store, agents, tri_calculator)
        report["evolution_stability"] = evolution_stability
        report["phases_completed"].append("evolution_stability")

        # Phase 7: Finalize and Generate Report
        print("📋 Phase 7: Finalizing Runtime Cycle...")
        cycle_end_time = time.time_ns()
        report["cycle_end_timestamp_ns"] = cycle_end_time
        report["cycle_duration_ms"] = (cycle_end_time - cycle_start_time) // 1_000_000
        report["work_orders_processed"] = processed_wos
        report["agents_active"] = len([a for a in agents if a.total_executions > 0])
        report["phases_completed"].append("finalization")

        print("✅ TRI Runtime Cycle Complete!")
        print(f"📊 Processed {processed_wos} Work Orders")
        print(".4f"        print(f"🎯 Average TRI Score: {sum(report['tri_scores'].values()) / len(report['tri_scores']) if report['tri_scores'] else 0:.4f}")

    except Exception as e:
        print(f"❌ Runtime cycle failed: {str(e)}")
        report["error"] = str(e)
        report["cycle_end_timestamp_ns"] = time.time_ns()
        report["phases_completed"].append("error")

    return report


def _assign_agents_for_wo(wo: Any, available_agents: List[Agent]) -> List[Agent]:
    """
    Assign suitable agents for a Work Order

    Args:
        wo: Work Order
        available_agents: List of available agents

    Returns:
        List of assigned agents
    """
    required_specializations = wo.spec.agent_requirements
    assigned_agents = []

    for spec in required_specializations:
        # Find best available agent for this specialization
        suitable_agents = [
            agent for agent in available_agents
            if spec in agent.specializations and agent.status.name == "IDLE"
        ]

        if suitable_agents:
            # Sort by performance score and pick the best
            suitable_agents.sort(key=lambda a: a.get_performance_score(), reverse=True)
            assigned_agents.append(suitable_agents[0])

    return assigned_agents


def _execute_wo_cycle(wo: Any, agents: List[Agent], uma: InMemoryUMA) -> Dict[str, Any]:
    """
    Execute a complete Work Order cycle

    Args:
        wo: Work Order to execute
        agents: Assigned agents
        uma: UMA for logging

    Returns:
        Execution results
    """
    execution_start = time.time_ns()
    results = {
        "success": True,
        "agent_results": [],
        "processing_time_ms": 0
    }

    try:
        # Update WO status
        wo.update_status(wo.status.__class__.EXECUTING)

        # Execute with each assigned agent
        for agent in agents:
            task_data = {
                "wo_id": wo.id,
                "type": wo.type.value,
                "spec": wo.spec.__dict__,
                "complexity": random.uniform(0.3, 0.9)  # Simulate task complexity
            }

            agent_result = agent.execute_task(task_data)
            results["agent_results"].append({
                "agent_id": agent.id,
                "result": agent_result
            })

            # Check if agent execution failed
            if not agent_result.get("success", False):
                results["success"] = False

        # Update WO status based on results
        final_status = wo.status.__class__.COMPLETED if results["success"] else wo.status.__class__.FAILED
        wo.update_status(final_status)

        # Add execution metrics
        execution_metrics = {
            "success_rate": 1.0 if results["success"] else 0.0,
            "agents_used": len(agents),
            "processing_time_ms": (time.time_ns() - execution_start) // 1_000_000,
            "error_rate": 0.0 if results["success"] else 1.0,
            "uptime_ratio": 1.0,
            "latency_variance": random.uniform(10, 50)
        }
        wo.add_execution_metrics(execution_metrics)

    except Exception as e:
        results["success"] = False
        results["error"] = str(e)
        wo.update_status(wo.status.__class__.FAILED)

    results["processing_time_ms"] = (time.time_ns() - execution_start) // 1_000_000
    return results


def _calculate_capital_allocation(store: InMemoryWOStore, tri_calculator: TRICalculator) -> Dict[str, float]:
    """
    Calculate optimal capital allocation across Work Orders

    Args:
        store: Work Order store
        tri_calculator: TRI calculator

    Returns:
        Capital allocation mapping
    """
    wo_ids = store.get_all_wo_ids()
    total_capital = 100000.0  # Base capital amount
    allocations = {}

    if not wo_ids:
        return allocations

    # Calculate TRI-weighted allocation
    tri_scores = {}
    for wo_id in wo_ids:
        wo = store.get_wo(wo_id)
        if wo:
            tri_scores[wo_id] = tri_calculator.calculate_tri_score(wo)

    # Normalize TRI scores for allocation weights
    if tri_scores:
        min_tri = min(tri_scores.values())
        max_tri = max(tri_scores.values())
        tri_range = max_tri - min_tri if max_tri > min_tri else 1.0

        total_weight = sum((score - min_tri) / tri_range for score in tri_scores.values())

        for wo_id, tri_score in tri_scores.items():
            if total_weight > 0:
                weight = (tri_score - min_tri) / tri_range
                allocations[wo_id] = round((weight / total_weight) * total_capital, 2)
            else:
                # Equal allocation if all TRI scores are the same
                allocations[wo_id] = round(total_capital / len(tri_scores), 2)

    return allocations


def _calculate_evolution_stability(store: InMemoryWOStore, agents: List[Agent],
                                 tri_calculator: TRICalculator) -> float:
    """
    Calculate evolution stability metric

    Args:
        store: Work Order store
        agents: List of agents
        tri_calculator: TRI calculator

    Returns:
        Evolution stability score (0.0-1.0)
    """
    if not agents:
        return 0.0

    # Agent performance stability
    agent_scores = [agent.get_performance_score() for agent in agents]
    avg_agent_score = sum(agent_scores) / len(agent_scores)

    # WO completion stability
    wo_ids = store.get_all_wo_ids()
    completed_wos = len(store.get_wos_by_status(store.get_wos_by_status.__globals__['WOStatus'].COMPLETED))
    completion_rate = completed_wos / len(wo_ids) if wo_ids else 1.0

    # TRI score consistency
    tri_scores = []
    for wo_id in wo_ids:
        wo = store.get_wo(wo_id)
        if wo:
            tri_scores.append(tri_calculator.calculate_tri_score(wo))

    tri_variance = 0.0
    if len(tri_scores) > 1:
        mean_tri = sum(tri_scores) / len(tri_scores)
        tri_variance = sum((score - mean_tri) ** 2 for score in tri_scores) / len(tri_scores)

    # Normalize variance to 0-1 scale (lower variance = higher stability)
    tri_stability = max(0.0, 1.0 - tri_variance * 4)  # Scale factor for sensitivity

    # Combine metrics
    evolution_stability = (
        avg_agent_score * 0.4 +
        completion_rate * 0.4 +
        tri_stability * 0.2
    )

    return round(evolution_stability, 4)