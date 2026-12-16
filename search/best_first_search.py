from __future__ import annotations

import heapq
from dataclasses import dataclass
from itertools import count

try:
    from .uniform_cost_search import Meal, User, demo_meals, demo_user, is_ok_for_user
except ImportError:
    from uniform_cost_search import Meal, User, demo_meals, demo_user, is_ok_for_user


@dataclass(frozen=True)
class MealPlan:
    meals: list[Meal]
    evaluation: float

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    def names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class BestFirstSearch:
    """Best-first search using a simple evaluation function f(n)."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels
        self.target_calories = user.target_calories

    def search(self, limit: int = 5) -> list[MealPlan]:
        frontier: list[tuple[float, int, list[Meal]]] = []
        serial = count()
        heapq.heappush(frontier, (self._evaluate([]), next(serial), []))
        plans: list[MealPlan] = []

        while frontier and len(plans) < limit:
            _, _, path = heapq.heappop(frontier)

            if len(path) == len(self.levels):
                plans.append(MealPlan(path, self._evaluate(path)))
                continue

            next_category = self.levels[len(path)]
            for meal in self._meals_for_category(next_category):
                new_path = path + [meal]
                heapq.heappush(frontier, (self._evaluate(new_path), next(serial), new_path))

        return plans

    def _meals_for_category(self, category: str) -> list[Meal]:
        return sorted(
            [meal for meal in self.meals if meal.category == category],
            key=lambda meal: (-meal.healthy_score, meal.calories),
        )

    def _evaluate(self, path: list[Meal]) -> float:
        if not path:
            return 0.0

        partial_target = round(self.target_calories * len(path) / len(self.levels))
        total_calories = sum(meal.calories for meal in path)
        health_penalty = sum(100 - meal.healthy_score for meal in path)
        calorie_gap = abs(partial_target - total_calories)
        return round(calorie_gap + health_penalty, 2)


def main() -> None:
    plans = BestFirstSearch(demo_meals(), ["breakfast", "lunch", "dinner", "snack"], demo_user()).search()

    print("Best-first search")
    for plan in plans:
        print(
            f"- {plan.names()} | calories={plan.total_calories} | "
            f"health={plan.average_health_score:.1f} | f={plan.evaluation}"
        )


if __name__ == "__main__":
    main()
