import json
from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).parent / "recipes.json"

def load_recipes():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def normalize(value):
    return str(value).strip().lower()

def diet_compatible(recipe, diet):
    tags = {normalize(tag) for tag in recipe.get("diet_tags", [])}
    if diet == "No restriction":
        return True
    if diet == "Vegetarian":
        return "vegetarian" in tags or "vegan" in tags
    if diet == "Vegan":
        return "vegan" in tags
    if diet == "Dairy-free":
        return "dairy-free" in tags or "vegan" in tags
    if diet == "Gluten-free":
        return "gluten-free" in tags
    if diet == "High-protein":
        return recipe.get("protein_g", 0) >= 20
    return True

def ingredient_match_score(recipe, available):
    recipe_ingredients = {normalize(x) for x in recipe["ingredients"]}
    available_set = {normalize(x) for x in available}
    if not recipe_ingredients:
        return 0.0
    return 100.0 * len(recipe_ingredients & available_set) / len(recipe_ingredients)

def time_score(prep_time, max_time):
    if prep_time > max_time:
        return 0.0
    # A recipe that uses less time scores higher, while still rewarding a close fit.
    return max(0.0, 100.0 * (1 - (prep_time / (max_time * 2))))

def calorie_score(calories, limit):
    if calories > limit:
        return 0.0
    # Best score is for a recipe comfortably under the ceiling.
    return max(0.0, 100.0 * (1 - calories / (limit * 1.5)))

def calculate_utility(recipe, available, max_time, calorie_limit, diet):
    ingredient_score = ingredient_match_score(recipe, available)
    t_score = time_score(recipe["prep_time"], max_time)
    c_score = calorie_score(recipe["calories"], calorie_limit)
    d_score = 100.0 if diet_compatible(recipe, diet) else 0.0
    utility = (
        0.35 * ingredient_score
        + 0.25 * t_score
        + 0.25 * c_score
        + 0.15 * d_score
    )
    return round(utility, 2), round(ingredient_score, 2)

def recommend_recipes(recipes, available_ingredients, max_time, calorie_limit,
                      diet, strict_diet=True, min_match=0, top_n=5):
    ranked = []
    for recipe in recipes:
        compatible = diet_compatible(recipe, diet)
        # Hard constraints: time/calorie limits, plus strict diet if selected.
        if recipe["prep_time"] > max_time or recipe["calories"] > calorie_limit:
            continue
        if strict_diet and not compatible:
            continue

        utility, match = calculate_utility(
            recipe, available_ingredients, max_time, calorie_limit, diet
        )
        if match < min_match:
            continue

        item = dict(recipe)
        item["utility_score"] = utility
        item["ingredient_match"] = match
        item["diet_label"] = ", ".join(recipe.get("diet_tags", [])) or "No tag"
        ranked.append(item)

    ranked.sort(key=lambda x: x["utility_score"], reverse=True)
    return pd.DataFrame(ranked[:top_n])

def estimate_nutrition(recipe):
    return {
        "calories": recipe.get("calories", 0),
        "protein_g": recipe.get("protein_g", 0)
    }
