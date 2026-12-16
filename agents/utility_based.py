from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Meal:
    name: str
    calories: int
    protein: int
    carbs: int
    fat: int
    sugar: int
    sodium: int
    healthy_score: int
    cost: int
    tags: list[str]


@dataclass
class MealPlan:
    name: str
    meals: list[Meal]
    score: float = 0.0

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def total_protein(self) -> int:
        return sum(meal.protein for meal in self.meals)

    @property
    def total_carbs(self) -> int:
        return sum(meal.carbs for meal in self.meals)

    @property
    def total_fat(self) -> int:
        return sum(meal.fat for meal in self.meals)

    @property
    def total_sugar(self) -> int:
        return sum(meal.sugar for meal in self.meals)

    @property
    def total_sodium(self) -> int:
        return sum(meal.sodium for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    def meal_names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class UtilityBasedAgent:
    """Chooses the best plan using a score."""

    def __init__(self, target_calories: int, preferences: list[str], disliked_meals: dict[str, int]):
        self.target_calories = target_calories
        self.preferences = [preference.lower() for preference in preferences]
        self.disliked_meals = disliked_meals

    def score_plan(self, plan: MealPlan) -> float:
        calorie_diff = abs(self.target_calories - plan.total_calories)
        calorie_points = max(0.0, 100.0 - calorie_diff / 12.0)
        balance_points = self._balance_score(plan)
        preference_points = self._preference_score(plan)
        cost_penalty = sum(meal.cost for meal in plan.meals) * 1.5
        dislike_penalty = sum(self.disliked_meals.get(meal.name, 0) * 18.0 for meal in plan.meals)

        total_score = (
            plan.average_health_score * 0.35
            + calorie_points * 0.30
            + balance_points * 0.20
            + preference_points
            - cost_penalty
            - dislike_penalty
        )
        plan.score = round(total_score, 2)
        return plan.score

    def choose_best_plan(self, plans: list[MealPlan]) -> MealPlan:
        for plan in plans:
            self.score_plan(plan)
        return max(plans, key=lambda plan: plan.score)

    def _preference_score(self, plan: MealPlan) -> float:
        score = 0.0
        for meal in plan.meals:
            meal_text = f"{meal.name} {' '.join(meal.tags)}".lower()
            for preference in self.preferences:
                if preference in meal_text:
                    score += 8.0
        return score

    @staticmethod
    def _balance_score(plan: MealPlan) -> float:
        protein_ratio = plan.total_protein * 4 / plan.total_calories
        carb_ratio = plan.total_carbs * 4 / plan.total_calories
        fat_ratio = plan.total_fat * 9 / plan.total_calories

        score = 100.0
        score -= abs(0.25 - protein_ratio) * 130
        score -= abs(0.45 - carb_ratio) * 90
        score -= abs(0.30 - fat_ratio) * 90
        score -= max(0, plan.total_sugar - 45) * 0.8
        score -= max(0, plan.total_sodium - 1600) * 0.02
        return max(0.0, min(100.0, score))


def demo_plans() -> list[MealPlan]:
    eggs = Meal("Eggs with Whole Wheat Toast", 410, 24, 32, 21, 5, 330, 82, 2, ["high protein"])
    turkey = Meal("Turkey Quinoa Bowl", 560, 44, 54, 17, 5, 360, 90, 3, ["high protein"])
    chicken_salad = Meal("Green Salad with Grilled Chicken", 480, 41, 18, 28, 5, 280, 90, 3, ["low carb"])
    boiled_eggs = Meal("Boiled Eggs Snack", 160, 13, 1, 11, 1, 125, 82, 1, ["high protein"])
    lentils = Meal("Lentil Soup with Salad", 470, 24, 65, 12, 8, 310, 92, 1, ["vegetarian"])
    peppers = Meal("Chickpea Stuffed Peppers", 510, 20, 78, 13, 11, 390, 88, 2, ["vegetarian"])

    return [
        MealPlan("Plan A", [eggs, turkey, chicken_salad, boiled_eggs]),
        MealPlan("Plan B", [eggs, lentils, peppers, boiled_eggs]),
        MealPlan("Plan C", [eggs, turkey, peppers, boiled_eggs]),
    ]


def main() -> None:
    agent = UtilityBasedAgent(
        target_calories=1700,
        preferences=["chicken", "high protein"],
        disliked_meals={"Chickpea Stuffed Peppers": 1},
    )
    plans = demo_plans()
    best_plan = agent.choose_best_plan(plans)

    print("Utility based")
    for plan in plans:
        print(f"{plan.name}: score={plan.score}, calories={plan.total_calories}, meals={plan.meal_names()}")
    print(f"\nBest: {best_plan.name}")


if __name__ == "__main__":
    main()
