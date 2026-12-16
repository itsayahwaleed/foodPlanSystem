from __future__ import annotations

import random
from dataclasses import dataclass

try:
    from .uniform_cost_search import Meal, User, demo_meals, demo_user, is_ok_for_user
except ImportError:
    from uniform_cost_search import Meal, User, demo_meals, demo_user, is_ok_for_user


@dataclass(frozen=True)
class MealPlan:
    meals: list[Meal]
    fitness: float

    @property
    def total_calories(self) -> int:
        return sum(meal.calories for meal in self.meals)

    @property
    def average_health_score(self) -> float:
        return sum(meal.healthy_score for meal in self.meals) / len(self.meals)

    def names(self) -> str:
        return " | ".join(meal.name for meal in self.meals)


class GeneticAlgorithmSearch:
    """Genetic algorithm with selection, crossover, and mutation."""

    def __init__(self, meals: list[Meal], levels: list[str], user: User):
        self.meals = [meal for meal in meals if is_ok_for_user(meal, user)]
        self.levels = levels
        self.target_calories = user.target_calories
        self.random = random.Random(11)

    def search(self, population_size: int = 6, generations: int = 12, mutation_rate: float = 0.20) -> MealPlan:
        population = [self._random_meals() for _ in range(population_size)]

        for _ in range(generations):
            ranked = sorted(population, key=self._fitness, reverse=True)
            parents = ranked[: max(2, population_size // 2)]
            next_population = parents[:]

            while len(next_population) < population_size:
                parent_a = self.random.choice(parents)
                parent_b = self.random.choice(parents)
                child = self._crossover(parent_a, parent_b)

                if self.random.random() < mutation_rate:
                    child = self._mutate(child)

                next_population.append(child)

            population = next_population

        best = max(population, key=self._fitness)
        return MealPlan(best, self._fitness(best))

    def _random_meals(self) -> list[Meal]:
        return [self.random.choice(self._meals_for_category(category)) for category in self.levels]

    def _crossover(self, parent_a: list[Meal], parent_b: list[Meal]) -> list[Meal]:
        point = self.random.randrange(1, len(self.levels))
        return parent_a[:point] + parent_b[point:]

    def _mutate(self, plan: list[Meal]) -> list[Meal]:
        index = self.random.randrange(len(self.levels))
        new_plan = list(plan)
        new_plan[index] = self.random.choice(self._meals_for_category(self.levels[index]))
        return new_plan

    def _meals_for_category(self, category: str) -> list[Meal]:
        return sorted(
            [meal for meal in self.meals if meal.category == category],
            key=lambda meal: (-meal.healthy_score, meal.calories),
        )

    def _fitness(self, plan: list[Meal]) -> float:
        calorie_gap = abs(self.target_calories - sum(meal.calories for meal in plan))
        health_score = sum(meal.healthy_score for meal in plan)
        sugar_penalty = max(0, sum(meal.sugar for meal in plan) - 45) * 2
        return round(health_score - calorie_gap - sugar_penalty, 2)


def main() -> None:
    plan = GeneticAlgorithmSearch(demo_meals(), ["breakfast", "lunch", "dinner", "snack"], demo_user()).search()

    print("Genetic algorithm search")
    print(
        f"- {plan.names()} | calories={plan.total_calories} | "
        f"health={plan.average_health_score:.1f} | fitness={plan.fitness}"
    )


if __name__ == "__main__":
    main()
