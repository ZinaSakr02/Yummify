"""
recipe_tool.py

kNN recipe recommender used as a tool by the agent (Qwen via Groq).

Files needed in the Artifacts folder (created once from the notebook):
    Artifacts/recipes_light.pkl   recipes table without the embedding columns
    Artifacts/E.npy               embeddings matrix (recipes + ingredients), same row order

Install:
    pip install sentence-transformers scikit-learn pandas numpy

Used by my_llm.py (the agent). Run this file directly to test the recommender only:
    python recipe_tool.py
"""

import json
import joblib
import os
import re

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer


# Settings (the required files)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Artifacts", "recipes_light.pkl")
EMBEDDINGS_PATH = os.path.join(BASE_DIR, "Artifacts", "E.npy")
KNN_PATH = os.path.join(BASE_DIR, "Artifacts", "knn.pkl")

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"


# Loading the data and the embeddings
data = pd.read_pickle(DATA_PATH).reset_index(drop=True)
E = np.load(EMBEDDINGS_PATH).astype("float32")
assert len(data) == len(E), "data and embeddings must have the same number of rows"

knn = joblib.load(KNN_PATH)
if knn.n_samples_fit_ != len(data) or knn.n_features_in_ != E.shape[1]:
    raise ValueError("knn.pkl must match recipes_light.pkl and E.npy")

# lowercase text columns, prepared once so every search is fast
title_lower = data["recipe_title"].str.lower()
ingredients_lower = data["ingredients_raw"].str.lower()

embedding_model = SentenceTransformer(EMBEDDING_MODEL)


# Some helper functions
def singular(word):
    """tomatoes -> tomato, berries -> berry, eggs -> egg"""
    word = word.lower().strip()
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith("oes"):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


ingredient_catalog = set()
for raw_ingredients in data["ingredients_raw"]:
    for recipe_ingredient in json.loads(raw_ingredients):
        words = re.findall(r"[^\W_]+", recipe_ingredient.casefold())
        for start in range(len(words)):
            for end in range(start + 1, len(words) + 1):
                phrase = tuple(words[start:end])
                ingredient_catalog.add(phrase)
                ingredient_catalog.add(tuple(singular(word) for word in phrase))


def is_known_ingredient(ingredient):
    words = tuple(re.findall(r"[^\W_]+", ingredient.casefold()))
    return words in ingredient_catalog or tuple(singular(word) for word in words) in ingredient_catalog


def to_bool(value):
    """The LLM may send true / "true" / None."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        if value.lower() == "true":
            return True
        if value.lower() == "false":
            return False
    return None


def clean_choice(value, allowed):
    """Keep the value only if it is one of the allowed words."""
    if isinstance(value, str) and value.strip().lower() in allowed:
        return value.strip().lower()
    return None


# The Recommender 
def recommend_recipes(user_request, n=10, fetch=200):
    title = user_request.get("recipe_title")
    ingredients = list(user_request.get("ingredients") or [])
    main_ingredient = user_request.get("main_ingredient")
    if main_ingredient and main_ingredient not in ingredients:
        ingredients.append(main_ingredient)

    if title and not (title_lower == title.lower()).any():
        return data.iloc[0:0].copy()

    # 1- Building the query vector
    query = None
    if title:
        same = data.index[title_lower == title.lower()]
        if len(same) > 0:                      # recipe exists: use its own vector
            query = E[same[0]].reshape(1, -1)

    if query is None and (title or ingredients):
        ingredients_text = ", ".join(ingredients)
        recipe_vec = embedding_model.encode(title or ingredients_text, normalize_embeddings=True)
        ingredients_vec = embedding_model.encode(ingredients_text or title, normalize_embeddings=True)
        query = np.hstack([recipe_vec, ingredients_vec]).reshape(1, -1).astype("float32")

    # 2- Retrieving many neighbours (will filter afterwards)
    if query is not None:
        distances, indices = knn.kneighbors(query, n_neighbors=fetch)
        results = data.iloc[indices[0]].copy()
        results["similarity_distance"] = distances[0]
    else:   # nothing to search on: start from the top rated recipes
        results = data.sort_values("Rating Value", ascending=False).head(fetch).copy()
        results["similarity_distance"] = 0.0

    # Ensuring that the recipe the user asked "similar to" is not returned
    if title:
        results = results[title_lower.loc[results.index] != title.lower()]

    # 3- Applying strict filters
    if user_request.get("vegetarian") is True:
        results = results[results["is_vegetarian"]]

    if user_request.get("halal") is True:
        results = results[results["is_halal"]]

    # 4- Soft scores: ingredients and preferences
    text = ingredients_lower.loc[results.index]
    results["ingredient_matches"] = 0
    for ingredient in ingredients:
        results["ingredient_matches"] += text.str.contains(singular(ingredient), regex=False).astype(int)

    results["pref_matches"] = 0
    for column, key in [("total_time_category", "time"),
                        ("difficulty", "difficulty"),
                        ("health_level", "health")]:
        if user_request.get(key):
            results["pref_matches"] += (results[column] == user_request[key]).astype(int)

    # 5- Sort and return
    results = results.sort_values(
        ["ingredient_matches", "pref_matches", "similarity_distance"],
        ascending=[False, False, True]
    )
    return results.drop_duplicates("recipe_title").head(n)


def recipes_for_llm(results):
    """Small, JSON friendly output for the main model."""
    recipes = []
    for index, row in results.iterrows():
        description = str(row["description"])
        if len(description) > 200:
            description = description[:200] + "..."
        recipes.append({
            "recipe_id": int(index),
            "title": row["recipe_title"],
            "description": description,
            "ingredients": json.loads(row["ingredients_raw"]),
            "directions": json.loads(row["directions_raw"]),
            "time": row["total_time_category"],
            "difficulty": row["difficulty"],
            "health": row["health_level"],
            "vegetarian": bool(row["is_vegetarian"]),
            "halal": bool(row["is_halal"]),
            "ingredients_matched": int(row["ingredient_matches"]),
        })
    return recipes


# The tool and the agent call
def find_recipes(ingredients=None, main_ingredient=None, recipe_title=None,
                 time=None, difficulty=None, health=None,
                 vegetarian=None, halal=None):

    if isinstance(ingredients, str):
        ingredients = [ingredients]
    ingredients = [i.strip().lower() for i in (ingredients or []) if isinstance(i, str) and i.strip()]

    user_request = {
        "recipe_title": recipe_title.strip() if isinstance(recipe_title, str) and recipe_title.strip() else None,
        "ingredients": ingredients,
        "main_ingredient": main_ingredient.strip().lower() if isinstance(main_ingredient, str) and main_ingredient.strip() else None,
        "time": clean_choice(time, ["fast", "medium", "slow"]),
        "difficulty": clean_choice(difficulty, ["easy", "medium", "hard"]),
        "health": clean_choice(health, ["healthy", "moderate", "unhealthy"]),
        "vegetarian": to_bool(vegetarian),
        "halal": to_bool(halal),
    }

    requested_ingredients = list(ingredients)
    if user_request["main_ingredient"] and user_request["main_ingredient"] not in requested_ingredients:
        requested_ingredients.append(user_request["main_ingredient"])
    unknown_ingredients = [
        ingredient for ingredient in requested_ingredients
        if not is_known_ingredient(ingredient)
    ]
    if unknown_ingredients:
        quoted_ingredients = ", ".join(
            '"{}"'.format(ingredient) for ingredient in unknown_ingredients
        )
        return {
            "count": 0,
            "recipes": [],
            "unknown_ingredients": unknown_ingredients,
            "message": (
                "I couldn't recognize {} as an ingredient in my recipe data. "
                "It may be misspelled or not listed in the catalog. Could you check "
                "the spelling or describe the ingredient?"
            ).format(quoted_ingredients),
            "note": (
                "Respond in the user's language using the message above, translating it "
                "if needed. Name the unrecognized ingredient(s), say they may be "
                "misspelled or absent from the catalog, and ask the user to check the "
                "spelling or describe them. Do not say to try again later or silently "
                "replace an ingredient."
            ),
        }

    results = recommend_recipes(user_request)
    recipes = recipes_for_llm(results)

    if len(recipes) == 0:
        return {"count": 0, "recipes": [],
                "note": (
                    "No recipe matched in the catalog. Do not invent an exact recipe for "
                    "an unfamiliar or custom title. For substitutions or modifications "
                    "to a recognizable, well-known recipe, you may still help using "
                    "general culinary knowledge and clearly label it as an adaptation."
                )}
    return {"count": len(recipes), "recipes": recipes}


# Description of the tool for the LLM
recipe_tool_schema = {
    "type": "function",
    "function": {
        "name": "find_recipes",
        "description": (
            "Search the recipe database and return catalog recipes for recommendations or lookups. "
            "Do not use this tool solely for substitutions or modifications to a recognizable, "
            "well-known recipe; answer those using general culinary knowledge. "
            "Only fill a parameter if the user explicitly said it, never invent preferences."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "ingredients": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Ingredients the user mentioned. Translate to English only when confident; otherwise preserve the user's exact word so it can be checked, e.g. ['pasta', 'tomato']."
                },
                "main_ingredient": {
                    "type": "string",
                    "description": "The main ingredient if mentioned. Translate to English only when confident; otherwise preserve the user's exact word."
                },
                "recipe_title": {
                    "type": "string",
                    "description": "Only if the user names a specific recipe, e.g. 'Pasta Carbonara'. In English."
                },
                "time": {
                    "type": "string",
                    "enum": ["fast", "medium", "slow"],
                    "description": "Cooking time preference. fast = quick recipes."
                },
                "difficulty": {
                    "type": "string",
                    "enum": ["easy", "medium", "hard"],
                    "description": "Difficulty preference."
                },
                "health": {
                    "type": "string",
                    "enum": ["healthy", "moderate", "unhealthy"],
                    "description": "The health level the user wants."
                },
                "vegetarian": {
                    "type": "boolean",
                    "description": "true only if the user explicitly asks for vegetarian food."
                },
                "halal": {
                    "type": "boolean",
                    "description": "true only if the user explicitly asks for halal food."
                }
            },
            "required": []
        }
    }
}


# 6- Applying quick checks (no LLM)
def run_checks():
    tests = [
        {"ingredients": ["pasta", "tomatoes"]},
        {"recipe_title": "Pasta Carbonara"},
        {"recipe_title": "Spaghetti Carbonara"},
        {"ingredients": ["pasta"], "difficulty": "easy", "health": "healthy", "halal": True},
        {"ingredients": ["chicken", "rice"], "vegetarian": True},
        {"time": "fast", "health": "healthy"},
    ]

    for request in tests:
        output = find_recipes(**request)
        recipes = output["recipes"]
        print("\nREQUEST:", request)
        print("results:", len(recipes), "/ 10")

        for recipe in recipes:
            print("  -", recipe["title"], "|", recipe["time"], recipe["difficulty"], recipe["health"],
                  "| matched:", recipe["ingredients_matched"])

        # simple checks
        wanted = len(request.get("ingredients", []))
        if wanted:
            full = sum(1 for r in recipes if r["ingredients_matched"] == wanted)
            print("recipes containing ALL ingredients:", full, "/", len(recipes))
        if request.get("vegetarian"):
            print("non vegetarian results:", sum(1 for r in recipes if not r["vegetarian"]))
        if request.get("halal"):
            print("non halal results:", sum(1 for r in recipes if not r["halal"]))


if __name__ == "__main__":
    run_checks()