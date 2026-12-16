from __future__ import annotations

import heapq
from dataclasses import dataclass
from itertools import count


@dataclass(frozen=True)
class Meal:
    name: str
    category: str
    ingredients: list[str]
    calories: int
    healthy_score: int
    sugar: int
    sodium: int
    fat: int


@dataclass(frozen=True)
class User:
    allergies: list[str]
    conditions: list[str]
    goal: str
    target_calories: int


@dataclass(frozen=True)
class MealPlan:
    meals: list[Meal]
    cost: float

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    def names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class UniformCostSearch:
    """Uniform cost search for meal plans."""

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
                plans.append(MealPlan(path, self._cost(path, self.target_calories)))
                continue

            next_category = self.levels[len(path)]
            for meal in self._meals_for_category(next_category):
                new_path = path + [meal]
                partial_target = round(self.target_calories * len(new_path) / len(self.levels))
                heapq.heappush(frontier, (self._cost(new_path, partial_target), next(serial), new_path))

        return plans

    def _meals_for_category(self, category: str) -> list[Meal]:
        return sorted(
            [meal for meal in self.meals if meal.category == category],
            key=lambda meal: (-meal.healthy_score, meal.calories),
        )

    @staticmethod
    def _cost(path: list[Meal], target_calories: int) -> float:
        total_calories = sum(meal.calories for meal in path)
        total_sugar = sum(meal.sugar for meal in path)
        total_sodium = sum(meal.sodium for meal in path)
        total_fat = sum(meal.fat for meal in path)
        unhealthy_penalty = sum(100 - meal.healthy_score for meal in path)
        calorie_gap = abs(target_calories - total_calories)
        sugar_penalty = max(0, total_sugar - 45) * 2
        sodium_penalty = max(0, total_sodium - 1700) * 0.08
        fat_penalty = max(0, total_fat - 85) * 1.2
        return round(calorie_gap + unhealthy_penalty + sugar_penalty + sodium_penalty + fat_penalty, 2)


def demo_meals() -> list[Meal]:
    return [
        Meal("Eggs with Whole Wheat Toast", "breakfast", ["eggs", "toast", "tomato"], 410, 82, 5, 330, 21),
        Meal("Greek Yogurt Berry Bowl", "breakfast", ["yogurt", "berries"], 300, 91, 14, 90, 8),
        Meal("Turkey Quinoa Bowl", "lunch", ["turkey", "quinoa", "vegetables"], 560, 90, 5, 360, 17),
        Meal("Lentil Soup with Salad", "lunch", ["lentils", "lettuce", "tomato"], 470, 92, 8, 310, 12),
        Meal("Green Salad with Grilled Chicken", "dinner", ["chicken", "lettuce", "cucumber"], 480, 90, 5, 280, 28),
        Meal("Salmon with Potatoes", "dinner", ["salmon", "potatoes"], 620, 89, 4, 260, 30),
        Meal("Boiled Eggs Snack", "snack", ["eggs"], 160, 82, 1, 125, 11),
        Meal("Apple Almond Snack", "snack", ["apple", "almonds"], 210, 84, 18, 2, 11),
    ]


def demo_user() -> User:
    return User(
        allergies=["almonds"],
        conditions=["diabetes"],
        goal="weight loss",
        target_calories=1700,
    )


def is_ok_for_user(meal: Meal, user: User) -> bool:
    ingredients = " ".join(meal.ingredients).lower()
    conditions = [condition.lower() for condition in user.conditions]

    for allergy in user.allergies:
        if allergy.lower() in ingredients:
            return False

    if "diabetes" in conditions and meal.sugar > 15:
        return False

    if "high blood pressure" in conditions and meal.sodium > 450:
        return False

    if user.goal.lower() == "weight loss" and meal.calories > 700:
        return False

    return True


def main() -> None:
    plans = UniformCostSearch(
        demo_meals(),
        ["breakfast", "lunch", "dinner", "snack"],
        demo_user(),
    ).search()

    print("Uniform cost search")
    for plan in plans:
        print(
            f"- {plan.names()} | calories={plan.total_calories} | "
            f"health={plan.average_health_score:.1f} | cost={plan.cost}"
        )


if __name__ == "__main__":
    main()
