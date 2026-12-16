from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Meal:
    name: str
    ingredients: list[str]
    calories: int
    fat: int
    sugar: int
    sodium: int
    healthy_score: int
    tags: list[str]

    def ingredient_text(self) -> str:
        return " ".join(self.ingredients).lower()


@dataclass(frozen=True)
class UserProfile:
    health_conditions: list[str]
    allergies: list[str]
    goal: str

    def conditions(self) -> list[str]:
        return [condition.strip().lower() for condition in self.health_conditions]

    def allergy_terms(self) -> list[str]:
        return [allergy.strip().lower() for allergy in self.allergies]


class SimpleReflexAgent:
    """Simple rules for checking meals."""

    DIABETES_SUGAR_LIMIT = 12
    BLOOD_PRESSURE_SODIUM_LIMIT = 450
    HIGH_SUGAR_LIMIT = 18
    HIGH_SODIUM_LIMIT = 600
    HIGH_FAT_LIMIT = 32
    CHOLESTEROL_FAT_LIMIT = 24
    WEIGHT_LOSS_MEAL_CALORIE_LIMIT = 700
    LOW_HEALTH_SCORE_LIMIT = 50

    def filter_meals(self, meals: list[Meal], user: UserProfile) -> tuple[list[Meal], dict[str, list[str]]]:
        allowed: list[Meal] = []
        blocked: dict[str, list[str]] = {}

        for meal in meals:
            reasons = self._blocking_reasons(meal, user)
            if reasons:
                blocked[meal.name] = reasons
            else:
                allowed.append(meal)

        return allowed, blocked

    def _blocking_reasons(self, meal: Meal, user: UserProfile) -> list[str]:
        reasons: list[str] = []
        ingredients = meal.ingredient_text()
        conditions = user.conditions()

        for allergy in user.allergy_terms():
            if allergy in ingredients:
                reasons.append(f"has allergy item: {allergy}")

        if "diabetes" in conditions and (meal.sugar > self.DIABETES_SUGAR_LIMIT or self._has_sugar_source(meal)):
            reasons.append("too much sugar for diabetes")

        if "high blood pressure" in conditions and (
            meal.sodium > self.BLOOD_PRESSURE_SODIUM_LIMIT or "salt" in ingredients
        ):
            reasons.append("too much salt")

        if "high cholesterol" in conditions and meal.fat > self.CHOLESTEROL_FAT_LIMIT:
            reasons.append("too much fat for high cholesterol")

        if "heart disease" in conditions and (
            meal.fat > self.CHOLESTEROL_FAT_LIMIT or meal.sodium > self.BLOOD_PRESSURE_SODIUM_LIMIT
        ):
            reasons.append("not suitable for heart disease")

        if "kidney disease" in conditions and (
            meal.sodium > self.BLOOD_PRESSURE_SODIUM_LIMIT or self._has_high_protein_source(meal)
        ):
            reasons.append("too much sodium or protein for kidney disease")

        if "lactose intolerance" in conditions and any(term in ingredients for term in ["milk", "yogurt", "cream", "cheese"]):
            reasons.append("contains dairy")

        if "gluten sensitivity" in conditions and any(term in ingredients for term in ["toast", "pasta", "bread", "wheat"]):
            reasons.append("contains gluten")

        if meal.sugar > self.HIGH_SUGAR_LIMIT and "weight gain" not in meal.tags:
            reasons.append("high sugar")

        if meal.sodium > self.HIGH_SODIUM_LIMIT:
            reasons.append("high sodium")

        if meal.fat > self.HIGH_FAT_LIMIT:
            reasons.append("high fat")

        if user.goal.strip().lower() == "weight loss" and meal.calories > self.WEIGHT_LOSS_MEAL_CALORIE_LIMIT:
            reasons.append("too many calories")

        if meal.healthy_score < self.LOW_HEALTH_SCORE_LIMIT:
            reasons.append("low health score")

        return reasons

    @staticmethod
    def _has_sugar_source(meal: Meal) -> bool:
        return any(term in meal.ingredient_text() for term in ["honey", "dates", "syrup", "sugar"])

    @staticmethod
    def _has_high_protein_source(meal: Meal) -> bool:
        return any(term in meal.ingredient_text() for term in ["chicken", "turkey", "salmon", "eggs"])


def demo_meals() -> list[Meal]:
    return [
        Meal("Eggs with Whole Wheat Toast", ["eggs", "toast", "tomato"], 410, 21, 5, 330, 82, ["high protein"]),
        Meal("Peanut Butter Smoothie", ["peanut butter", "banana", "honey"], 560, 27, 34, 240, 55, ["weight gain"]),
        Meal("Chicken with Brown Rice", ["chicken", "brown rice", "broccoli", "salt"], 590, 16, 4, 520, 87, []),
        Meal("Pasta with Cream Sauce", ["pasta", "cream", "butter", "salt"], 780, 38, 9, 830, 48, ["high calorie"]),
        Meal("Green Salad with Grilled Chicken", ["chicken", "lettuce", "cucumber"], 480, 28, 5, 280, 90, []),
    ]


def demo_user() -> UserProfile:
    return UserProfile(
        health_conditions=["diabetes", "high blood pressure", "high cholesterol"],
        allergies=["peanut butter"],
        goal="weight loss",
    )


def main() -> None:
    allowed, blocked = SimpleReflexAgent().filter_meals(demo_meals(), demo_user())

    print("Simple reflex")
    print("\nAllowed:")
    for meal in allowed:
        print(f"- {meal.name}")

    print("\nBlocked:")
    for meal_name, reasons in blocked.items():
        print(f"- {meal_name}: {'; '.join(reasons)}")


if __name__ == "__main__":
    main()
