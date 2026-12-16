from __future__ import annotations

if __package__:
    from .agents.simple_reflex import SimpleReflexAgent, UserProfile, demo_meals
else:
    from agents.simple_reflex import SimpleReflexAgent, UserProfile, demo_meals


def read_list(label: str) -> list[str]:
    value = input(label).strip()
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def main() -> None:
    print("Food Plan AI Assistant")
    print("----------------------")
    print("Example conditions: diabetes, high blood pressure, high cholesterol")
    print("Other supported conditions: heart disease, kidney disease, lactose intolerance, gluten sensitivity")
    print("Example allergies: peanut butter, eggs")
    print("Example goals: weight loss, weight gain, maintenance")
    print()

    health_conditions = read_list("Enter health conditions: ")
    allergies = read_list("Enter allergies: ")
    goal = input("Enter goal: ").strip() or "maintenance"

    user = UserProfile(
        health_conditions=health_conditions,
        allergies=allergies,
        goal=goal,
    )
    allowed, blocked = SimpleReflexAgent().filter_meals(demo_meals(), user)

    print("\nAllowed meals:")
    if allowed:
        for meal in allowed:
            print(f"- {meal.name}")
    else:
        print("- No allowed meals found")

    print("\nBlocked meals:")
    if blocked:
        for meal_name, reasons in blocked.items():
            print(f"- {meal_name}: {'; '.join(reasons)}")
    else:
        print("- No blocked meals")


if __name__ == "__main__":
    main()
