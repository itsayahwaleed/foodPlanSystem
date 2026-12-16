from __future__ import annotations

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


class LocalBeamSearch:
    """Local beam search keeps the best k meal plans at each step."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels
        self.target_calories = user.target_calories
        self.random = random.Random(3)

    def search(self, beam_width: int = 3, max_steps: int = 10) -> list[MealPlan]:
        beam = [self._random_plan() for _ in range(beam_width)]

        for _ in range(max_steps):
            candidates: list[MealPlan] = []
            for plan in beam:
                candidates.extend(MealPlan(neighbor, self._score(neighbor)) for neighbor in self._neighbors(plan.meals))

            if not candidates:
                break

            next_beam = sorted(candidates, key=lambda plan: plan.score)[:beam_width]
            if next_beam[0].score >= beam[0].score:
                break
            beam = next_beam

        return sorted(beam, key=lambda plan: plan.score)

    def _random_plan(self) -> MealPlan:
        meals = [self.random.choice(self._meals_for_category(category)) for category in self.levels]
        return MealPlan(meals, self._score(meals))

    def _neighbors(self, plan: list[Meal]) -> list[list[Meal]]:
        neighbors: list[list[Meal]] = []

        for index, category in enumerate(self.levels):
            for meal in self._meals_for_category(category):
                if meal == plan[index]:
                    continue
                new_plan = list(plan)
                new_plan[index] = meal
                neighbors.append(new_plan)

        return neighbors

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
    plans = LocalBeamSearch(demo_meals(), ["breakfast", "lunch", "dinner", "snack"], demo_user()).search()

    print("Local beam search")
    for plan in plans:
        print(
            f"- {plan.names()} | calories={plan.total_calories} | "
            f"health={plan.average_health_score:.1f} | score={plan.score}"
        )


if __name__ == "__main__":
    main()
