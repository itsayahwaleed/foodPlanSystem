from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UserProfile:
    age: int
    weight_kg: float
    goal: str


@dataclass(frozen=True)
class NutritionGoal:
    target_calories: int


@dataclass(frozen=True)
class Meal:
    name: str
    calories: int
    healthy_score: int
    sugar: int
    sodium: int
    fat: int


@dataclass(frozen=True)
class MealPlan:
    meals: list[Meal]

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def total_sugar(self) -> int:
        return sum(meal.sugar for meal in self.meals)

    @property
    def total_sodium(self) -> int:
        return sum(meal.sodium for meal in self.meals)

    @property
    def total_fat(self) -> int:
        return sum(meal.fat for meal in self.meals)


@dataclass(frozen=True)
class MealPlanningProblem:
    start: str
    actions: list[str]
    goal_check: str
    cost_note: str


class ProblemSolvingAgent:
    """Writes the diet problem as states, actions, and cost."""

    def make_problem(self, user: UserProfile, goal: NutritionGoal) -> MealPlanningProblem:
        return MealPlanningProblem(
            start=f"age={user.age}, weight={user.weight_kg}kg, goal={user.goal}",
            actions=["choose breakfast", "choose lunch", "choose dinner", "optionally choose snack"],
            goal_check=f"plan close to {goal.target_calories} calories",
            cost_note="calorie difference + health penalties",
        )

    @staticmethod
    def plan_cost(plan: MealPlan, target_calories: int) -> float:
        calorie_diff = abs(target_calories - plan.total_calories)
        health_penalty = sum(100 - meal.healthy_score for meal in plan.meals)
        sugar_penalty = max(0, plan.total_sugar - 45) * 2
        sodium_penalty = max(0, plan.total_sodium - 1700) * 0.08
        fat_penalty = max(0, plan.total_fat - 85) * 1.2
        return round(calorie_diff + health_penalty + sugar_penalty + sodium_penalty + fat_penalty, 2)


def demo_plan() -> MealPlan:
    return MealPlan(
        [
            Meal("Eggs with Whole Wheat Toast", 410, 82, 5, 330, 21),
            Meal("Turkey Quinoa Bowl", 560, 90, 5, 360, 17),
            Meal("Green Salad with Grilled Chicken", 480, 90, 5, 280, 28),
            Meal("Boiled Eggs Snack", 160, 82, 1, 125, 11),
        ]
    )


def main() -> None:
    user = UserProfile(age=24, weight_kg=82, goal="weight loss")
    goal = NutritionGoal(target_calories=1700)
    agent = ProblemSolvingAgent()
    problem = agent.make_problem(user, goal)
    cost = agent.plan_cost(demo_plan(), goal.target_calories)

    print("Problem solving")
    print(f"Start: {problem.start}")
    print(f"Actions: {', '.join(problem.actions)}")
    print(f"Goal: {problem.goal_check}")
    print(f"Cost idea: {problem.cost_note}")
    print(f"Plan cost: {cost}")


if __name__ == "__main__":
    main()
