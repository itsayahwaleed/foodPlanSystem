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
    cost: float
    heuristic: float

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    @property
    def total_score(self) -> float:
        return self.cost + self.heuristic

    def names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class AStarSearch:
    """A* search using f(n) = g(n) + h(n)."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels
        self.target_calories = user.target_calories

    def search(self, limit: int = 5) -> list[MealPlan]:
        frontier: list[tuple[float, int, list[Meal]]] = []
        serial = count()
        heapq.heappush(frontier, (0.0, next(serial), []))
        plans: list[MealPlan] = []

        while frontier and len(plans) < limit:
            _, _, path = heapq.heappop(frontier)

            if len(path) == len(self.levels):
                plans.append(MealPlan(path, self._cost(path), self._heuristic(path)))
                continue

            next_category = self.levels[len(path)]
            for meal in self._meals_for_category(next_category):
                new_path = path + [meal]
                score = self._cost(new_path) + self._heuristic(new_path)
                heapq.heappush(frontier, (score, next(serial), new_path))

        return plans

    def _meals_for_category(self, category: str) -> list[Meal]:
        return sorted(
            [meal for meal in self.meals if meal.category == category],
            key=lambda meal: (-meal.healthy_score, meal.calories),
        )

    def _cost(self, path: list[Meal]) -> float:
        if not path:
            return 0.0

        partial_target = round(self.target_calories * len(path) / len(self.levels))
        total_calories = sum(meal.calories for meal in path)
        total_sugar = sum(meal.sugar for meal in path)
        total_sodium = sum(meal.sodium for meal in path)
        total_fat = sum(meal.fat for meal in path)
        health_penalty = sum(100 - meal.healthy_score for meal in path)
        calorie_gap = abs(partial_target - total_calories)
        sugar_penalty = max(0, total_sugar - 45) * 2
        sodium_penalty = max(0, total_sodium - 1700) * 0.08
        fat_penalty = max(0, total_fat - 85) * 1.2

        return round(calorie_gap + health_penalty + sugar_penalty + sodium_penalty + fat_penalty, 2)

    def _heuristic(self, path: list[Meal]) -> float:
        estimated_rest = self._best_remaining_meals(path)
        remaining_target = round(self.target_calories * len(estimated_rest) / len(self.levels))
        estimated_calories = sum(meal.calories for meal in estimated_rest)
        estimated_health_penalty = sum(100 - meal.healthy_score for meal in estimated_rest)
        calorie_gap = abs(remaining_target - estimated_calories)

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
    plans = AStarSearch(
        demo_meals(),
        ["breakfast", "lunch", "dinner", "snack"],
        demo_user(),
    ).search()

    print("A* search")
    for plan in plans:
        print(
            f"- {plan.names()} | calories={plan.total_calories} | "
            f"health={plan.average_health_score:.1f} | g={plan.cost} | "
            f"h={plan.heuristic} | f={plan.total_score}"
        )


if __name__ == "__main__":
    main()
