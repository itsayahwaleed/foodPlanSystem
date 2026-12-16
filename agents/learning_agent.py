from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MealPlan:
    meals: list[str]
    total_calories: int
    average_health_score: float


@dataclass
class LearningMemory:
    selected_meals: dict[str, int] = field(default_factory=dict)
    liked_meals: dict[str, int] = field(default_factory=dict)
    disliked_meals: dict[str, int] = field(default_factory=dict)
    previous_plans: list[list[str]] = field(default_factory=list)


class LearningAgent:
    """Keeps simple feedback from the user."""

    def __init__(self, memory: LearningMemory):
        self.memory = memory

    def save_plan(self, plan: MealPlan) -> None:
        for meal_name in plan.meals:
            self.memory.selected_meals[meal_name] = self.memory.selected_meals.get(meal_name, 0) + 1
        self.memory.previous_plans.append(plan.meals)

    def save_feedback(self, liked: list[str], disliked: list[str]) -> None:
        for meal_name in liked:
            clean_name = meal_name.strip()
            if clean_name:
                self.memory.liked_meals[clean_name] = self.memory.liked_meals.get(clean_name, 0) + 1

        for meal_name in disliked:
            clean_name = meal_name.strip()
            if clean_name:
                self.memory.disliked_meals[clean_name] = self.memory.disliked_meals.get(clean_name, 0) + 1

    def check_plan(self, plan: MealPlan, target_calories: int) -> str:
        calorie_gap = abs(plan.total_calories - target_calories)
        if calorie_gap <= 150 and plan.average_health_score >= 80:
            return "good plan"
        if calorie_gap > 350:
            return "calories are far from the goal"
        return "okay plan"


def main() -> None:
    memory = LearningMemory()
    agent = LearningAgent(memory)
    plan = MealPlan(
        meals=[
            "Eggs with Whole Wheat Toast",
            "Turkey Quinoa Bowl",
            "Green Salad with Grilled Chicken",
            "Boiled Eggs Snack",
        ],
        total_calories=1610,
        average_health_score=86.0,
    )

    agent.save_plan(plan)
    agent.save_feedback(
        liked=["Green Salad with Grilled Chicken"],
        disliked=["Protein Date Shake"],
    )

    print("Learning agent")
    print("Selected meals:", memory.selected_meals)
    print("Liked meals:", memory.liked_meals)
    print("Disliked meals:", memory.disliked_meals)
    print("Old plans:", memory.previous_plans)
    print("Check:", agent.check_plan(plan, target_calories=1700))


if __name__ == "__main__":
    main()
