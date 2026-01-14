"""
Evolution Engine
Manages the evolution and adaptation of TRI Black-Box agents and strategies
"""

import time
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from backend.core.agents.agent_manager import Agent, AgentType
from backend.core.wo.inmemory_store import InMemoryWOStore
from backend.core.tri.calculator import TRICalculator


@dataclass
class EvolutionStrategy:
    """Evolution strategy configuration"""
    strategy_id: str
    name: str
    description: str
    adaptation_rate: float = 0.05
    mutation_probability: float = 0.1
    crossover_rate: float = 0.7
    selection_pressure: float = 0.8
    elitism_rate: float = 0.1
    max_generations: int = 100
    convergence_threshold: float = 0.001


@dataclass
class EvolutionResult:
    """Result of an evolution cycle"""
    generation: int
    best_fitness: float
    average_fitness: float
    convergence_reached: bool
    improvements: List[Dict[str, Any]] = field(default_factory=list)
    timestamp_ns: int = field(default_factory=lambda: time.time_ns())


class EvolutionEngine:
    """
    Evolution Engine for TRI Black-Box system
    Handles agent evolution, strategy adaptation, and performance optimization
    """

    def __init__(self):
        self.strategies: Dict[str, EvolutionStrategy] = {}
        self.evolution_history: List[EvolutionResult] = []
        self.current_generation = 0
        self.convergence_threshold = 0.001

        # Initialize default strategies
        self._initialize_default_strategies()

    def _initialize_default_strategies(self) -> None:
        """Initialize default evolution strategies"""
        strategies = [
            EvolutionStrategy(
                strategy_id="agent_performance_evolution",
                name="Agent Performance Evolution",
                description="Evolve agent performance through reinforcement learning",
                adaptation_rate=0.05,
                mutation_probability=0.1,
                crossover_rate=0.7,
                selection_pressure=0.8,
                elitism_rate=0.1
            ),
            EvolutionStrategy(
                strategy_id="strategy_adaptation",
                name="Strategy Adaptation",
                description="Adapt trading strategies based on market conditions",
                adaptation_rate=0.03,
                mutation_probability=0.05,
                crossover_rate=0.8,
                selection_pressure=0.9,
                elitism_rate=0.05
            ),
            EvolutionStrategy(
                strategy_id="capital_allocation_evolution",
                name="Capital Allocation Evolution",
                description="Optimize capital allocation across products",
                adaptation_rate=0.02,
                mutation_probability=0.02,
                crossover_rate=0.9,
                selection_pressure=0.95,
                elitism_rate=0.02
            )
        ]

        for strategy in strategies:
            self.strategies[strategy.strategy_id] = strategy

    def evolve_agents(self, agents: List[Agent], wo_store: InMemoryWOStore,
                     tri_calculator: TRICalculator, generations: int = 10) -> EvolutionResult:
        """
        Evolve agents using genetic algorithms and reinforcement learning

        Args:
            agents: List of agents to evolve
            wo_store: Work Order store for context
            tri_calculator: TRI calculator for fitness evaluation
            generations: Number of generations to run

        Returns:
            Evolution result
        """
        strategy = self.strategies["agent_performance_evolution"]
        population = agents.copy()
        best_fitness_history = []

        for generation in range(generations):
            # Evaluate fitness
            fitness_scores = self._evaluate_agent_fitness(population, wo_store, tri_calculator)

            # Track best fitness
            best_fitness = max(fitness_scores.values())
            best_fitness_history.append(best_fitness)

            # Check convergence
            if len(best_fitness_history) > 5:
                recent_avg = sum(best_fitness_history[-5:]) / 5
                prev_avg = sum(best_fitness_history[-6:-1]) / 5
                if abs(recent_avg - prev_avg) < self.convergence_threshold:
                    break

            # Selection
            selected = self._tournament_selection(population, fitness_scores, strategy)

            # Crossover
            offspring = self._crossover(selected, strategy)

            # Mutation
            mutated = self._mutate(offspring, strategy)

            # Elitism - keep best performers
            elite_count = int(len(population) * strategy.elitism_rate)
            elite_agents = sorted(population, key=lambda a: fitness_scores.get(a.id, 0), reverse=True)[:elite_count]

            # Create new population
            population = elite_agents + mutated[len(elite_agents):]

            self.current_generation = generation + 1

        # Final evaluation
        final_fitness_scores = self._evaluate_agent_fitness(population, wo_store, tri_calculator)
        best_fitness = max(final_fitness_scores.values())
        average_fitness = sum(final_fitness_scores.values()) / len(final_fitness_scores)

        # Check convergence
        convergence_reached = len(best_fitness_history) > 5 and \
                            abs(sum(best_fitness_history[-5:]) / 5 - sum(best_fitness_history[-6:-1]) / 5) < self.convergence_threshold

        result = EvolutionResult(
            generation=self.current_generation,
            best_fitness=best_fitness,
            average_fitness=average_fitness,
            convergence_reached=convergence_reached,
            improvements=self._calculate_improvements(best_fitness_history)
        )

        self.evolution_history.append(result)
        return result

    def _evaluate_agent_fitness(self, agents: List[Agent], wo_store: InMemoryWOStore,
                               tri_calculator: TRICalculator) -> Dict[str, float]:
        """
        Evaluate fitness of agents based on performance metrics

        Args:
            agents: Agents to evaluate
            wo_store: Work Order store
            tri_calculator: TRI calculator

        Returns:
            Dictionary mapping agent IDs to fitness scores
        """
        fitness_scores = {}

        for agent in agents:
            # Base fitness from agent performance score
            base_fitness = agent.get_performance_score()

            # Bonus for specialization alignment
            specialization_bonus = self._calculate_specialization_bonus(agent, wo_store)

            # TRI score contribution
            tri_contribution = self._calculate_tri_contribution(agent, wo_store, tri_calculator)

            # Activity bonus
            activity_bonus = min(0.1, agent.total_executions / 1000)  # Cap at 0.1

            fitness = base_fitness + specialization_bonus + tri_contribution + activity_bonus
            fitness_scores[agent.id] = min(1.0, fitness)  # Cap at 1.0

        return fitness_scores

    def _calculate_specialization_bonus(self, agent: Agent, wo_store: InMemoryWOStore) -> float:
        """
        Calculate bonus for agent specialization alignment

        Args:
            agent: Agent to evaluate
            wo_store: Work Order store

        Returns:
            Specialization bonus (0.0-0.1)
        """
        wo_ids = wo_store.get_all_wo_ids()
        specialization_matches = 0
        total_checks = 0

        for wo_id in wo_ids:
            wo = wo_store.get_wo(wo_id)
            if wo and wo.spec.agent_requirements:
                total_checks += 1
                if any(req in agent.specializations for req in wo.spec.agent_requirements):
                    specialization_matches += 1

        if total_checks == 0:
            return 0.0

        match_rate = specialization_matches / total_checks
        return match_rate * 0.1  # Max 0.1 bonus

    def _calculate_tri_contribution(self, agent: Agent, wo_store: InMemoryWOStore,
                                   tri_calculator: TRICalculator) -> float:
        """
        Calculate TRI score contribution for agent

        Args:
            agent: Agent to evaluate
            wo_store: Work Order store
            tri_calculator: TRI calculator

        Returns:
            TRI contribution (0.0-0.1)
        """
        wo_ids = wo_store.get_all_wo_ids()
        tri_contributions = []

        for wo_id in wo_ids:
            wo = wo_store.get_wo(wo_id)
            if wo and wo.assigned_agent_id == agent.id:
                tri_score = tri_calculator.calculate_tri_score(wo)
                tri_contributions.append(tri_score)

        if not tri_contributions:
            return 0.0

        avg_tri_contribution = sum(tri_contributions) / len(tri_contributions)
        return avg_tri_contribution * 0.1  # Max 0.1 bonus

    def _tournament_selection(self, population: List[Agent], fitness_scores: Dict[str, float],
                            strategy: EvolutionStrategy) -> List[Agent]:
        """
        Tournament selection for evolution

        Args:
            population: Current population
            fitness_scores: Fitness scores
            strategy: Evolution strategy

        Returns:
            Selected agents
        """
        selected = []
        tournament_size = max(2, int(len(population) * 0.1))

        while len(selected) < len(population):
            # Random tournament
            tournament = random.sample(population, min(tournament_size, len(population)))

            # Select winner based on fitness
            winner = max(tournament, key=lambda a: fitness_scores.get(a.id, 0))
            selected.append(winner)

        return selected

    def _crossover(self, parents: List[Agent], strategy: EvolutionStrategy) -> List[Agent]:
        """
        Perform crossover between parent agents

        Args:
            parents: Parent agents
            strategy: Evolution strategy

        Returns:
            Offspring agents
        """
        offspring = []

        for i in range(0, len(parents) - 1, 2):
            parent1 = parents[i]
            parent2 = parents[i + 1]

            if random.random() < strategy.crossover_rate:
                # Perform crossover
                child1, child2 = self._crossover_agents(parent1, parent2)
                offspring.extend([child1, child2])
            else:
                # No crossover - clone parents
                offspring.extend([parent1, parent2])

        # Handle odd number of parents
        if len(parents) % 2 == 1:
            offspring.append(parents[-1])

        return offspring

    def _crossover_agents(self, parent1: Agent, parent2: Agent) -> tuple[Agent, Agent]:
        """
        Crossover two agents to create offspring

        Args:
            parent1: First parent
            parent2: Second parent

        Returns:
            Tuple of offspring agents
        """
        # Combine specializations
        combined_specs = list(set(parent1.specializations + parent2.specializations))

        # Create offspring with mixed characteristics
        child1 = Agent(
            id=f"{parent1.id}_evo_{self.current_generation}",
            agent_type=parent1.agent_type,
            specializations=random.sample(combined_specs, min(len(combined_specs), 3)),
            status=parent1.status,
            metadata={
                "parent1": parent1.id,
                "parent2": parent2.id,
                "generation": self.current_generation,
                "crossover": True
            }
        )

        child2 = Agent(
            id=f"{parent2.id}_evo_{self.current_generation}",
            agent_type=parent2.agent_type,
            specializations=random.sample(combined_specs, min(len(combined_specs), 3)),
            status=parent2.status,
            metadata={
                "parent1": parent2.id,
                "parent2": parent1.id,
                "generation": self.current_generation,
                "crossover": True
            }
        )

        return child1, child2

    def _mutate(self, agents: List[Agent], strategy: EvolutionStrategy) -> List[Agent]:
        """
        Apply mutations to agents

        Args:
            agents: Agents to mutate
            strategy: Evolution strategy

        Returns:
            Mutated agents
        """
        mutated_agents = []

        for agent in agents:
            if random.random() < strategy.mutation_probability:
                # Apply mutation
                mutated_agent = self._mutate_agent(agent)
                mutated_agents.append(mutated_agent)
            else:
                mutated_agents.append(agent)

        return mutated_agents

    def _mutate_agent(self, agent: Agent) -> Agent:
        """
        Apply mutation to a single agent

        Args:
            agent: Agent to mutate

        Returns:
            Mutated agent
        """
        # Possible mutations
        mutation_types = ["specialization", "performance_boost", "adaptation_rate"]

        mutation_type = random.choice(mutation_types)

        if mutation_type == "specialization":
            # Add or remove specialization
            all_specs = ["strategy", "execution", "capital", "monitoring", "analysis", "trading", "allocation"]
            available_specs = [s for s in all_specs if s not in agent.specializations]

            if available_specs and random.random() < 0.5:
                # Add specialization
                new_spec = random.choice(available_specs)
                new_specializations = agent.specializations + [new_spec]
            elif len(agent.specializations) > 1:
                # Remove specialization
                spec_to_remove = random.choice(agent.specializations)
                new_specializations = [s for s in agent.specializations if s != spec_to_remove]
            else:
                new_specializations = agent.specializations

        elif mutation_type == "performance_boost":
            # Simulate performance boost through mutation
            new_specializations = agent.specializations

        else:
            new_specializations = agent.specializations

        mutated_agent = Agent(
            id=f"{agent.id}_mut_{self.current_generation}",
            agent_type=agent.agent_type,
            specializations=new_specializations,
            status=agent.status,
            metadata={
                **agent.metadata,
                "mutation_type": mutation_type,
                "generation": self.current_generation,
                "mutated": True
            }
        )

        return mutated_agent

    def _calculate_improvements(self, fitness_history: List[float]) -> List[Dict[str, Any]]:
        """
        Calculate improvements over evolution history

        Args:
            fitness_history: History of best fitness scores

        Returns:
            List of improvement metrics
        """
        if len(fitness_history) < 2:
            return []

        improvements = []
        for i in range(1, len(fitness_history)):
            improvement = fitness_history[i] - fitness_history[i-1]
            improvements.append({
                "generation": i,
                "fitness_improvement": improvement,
                "percentage_improvement": (improvement / fitness_history[i-1]) * 100 if fitness_history[i-1] > 0 else 0
            })

        return improvements

    def get_evolution_stats(self) -> Dict[str, Any]:
        """
        Get evolution statistics

        Returns:
            Evolution statistics
        """
        if not self.evolution_history:
            return {"error": "No evolution history available"}

        latest_result = self.evolution_history[-1]

        return {
            "current_generation": self.current_generation,
            "total_evolutions": len(self.evolution_history),
            "best_fitness_ever": max(r.best_fitness for r in self.evolution_history),
            "average_fitness_latest": latest_result.average_fitness,
            "convergence_achieved": latest_result.convergence_reached,
            "total_improvements": sum(len(r.improvements) for r in self.evolution_history),
            "strategies_available": len(self.strategies),
            "timestamp_ns": time.time_ns()
        }

    def reset_evolution(self) -> None:
        """Reset evolution state"""
        self.evolution_history.clear()
        self.current_generation = 0