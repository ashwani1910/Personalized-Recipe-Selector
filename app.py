import streamlit as st
import pandas as pd
from recipe_engine import load_recipes, recommend_recipes

st.set_page_config(page_title="Personalized Recipe Selector", page_icon="🥗", layout="wide")

st.title("🥗 Personalized Recipe Selector Agent")
st.caption("A utility-based AI agent that recommends recipes using preparation time, dietary constraints, calorie limits, and available ingredients.")

recipes = load_recipes()

with st.sidebar:
    st.header("Your preferences")
    ingredients_text = st.text_area(
        "Ingredients in your fridge (comma-separated)",
        "eggs, bread, tomato, onion",
        help="Enter ingredients you already have. The agent prioritizes recipes that use them."
    )
    max_time = st.slider("Maximum preparation time (minutes)", 5, 120, 20, 5)
    calorie_limit = st.number_input("Maximum calories per serving", min_value=100, max_value=1500, value=450, step=50)
    diet = st.selectbox("Dietary preference", ["No restriction", "Vegetarian", "Vegan", "Dairy-free", "Gluten-free", "High-protein"])
    strict_diet = st.checkbox("Treat dietary preference as a strict requirement", value=True)
    min_match = st.slider("Minimum ingredient match (%)", 0, 100, 20, 5)
    top_n = st.slider("Number of recommendations", 1, 10, 5)

ingredients = [x.strip().lower() for x in ingredients_text.split(",") if x.strip()]

if st.button("Find my recipes", type="primary", use_container_width=True):
    if not ingredients:
        st.warning("Enter at least one available ingredient.")
    else:
        results = recommend_recipes(
            recipes=recipes,
            available_ingredients=ingredients,
            max_time=max_time,
            calorie_limit=calorie_limit,
            diet=diet,
            strict_diet=strict_diet,
            min_match=min_match,
            top_n=top_n,
        )
        st.session_state["results"] = results
        st.session_state["search_inputs"] = {
            "ingredients": ingredients, "max_time": max_time,
            "calorie_limit": calorie_limit, "diet": diet
        }

if "results" in st.session_state:
    results = st.session_state["results"]
    inputs = st.session_state["search_inputs"]
    st.subheader("Your recommendations")
    st.write(
        f"Using **{', '.join(inputs['ingredients'])}**, up to **{inputs['max_time']} minutes**, "
        f"and a limit of **{inputs['calorie_limit']} kcal/serving**."
    )
    if results.empty:
        st.info("No recipes matched these settings. Try increasing the time or calorie limit, lowering the ingredient-match threshold, or changing the dietary preference.")
    else:
        for _, row in results.iterrows():
            with st.container(border=True):
                left, right = st.columns([3, 1])
                with left:
                    st.subheader(row["name"])
                    st.write(row["description"])
                    st.write("**Ingredients:** " + ", ".join(row["ingredients"]))
                    st.write("**Instructions:**")
                    for i, step in enumerate(row["instructions"], 1):
                        st.write(f"{i}. {step}")
                with right:
                    st.metric("Utility score", f"{row['utility_score']:.1f}/100")
                    st.metric("Calories", f"{row['calories']} kcal")
                    st.metric("Prep time", f"{row['prep_time']} min")
                    st.metric("Ingredient match", f"{row['ingredient_match']:.0f}%")
                    st.caption("Diet: " + row["diet_label"])
                    st.caption("Protein: " + str(row["protein_g"]) + " g")

        chart_df = results[["name", "utility_score"]].set_index("name")
        st.subheader("Recommendation scores")
        st.bar_chart(chart_df)

        st.download_button(
            "Download recommendations as CSV",
            data=results.drop(columns=["instructions"]).to_csv(index=False).encode("utf-8"),
            file_name="recipe_recommendations.csv",
            mime="text/csv"
        )

with st.expander("How does the utility-based agent decide?"):
    st.markdown("""
    The agent first checks hard constraints (preparation time, calorie limit, and strict diet compatibility).
    It then calculates a weighted utility score for each remaining recipe:

    **Utility = 35% ingredient match + 25% time suitability + 25% calorie suitability + 15% diet preference fit**

    - **Ingredient match:** proportion of recipe ingredients already available.
    - **Time suitability:** higher score for recipes that fit comfortably within the time limit.
    - **Calorie suitability:** higher score when calories are within the requested limit.
    - **Diet fit:** preference compatibility.

    The weights are illustrative and can be adjusted in `recipe_engine.py`. Nutrition values are estimates,
    not medical or laboratory measurements.
    """)
