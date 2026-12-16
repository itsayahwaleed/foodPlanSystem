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
    heuristic: float

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    def names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class GreedyBestFirstSearch:
    """Greedy best-first search using only a heuristic value."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels
        self.target_calories = user.target_calories

    def search(self, limit: int = 5) -> list[MealPlan]:
        frontier: list[tuple[float, int, list[Meal]]] = []
        serial = count()
        heapq.heappush(frontier, (self._heuristic([]), next(serial), []))
        plans: list[MealPlan] = []

        while frontier and len(plans) < limit:
            _, _, path = heapq.heappop(frontier)

            if len(path) == len(self.levels):
                plans.append(MealPlan(path, self._heuristic(path)))
                continue

            next_category = self.levels[len(path)]
            for meal in self._meals_for_category(next_category):
                new_path = path + [meal]
                heapq.heappush(frontier, (self._heuristic(new_path), next(serial), new_path))

        return plans

    def _meals_for_category(self, category: str) -> list[Meal]:
        return sorted(
            [meal for meal in self.meals if meal.category == category],
            key=lambda meal: (-meal.healthy_score, meal.calories),
        )

    def _heuristic(self, path: list[Meal]) -> float:
        total_calories = sum(meal.calories for meal in path)
        health_penalty = sum(100 - meal.healthy_score for meal in path)
        estimated_rest = self._best_remaining_meals(path)

        estimated_calories = total_calories + sum(meal.calories for meal in estimated_rest)
        estimated_health_penalty = health_penalty + sum(100 - meal.healthy_score for meal in estimated_rest)

        calorie_gap = abs(self.target_calories - estimated_calories)
        return round(calorie_gap + estimated_health_penalty, 2)

    def _best_remaining_meals(self, path: list[Meal]) -> list[Meal]:
        rest: list[Meal] = []
        remaining_levels = self.levels[len(path) :]

        for category in remaining_levels:
            options = self._meals_for_category(category)
            if not options:
                continue
            rest.append(options[0])

        return rest


def main() -> None:
    plans = GreedyBestFirstSearch(
        demo_meals(),
        ["breakfast", "lunch", "dinner", "snack"],
        demo_user(),
    ).search()

    print("Greedy best-first search")
    for plan in plans:
        print(
            f"- {plan.names()} | calories={plan.total_calories} | "
            f"health={plan.average_health_score:.1f} | heuristic={plan.heuristic}"
        )


if __name__ == "__main__":
    main()
