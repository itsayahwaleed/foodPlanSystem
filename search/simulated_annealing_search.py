from __future__ import annotations

import math
import random
from dataclasses import dataclass

try:
    from .uniform_cost_search import Meal, User, demo_meals, demo_user, is_ok_for_user
except ImportError:
    from uniform_cost_search import Meal, User, demo_meals, demo_user, is_ok_for_user


@dataclass(frozen=True)
class MealPlan:
    meals: list[Meal]
    score: float

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    def names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class SimulatedAnnealingSearch:
    """Local search that sometimes accepts worse plans while temperature is high."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels
        self.target_calories = user.target_calories
        self.random = random.Random(7)

    def search(self, max_steps: int = 50, temperature: float = 100.0, cooling: float = 0.90) -> MealPlan:
        current = self._random_plan()
        best = current

        for _ in range(max_steps):
            if temperature <= 0.01:
                break

            next_plan = MealPlan(self._random_neighbor(current.meals), 0.0)
            next_plan = MealPlan(next_plan.meals, self._score(next_plan.meals))
            difference = next_plan.score - current.score

            if difference < 0 or self.random.random() < math.exp(-difference / temperature):
                current = next_plan

            if current.score < best.score:
                best = current

            temperature *= cooling

        return best

    def _random_plan(self) -> MealPlan:
        meals = [self.random.choice(self._meals_for_category(category)) for category in self.levels]
        return MealPlan(meals, self._score(meals))

    def _random_neighbor(self, plan: list[Meal]) -> list[Meal]:
        index = self.random.randrange(len(self.levels))
        category = self.levels[index]
        choices = [meal for meal in self._meals_for_category(category) if meal != plan[index]]

        if not choices:
            return plan

        new_plan = list(plan)
        new_plan[index] = self.random.choice(choices)
        return new_plan

    def _meals_for_category(self, category: str) -> list[Meal]:
        return sorted(
            [meal for meal in self.meals if meal.category == category],
            key=lambda meal: (-meal.healthy_score, meal.calories),
        )

    def _score(self, plan: list[Meal]) -> float:
        calorie_gap = abs(self.target_calories - sum(meal.calories for meal in plan))
        health_penalty = sum(100 - meal.healthy_score for meal in plan)
        sugar_penalty = max(0, sum(meal.sugar for meal in plan) - 45) * 2
        return round(calorie_gap + health_penalty + sugar_penalty, 2)


def main() -> None:
    plan = SimulatedAnnealingSearch(demo_meals(), ["breakfast", "lunch", "dinner", "snack"], demo_user()).search()

    print("Simulated annealing search")
    print(
        f"- {plan.names()} | calories={plan.total_calories} | "
        f"health={plan.average_health_score:.1f} | score={plan.score}"
    )


if __name__ == "__main__":
    main()
