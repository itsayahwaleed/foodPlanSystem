from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Meal:
    name: str
    category: str
    ingredients: list[str]
    calories: int
    sugar: int
    sodium: int
    healthy_score: int


@dataclass(frozen=True)
class User:
    allergies: list[str]
    conditions: list[str]
    goal: str


@dataclass(frozen=True)
class MealPlan:
    meals: list[Meal]

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    def names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class IterativeDeepeningSearch:
    """Runs depth limited search with bigger limits."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels

    def search(self, limit: int = 5) -> list[MealPlan]:
        plans: list[MealPlan] = []

        for depth_limit in range(1, len(self.levels) + 1):
            plans = self._search_with_limit(depth_limit, limit)
            if plans:
                return plans

        return plans

    def _search_with_limit(self, depth_limit: int, limit: int) -> list[MealPlan]:
        stack: list[list[Meal]] = [[]]
        plans: list[MealPlan] = []

        while stack and len(plans) < limit:
            path = stack.pop()

            if len(path) == len(self.levels):
                plans.append(MealPlan(path))
                continue

            if len(path) == depth_limit:
                continue

            next_category = self.levels[len(path)]
            for meal in reversed(self._meals_for_category(next_category)):
                stack.append(path + [meal])

        return plans

    def _meals_for_category(self, category: str) -> list[Meal]:
        return sorted(
            [meal for meal in self.meals if meal.category == category],
            key=lambda meal: (-meal.healthy_score, meal.calories),
        )


def demo_meals() -> list[Meal]:
    return [
        Meal("Eggs with Whole Wheat Toast", "breakfast", ["eggs", "toast", "tomato"], 410, 5, 330, 82),
        Meal("Greek Yogurt Berry Bowl", "breakfast", ["yogurt", "berries"], 300, 14, 90, 91),
        Meal("Turkey Quinoa Bowl", "lunch", ["turkey", "quinoa", "vegetables"], 560, 5, 360, 90),
        Meal("Lentil Soup with Salad", "lunch", ["lentils", "lettuce", "tomato"], 470, 8, 310, 92),
        Meal("Green Salad with Grilled Chicken", "dinner", ["chicken", "lettuce", "cucumber"], 480, 5, 280, 90),
        Meal("Salmon with Potatoes", "dinner", ["salmon", "potatoes"], 620, 4, 260, 89),
        Meal("Boiled Eggs Snack", "snack", ["eggs"], 160, 1, 125, 82),
        Meal("Apple Almond Snack", "snack", ["apple", "almonds"], 210, 18, 2, 84),
    ]


def demo_user() -> User:
    return User(
        allergies=["almonds"],
        conditions=["diabetes"],
        goal="weight loss",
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
    levels = ["breakfast", "lunch", "dinner", "snack"]
    
    plans = IterativeDeepeningSearch(demo_meals(), levels, demo_user()).search()

    print("Iterative deepening search")
    for plan in plans:
        print(f"- {plan.names()} | calories={plan.total_calories} | health={plan.average_health_score:.1f}")


if __name__ == "__main__":
    main()
