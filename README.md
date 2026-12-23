# Personalized Recipe Selector

A Streamlit application that recommends recipes based on ingredients available at home, preparation-time limits, calorie limits, and dietary preferences.

## Features

- Enter ingredients you already have.
- Set a maximum preparation time and calorie limit.
- Filter by dietary preference: vegetarian, vegan, dairy-free, gluten-free, or high-protein.
- Choose whether dietary compatibility is a strict requirement.
- Set a minimum ingredient-match percentage and number of recommendations.
- Rank matching recipes with a weighted utility score.
- View recipe instructions and nutrition estimates.
- Compare recommendation scores in a chart.
- Export recommendations to CSV.

## How the recommendation logic works

The application first applies hard constraints:
- Preparation time must not exceed the selected limit.
- Calories per serving must not exceed the selected limit.
- If strict dietary filtering is enabled, the recipe must satisfy the selected diet.

Remaining recipes are ranked using this weighted utility score:

`Utility = 0.35 × ingredient match + 0.25 × time suitability + 0.25 × calorie suitability + 0.15 × dietary fit`

The weights are illustrative and can be adjusted in `recipe_engine.py`. This is a **rule-based, utility-scoring recommendation system**; it does not train a machine-learning model or use an external AI API.

## Tech stack

- Python
- Streamlit
- Pandas
- JSON for the recipe dataset

## Project structure

```text
Personalized-Recipe-Selector/
├── app.py
├── recipe_engine.py
├── recipes.json
├── requirements.txt
├── .gitignore
└── README.md
```

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/Personalized-Recipe-Selector.git
cd Personalized-Recipe-Selector
```

### 2. Create and activate a virtual environment (recommended)

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Start the app

```bash
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`) in the terminal.

## Dataset

The sample dataset is stored in `recipes.json`. It currently contains eight sample recipes. You can add more recipes by following the same JSON structure and providing ingredients, preparation time, calories, protein, dietary tags, and preparation instructions.

## Notes and limitations

- Nutrition figures are sample estimates and should not be treated as medical or laboratory measurements.
- Ingredient matching uses normalized exact text matching. For example, `egg` and `eggs` are currently treated as different ingredients.
- The recommendation weights are configurable, illustrative scoring choices rather than scientifically validated nutrition rankings.
- The app uses a local JSON dataset; it does not currently connect to a live recipe API or user account database.

## Future improvements

- Ingredient synonym matching (for example, `egg` and `eggs`).
- Larger, verified recipe dataset.
- User accounts and saved preferences.
- Recipe images and cuisine filters.
- Automated tests for recommendation rules.

## Author

**Ashwani Yadav**

- GitHub: https://github.com/ashwani1910
- LinkedIn: Add your LinkedIn profile URL here
