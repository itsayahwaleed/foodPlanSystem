from __future__ import annotations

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


class HillClimbingSearch:
    """Local search that moves to the best neighboring meal plan."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels
        self.target_calories = user.target_calories

    def search(self, max_steps: int = 20) -> MealPlan:
        current = self._first_plan()

        for _ in range(max_steps):
            neighbors = self._neighbors(current.meals)
            if not neighbors:
                break

            best_neighbor = min(neighbors, key=self._score)
            if self._score(best_neighbor) >= self._score(current.meals):
                break

            current = MealPlan(best_neighbor, self._score(best_neighbor))

        return current

    def _first_plan(self) -> MealPlan:
        meals = [self._meals_for_category(category)[0] for category in self.levels]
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
    plan = HillClimbingSearch(demo_meals(), ["breakfast", "lunch", "dinner", "snack"], demo_user()).search()

    print("Hill-climbing search")
    print(
        f"- {plan.names()} | calories={plan.total_calories} | "
        f"health={plan.average_health_score:.1f} | score={plan.score}"
    )


if __name__ == "__main__":
    main()
