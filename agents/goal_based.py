from __future__ import annotations

from dataclasses import dataclass


ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very active": 1.9,
}


@dataclass(frozen=True)
class UserProfile:
    age: int
    weight_kg: float
    height_cm: float
    gender: str
    activity_level: str
    goal: str


@dataclass(frozen=True)
class NutritionGoal:
    bmr: float
    maintenance_calories: int
    target_calories: int
    strategy: str


class GoalBasedAgent:
    """Calculates the user's calorie goal."""

    def make_goal(self, user: UserProfile) -> NutritionGoal:
        if user.gender.strip().lower() in ["male", "m"]:
            bmr = 10 * user.weight_kg + 6.25 * user.height_cm - 5 * user.age + 5
        else:
            bmr = 10 * user.weight_kg + 6.25 * user.height_cm - 5 * user.age - 161

        activity_factor = ACTIVITY_FACTORS.get(user.activity_level.strip().lower(), 1.2)
        maintenance = round(bmr * activity_factor)
        goal = user.goal.strip().lower()

        if goal == "weight loss":
            target = max(1200, maintenance - 500)
            strategy = "calorie deficit for gradual weight loss"
        elif goal == "weight gain":
            target = maintenance + 400
            strategy = "calorie surplus for gradual weight gain"
        else:
            target = maintenance
            strategy = "maintenance calories to keep weight stable"

        return NutritionGoal(round(bmr, 2), maintenance, target, strategy)


def demo_user() -> UserProfile:
    return UserProfile(
        age=24,
        weight_kg=82,
        height_cm=176,
        gender="male",
        activity_level="moderate",
        goal="weight loss",
    )


def main() -> None:
    goal = GoalBasedAgent().make_goal(demo_user())

    print("Goal based")
    print(f"BMR: {goal.bmr}")
    print(f"Normal calories: {goal.maintenance_calories}")
    print(f"Goal calories: {goal.target_calories}")
    print(f"Note: {goal.strategy}")


if __name__ == "__main__":
    main()
