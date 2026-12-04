# Yummify AI

Yummify is a Streamlit recipe assistant. It combines a Groq-hosted language model with a local recipe catalog and a precomputed cosine nearest-neighbor index. The assistant can recommend catalog recipes, answer cooking questions, and suggest adaptations to familiar recipes.

## Features

- Recipe search by title, ingredients, and optional preferences.
- Vegetarian and halal filtering, plus time, difficulty, and health preferences.
- Catalog-backed recipe ingredients and directions.
- Ingredient recognition against the recipe catalog, with a clarification prompt for unrecognized terms.
- General-knowledge substitutions for recognizable recipes, presented as adaptations rather than verified catalog entries.
- English and Arabic and even more languages conversation support.

## Run the app

Run these commands from the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create or update a `.env` file in the project root:

```text
Groq_API_KEY=your_groq_api_key
# Optional; defaults to qwen/qwen3.8-27b
GROQ_MODEL=qwen/qwen3.8-27b
```

Keep API keys private and do not commit them. Start the app with:

```powershell
streamlit run app.py
```

The app calls Groq through the OpenAI-compatible API. The first run may also download the `BAAI/bge-small-en-v1.5` sentence-transformer model. Internet access is needed for these services and downloads.

## How it works

1. [`app.py`](./app.py) provides the Streamlit chat interface and system instructions.
2. [`my_llm.py`](./my_llm.py) sends conversation messages to Groq and handles the model's `find_recipes` tool calls.
3. [`recipe_tools.py`](./recipe_tools.py) validates requested ingredients, embeds search queries, retrieves nearest recipes, applies filters, and returns catalog recipe details.
4. The tool loads the runtime artifacts from `Artifacts/`:
   - `recipes_light.pkl` — recipe rows and display fields.
   - `E.npy` — recipe and ingredient embedding vectors, in the same row order as the recipe data.
   - `knn.pkl` — fitted cosine nearest-neighbor index.

The recipe data and embedding/index artifacts must refer to the same recipes in the same row order. The loader checks that their row and feature counts agree.

## Data preparation

The project includes notebooks for preparing data and building the search index:

- [`Prepare_AdditionalData.ipynb`](./Prepare_AdditionalData.ipynb) reads `Data/dataset.csv` and produces `Data/additional_dataset.csv`. Its notes identify the source as a culinary recipes dataset on [Zenodo](https://zenodo.org/records/15169428).
- [`Prepare_Data.ipynb`](./Prepare_Data.ipynb) prepares and merges the extended recipe data with the additional dataset, then writes `Data/combined_data_final.csv`. Its notes identify the [Extended Recipes Dataset: 64K Dishes on Kaggle](https://www.kaggle.com/datasets/wafaaelhusseini/extended-recipes-dataset-64k) as the main source.
- [`Fix_Data_v1.py`](./Fix_Data_v1.py) contains rule-based helpers for ingredient normalization, main-ingredient extraction, cooking-time categories, and dietary labels.
- [`Build_KNN_Model.ipynb`](./Build_KNN_Model.ipynb) loads `Artifacts/food_dataset_with_embeddings.pkl`, combines recipe and ingredient embeddings, fits the cosine `NearestNeighbors` model, and writes `E.npy`, `recipes_light.pkl`, `knn.pkl`, and `recipes_data.pkl` under `Artifacts/`.

The KNN notebook expects its embedding-enriched input pickle to exist already. The runtime app uses the saved `knn.pkl`; it does not fit the index again. If data or embeddings change, regenerate the index and all row-aligned runtime artifacts together.

## Project layout

```text
.
├── app.py
├── my_llm.py
├── recipe_tools.py
├── Fix_Data_v1.py
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── Data/
│   ├── dataset.csv
│   ├── additional_dataset.csv
│   ├── recipes_extended.csv
│   └── combined_data_final.csv
├── Artifacts/
│   ├── food_dataset_with_embeddings.pkl
│   ├── dataset_with_embeddings.pkl
│   ├── recipes_light.pkl
│   ├── recipes_data.pkl
│   ├── E.npy
│   └── knn.pkl
└── *.ipynb
```

The Streamlit theme and font are configured in `.streamlit/config.toml`. The configured Averia Serif Libre font is fetched from Google Fonts by the browser.

## Quick recipe-tool check

With the required artifacts and Python dependencies installed, run:

```powershell
python recipe_tools.py
```

This runs the module's sample recipe searches; it does not call the language model.
