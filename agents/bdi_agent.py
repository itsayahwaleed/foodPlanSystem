from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from agents.goal_based import GoalBasedAgent, UserProfile
from search.uniform_cost_search import UniformCostSearch
from search.uniform_cost_search import User as SearchUser
from search.uniform_cost_search import demo_meals


@dataclass(frozen=True)
class Beliefs:
    age: int
    weight_kg: float
    height_cm: float
    gender: str
    activity_level: str
    goal: str
    allergies: list[str]
    conditions: list[str]
    preferences: list[str]


@dataclass(frozen=True)
class Desire:
    text: str


@dataclass(frozen=True)
class Intention:
    text: str


class BDIAgent:
    """A small BDI model for the diet project."""

    def __init__(self, beliefs: Beliefs):
        self.beliefs = beliefs

    def make_desires(self) -> list[Desire]:
        desires = [
            Desire("avoid meals with allergy items"),
            Desire("choose healthy meals"),
            Desire("stay close to the calorie goal"),
        ]

        if "diabetes" in self._lower_items(self.beliefs.conditions):
            desires.append(Desire("avoid high sugar meals"))

        if "high blood pressure" in self._lower_items(self.beliefs.conditions):
            desires.append(Desire("avoid high sodium meals"))

        if self.beliefs.goal.lower() == "weight loss":
            desires.append(Desire("avoid very high calorie meals"))

        return desires

    def choose_intentions(self) -> list[Intention]:
        return [
            Intention("calculate calorie goal"),
            Intention("remove meals that do not fit the user"),
            Intention("search for possible meal plans"),
            Intention("choose the plan with the lowest cost"),
        ]

    def run(self) -> None:
        desires = self.make_desires()
        intentions = self.choose_intentions()
        target_calories = self._target_calories()
        search_user = SearchUser(
            allergies=self.beliefs.allergies,
            conditions=self.beliefs.conditions,
            goal=self.beliefs.goal,
            target_calories=target_calories,
        )
        plans = UniformCostSearch(
            demo_meals(),
            ["breakfast", "lunch", "dinner", "snack"],
            search_user,
        ).search()

        print("BDI agent")
        print("\nBeliefs:")
        print(f"- goal: {self.beliefs.goal}")
        print(f"- conditions: {', '.join(self.beliefs.conditions)}")
        print(f"- allergies: {', '.join(self.beliefs.allergies)}")
        print(f"- target calories: {target_calories}")

        print("\nDesires:")
        for desire in desires:
            print(f"- {desire.text}")

        print("\nIntentions:")
        for intention in intentions:
            print(f"- {intention.text}")

        if not plans:
            print("\nNo plan found")
            return

        best_plan = plans[0]
        print("\nChosen plan:")
        print(f"- meals: {best_plan.names()}")
        print(f"- calories: {best_plan.total_calories}")
        print(f"- health: {best_plan.average_health_score:.1f}")
        print(f"- cost: {best_plan.cost}")

    def _target_calories(self) -> int:
        user = UserProfile(
            age=self.beliefs.age,
            weight_kg=self.beliefs.weight_kg,
            height_cm=self.beliefs.height_cm,
            gender=self.beliefs.gender,
            activity_level=self.beliefs.activity_level,
            goal=self.beliefs.goal,
        )
        return GoalBasedAgent().make_goal(user).target_calories

    @staticmethod
    def _lower_items(items: list[str]) -> list[str]:
        return [item.lower() for item in items]


def demo_beliefs() -> Beliefs:
    return Beliefs(
        age=24,
        weight_kg=82,
        height_cm=176,
        gender="male",
        activity_level="moderate",
        goal="weight loss",
        allergies=["almonds"],
        conditions=["diabetes"],
        preferences=["chicken", "high protein"],
    )


def main() -> None:
    BDIAgent(demo_beliefs()).run()


if __name__ == "__main__":
    main()
