from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Meal:
    name: str


@dataclass(frozen=True)
class MealPlan:
    meals: list[Meal]

    def names(self) -> list[str]:
        return [meal.name for meal in self.meals]


@dataclass
class MemoryState:
    disliked_meals: dict[str, int]
    previous_plans: list[list[str]]


class ModelBasedReflexAgent:
    """Reflex agent that uses old choices."""

    def __init__(self, memory: MemoryState):
        self.memory = memory

    def remove_disliked_meals(self, meals: list[Meal]) -> list[Meal]:
        return [meal for meal in meals if self.memory.disliked_meals.get(meal.name, 0) < 2]

    def repetition_penalty(self, plan: MealPlan) -> float:
        current_names = set(plan.names())
        penalty = 0.0

        for previous_plan in self.memory.previous_plans:
            overlap = len(current_names.intersection(previous_plan))
            if overlap == len(plan.meals):
                penalty += 35.0
            else:
                penalty += overlap * 4.0

        for meal in plan.meals:
            penalty += self.memory.disliked_meals.get(meal.name, 0) * 18.0

        return penalty


def demo_meals() -> list[Meal]:
    return [
        Meal("Turkey Quinoa Bowl"),
        Meal("Salmon with Potatoes"),
        Meal("Green Salad with Grilled Chicken"),
        Meal("Boiled Eggs Snack"),
    ]


def demo_memory() -> MemoryState:
    return MemoryState(
        disliked_meals={"Salmon with Potatoes": 2},
        previous_plans=[["Turkey Quinoa Bowl", "Green Salad with Grilled Chicken"]],
    )


def main() -> None:
    agent = ModelBasedReflexAgent(demo_memory())
    meals = demo_meals()
    filtered = agent.remove_disliked_meals(meals)
    plan = MealPlan(filtered[:3])

    print("Model based reflex")
    print("Before:", ", ".join(meal.name for meal in meals))
    print("After:", ", ".join(meal.name for meal in filtered))
    print(f"Repeat penalty: {agent.repetition_penalty(plan)}")


if __name__ == "__main__":
    main()
