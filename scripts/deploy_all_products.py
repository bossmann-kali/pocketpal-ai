"""
Deploy All Products Script
Automates deployment of all TRI Black-Box products with full audit trail
"""

import time
import json
from typing import Dict, List, Any

from backend.core.wo.inmemory_store import InMemoryWOStore
from backend.config.inmemory_uma import InMemoryUMA
from backend.core.agents.agent_manager import AgentManager, Agent, AgentType
from scripts.runtime_cycle import runtime_cycle


def main():
    """Main deployment function"""
    print("🚀 Starting TRI Black-Box Product Deployment...")

    # Initialize core components
    uma = InMemoryUMA()
    store = InMemoryWOStore()
    agent_manager = AgentManager()

    # Create default agents
    agent_manager.create_default_agents()

    # Get all agents
    agents = agent_manager.get_all_agents()
    print(f"📊 Initialized {len(agents)} agents")

    # Define products to deploy
    product_list = [
        "product_1_midnight_trap_vault",
        "product_2_moneygpt_prompt_vault"
    ]

    # Create WOs for each product
    wo_ids = []
    for pid in product_list:
        wo_data = {
            "id": pid,
            "type": "strategy",
            "spec": {
                "product_id": pid,
                "agent_requirements": ["strategy", "execution", "capital"],
                "capital_allocation": 10000.0,
                "risk_parameters": {
                    "max_drawdown": 0.1,
                    "volatility_target": 0.15
                },
                "evolution_targets": {
                    "performance_threshold": 0.8,
                    "adaptation_rate": 0.05
                },
                "metadata": {
                    "deployment_timestamp": time.time_ns(),
                    "version": "1.2.0"
                }
            }
        }

        store.create_wo(wo_data)
        wo_ids.append(pid)
        print(f"📋 Created WO for product: {pid}")

    print(f"🎯 Created {len(wo_ids)} Work Orders")

    # Run full TRI deployment cycle
    print("⚙️ Executing TRI Runtime Cycle...")
    report = runtime_cycle(uma=uma, store=store, agents=agents)

    # Generate comprehensive deployment report
    deployment_report = {
        "deployment_timestamp": time.time_ns(),
        "products_deployed": product_list,
        "work_orders_created": len(wo_ids),
        "agents_used": len(agents),
        "tri_report": report,
        "user_metadata": uma.user_metadata.__dict__ if hasattr(uma.user_metadata, '__dict__') else uma.user_metadata,
        "system_status": "deployment_complete"
    }

    # Update UMA governance report
    uma.log_governance_report(deployment_report)

    # Persist audit log with Kenyell metadata
    audit_log_path = "logs/audit_log_kenyell_metadata.json"
    audit_data = uma.export_audit_log()

    with open(audit_log_path, "w") as f:
        json.dump(audit_data, f, indent=4, default=str)

    print(f"✅ Deployment complete!")
    print(f"📝 Audit log saved to: {audit_log_path}")
    print(f"🎯 TRI Scores: {report.get('tri_scores', {})}")
    print(f"👤 User: {uma.user_metadata.name}")
    print(f"📊 Total Run Logs: {len(uma.run_logs)}")

    # Print summary
    print("\n📊 DEPLOYMENT SUMMARY:")
    print("=" * 50)
    print(f"Products Deployed: {len(product_list)}")
    print(f"Work Orders Processed: {len(wo_ids)}")
    print(f"Agents Active: {len(agents)}")
    print(f"Audit Entries: {len(uma.run_logs)}")
    print(f"System Cohesion: {report.get('overall_cohesion', 'N/A')}")
    print("=" * 50)

    return deployment_report


if __name__ == "__main__":
    main()