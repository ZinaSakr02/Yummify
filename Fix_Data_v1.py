import re
import ast 

# Sets and dictionaries
UNITS = {
    "inch", "inches", "piece", "pieces", "cube", "cubes", "cup", "cups",
    "tbsp", "tsp", "tablespoon", "tablespoons", "teaspoon", "teaspoons",
    "oz", "ounce", "ounces", "lb", "lbs", "pound", "pounds", "gram", "grams",
    "g", "kg", "ml", "can", "cans", "package", "packages", "pkg", "jar",
    "clove", "cloves", "slice", "slices", "stick", "sticks", "pinch", "dash",
    "bunch", "head", "sprig", "sprigs", "handful", "large", "small", "medium",
    "whole", "baby", "sweet", "kilogram", "kilograms", "minute", "packet", "bite",
    "square"
}

PREP = {
    "chopped", "diced", "minced", "sliced", "grated", "shredded", "crushed",
    "melted", "softened", "peeled", "fresh", "frozen", "dried", "ground",
    "boneless", "skinless", "cooked", "uncooked", "optional", "divided",
    "finely", "roughly", "thinly", "cut", "into", "of", "and", "or", "for",
    "to", "taste", "plus", "more", "extra", "about", "the", "a", "an", "such",
    "skin", "on", "off", "boneless", "skinless", "bone", "in", "extra",
    "virgin", "smoked", "black", "white", "red", "green", "whole",
    "thick", "thin", "lean", "low", "fat", "free", "reduced", "refrigerated",
    "greek", "dry", "assorted", "rings", "self", "crescent", "unsalted",
    "brown", "style", "active", "all", "thai", "pint", "mexican", "sea",
    "bow", "tie", "mashed", "bell", "fry", "warm", "bar", "sifted", "chilled",
    "jigger", "evaporated", "sifted", "minute", "square", "bite", "rising",
}

NOT_MAIN = {
    "salt", "pepper", "water", "oil", "spray", "cooking", "mayonnaise",
    "ketchup", "mustard", "vinegar", "sugar", "baking", "powder",
    "soda", "vanilla", "extract", "cornstarch", "starch", "syrup", "honey",
    "sauce", "broth", "stock", "bouillon", "seasoning", "spice", "spices",
    "margarine", "cream", "milk", 
    "ice", "cinnamon", "paprika", "cumin", "oregano", "basil", "parsley",
    "thyme", "dressing", "mix", "yeast", "shortening", "zest", "juice", 
    "whole", "on", "pizza", "rosemary", "fryer", "fry",
    "soy", "buffalo", "vegan", "gluten", "maple", "ranch", "cake",
    "yogurt", "sherry", "back", "worcestershire", "fry", "roll", "rising",
    "needed", "purple", "delicata", "purpose", "stew",  
    "goat", "pillsbury", "grand", "creamy", "whipped", "young", "sweetened",
    "warm", "purpose", "puff", "room", "eagle", "boiling", "sifted", "chilled",
    "fluid", "packed", "hot", "heavy", "unsweetened", "prime", "bottle", 
    "breakfast", "dark", "jigger", "grit", "plain", "wonton", "evaporated",
    "sifted", "balsamic", "five", "keto", "persian", "standing",
    "minute", "crisp", "crumbled", "nestle", "cushaw", "strip"
    "contadina", "cheesecake", "organic", "sprinkle", "minute", "square", 
    "tongue", "wild", "amaranth", "sister", "challah", "bite",
    "tightly", "double", "chain", "veggie", "minestrone", "icing"
    "andouille", "caribbean", "deep", "dip", "hawaiian", 
    "punch", "aluminum", "fine", "day", "loaf", "eyed", 
    "untoasted", "crispy", "knot", "little", "cocktail",
    "tiger", "seasoned", "phyllo", "weiner", "blackened", 
    "sparkling", "dutch", "preferably", "alphabet", "rainbow", "brittle",
    "pie" ,"pancake", "brownie", "cookie", "biscuit", "biscotti", "cobbler",
}

IGNORE = {
    "italian", "chinese", "country", "german", "french", "syrian",
    "spanish", "polish", "thai", "mexican", "greek", "persian",
    "caribbean", "hawaiian", "dutch",

    "blue", "red", "green", "yellow", "white", "black", "purple",
    "brussel", "brussels",

    "large", "small", "medium", "baby", "young", "whole", "little",
    "fine", "finely", "thin", "thick", "thinly", "roughly",

    "vegan", "gluten", "keto", "organic", "plain", "creamy",
    "whipped", "sweetened", "unsweetened", "reduced", "low",
    "fat", "free", "unsalted", "seasoned", "smoked", "blackened",
    "crispy", "crisp", "warm", "hot", "cold", "fresh", "frozen",
    "dried", "dry", "refrigerated", "chilled", "evaporated",

    "pillsbury", "contadina", "nestle", "eagle", "grand",
    "sister", "standing", "minute", "active", "self", "rising",
    "purpose", "style", "assorted", "rainbow", "alphabet",
    "veggie", "breakfast", "cocktail", "bottle", "packed",
    "room", "fluid", "double", "deep", "fine", "preferably",
    "untoasted", "tightly", "sprinkle", "five"
}

PROTEINS = {
    "chicken", "meat", "beef", "pork", "lamb", "turkey", "salmon", "tuna",
    "shrimp", "fish", "sausage", "bacon", "ham", "tofu", "egg", "eggs",
    "steak", "cheese", "chalamari", "mozzarella",
    "tilapia", "lobster", "lobster tail", "scallop", "scallops",
    "pecan", "pecans", "almond", "almonds", "walnut", "walnuts",
    "peanut", "peanuts", "cashew", "cashews", "chestnut",
    "chestnuts", "pistachio", "pistachios", "macadamia",
    "hazelnut", "hazelnuts", "pine nut", "pine nuts",
    "brazil nut", "sunflower seed", "pumpkin seed",
    "sesame seed", "chia seed", "flaxseed", "rib",
}

VEGETABLES = {
    "potato", "potatos", "tomato", "tomatoes", "mushroom", "spinach",
    "broccoli", "cauliflower", "zucchini", "carrot", "eggplant",
    "cabbage", "pumpkin", "squash", "corn", "peas", "beans",
    "lentils", "chickpeas", "avocado", "cucumber", "celery", "kale",
    "asparagus", "beet", "sweet potato", "pepper", "onion",
    "shallot", "leek", "latkes", "garlic", "olive",
    "okra", "edamame", "jicama", "tomatillo", "artichoke",
    "olives", "pickle", "pickles", "radish", "turnip", "rutabaga",
    "parsnip", "yam", "taro", "yucca", "yuca", "plantain",
    "tostones", "water chestnut", "chive", "scallion", "green onion",
}

STARCHES = {
    "pasta", "rice", "noodles", "spaghetti", "bread", "tortilla",
    "quinoa", "oats", "couscous", "bulgur", "dough",
    "naan", "bagel", "bagels", "biscuit", "biscuits",
    "pretzel", "pretzels", "focaccia", "flatbread",
    "pita", "pitas", "cracker", "crackers", "breadstick",
    "breadsticks", "bread roll", "rolls", "bun", "buns",
    "baguette", "ciabatta", "crumpet", "crumpets",
    "pizza crust", "pastry", "puff pastry", "phyllo",
    "empanada", "empanadas", "dumpling", "dumplings",
    "pancake", "pancakes", "waffle", "waffles",
    "popcorn", "cornmeal", "grits", "matzah",
    "biscotti", "taralli", "johnnycake",
}

FRUITS = {
    "blueberry", "blueberries", "apple", "apples", "banana", "orange",
    "strawberry", "cherry", "pear", "melon", "watermelon",
    "raspberry", "cranberry", "pineapple", "pomegranate",
    "blackberry", "blackberries", "quince", "mango", "grape",
    "grapes", "date", "dates", "rhubarb", "lime", "lemon",
    "apricot", "apricots", "peach", "peaches", "plum", "plums",
    "fig", "figs", "guava", "kiwi", "papaya", "persimmon",
    "cranberries", "currant", "elderberry", "elderberries",
}

OTHERS = {
    "chocolate", "flour",
    "coffee", "tea", "lemonade", "macchiato", "martini",
    "mojito", "lassi", "salsa", "tapenade", "pesto",
    "fudge", "shortbread", "cobbler", "cheesecake",
    "ice cream", "sorbet", "frosting", "icing",
    "caramel", "marshmallow", "candy", "candies",
    "jam", "jelly", "syrup", "vinaigrette", "dressing",
    "sauce", "brittle", "granola", "muesli", "bark",
    "bionicos", "snow cream", "quince paste",
}

NOT_HALAL = {
    "pork", "bacon", "guanciale", "ham", "lard", "prosciutto", "pancetta", "salami",
    "pepperoni", "chorizo", "gelatin", "gelatine", "wine", "beer", "rum",
    "whiskey", "whisky", "vodka", "brandy", "bourbon", "liqueur", "sherry",
    "champagne", "cognac", "tequila", "gin", "marsala", "mirin", "sake",
    "port wine", "kahlua", "amaretto", "liquor", "amaretto", "eggnog",
    "bourbon", "martini", "mojito", "vermouth", "absinthe", "hard cider",
    "cider", "ale", "lager", "stout", "brandy", "rum extract",
    "pork belly", "pork loin", "pork shoulder", "pork chop",
    "pork chops", "pork ribs", "spare ribs", "baby back ribs",
    "pork sausage", "pork mince", "ground pork",
    "blood sausage", "black pudding", "liverwurst",
}


NON_VEG = {
    "chicken", "beef", "pork", "bacon", "ham", "sausage", "turkey", "lamb",
    "veal", "duck", "steak", "salami", "pepperoni", "prosciutto", "chorizo",
    "fish", "salmon", "tuna", "shrimp", "prawn", "crab", "lobster", "anchovy",
    "anchovies", "sardine", "clam", "oyster", "mussel", "scallop", "squid",
    "gelatin", "gelatine", "lard", "tallow", "suet", "broth", "stock",
    "bouillon", "worcestershire", "fish sauce", "oyster sauce", "meat",
    "hot dog", "ground beef", "mince", "tilapia",
    "venison", "bison", "goat", "rabbit", "wild boar",
    "quail", "pheasant", "cornish hen", "kebab",
    "meatball", "meatloaf", "ribs", "pork ribs",
    "octopus", "cuttlefish", "eel", "walleye", "cod",
    "halibut", "trout", "haddock", "bass", "whitefish",
    "sea bass", "seafood", "fish fillet", "fish roe", "caviar",
}

DIFFICULTY_TO_TIME = {"easy": "fast", "medium": "medium", "hard": "slow"}

# Words that look plural but shouldn't be stemmed
NO_STEM = {"couscous", "hummus", "asparagus", "molasses", "swiss", "octopus"}
IRREGULAR = {"cookies": "cookie", "brownies": "brownie", "smoothies": "smoothie",
             "pies": "pie", "calories": "calorie", "chiles": "chili"}



# Functions
def parse_list(value):

    if isinstance(value, list):
        return value

    if isinstance(value, str):
        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return []

    return []

def clean_ingredient(text):
    t = str(text).lower()
    t = re.sub(r"\([^)]*\)", " ", t) # To remove brackits
    t = t.replace(",", " ")             
    t = re.sub(r"[\d/½¼¾¿.\-–]+", " ", t) # To remover numbers and fractions
    words = re.findall(r"[a-z]+", t)
    words = [w for w in words if w not in UNITS and w not in PREP]
    return words  

def stem(w):
    if w in NO_STEM or len(w) <= 3:
        return w
    if w in IRREGULAR:
        return IRREGULAR[w]
    if w.endswith(("ss", "us", "is")):          # hibiscus, octopus, glass, hummus
        return w
    if w.endswith("ies") and len(w) > 5:        # berries -> berry (but not pies, cookies)
        return w[:-3] + "y"
    if w.endswith(("ches", "shes", "sses", "xes", "zes", "oes")):
        return w[:-2]                           # peaches, radishes, sandwiches, tomatoes
    if w.endswith("s"):
        return w[:-1]
    return w

def normalize(text):
        tokens = re.findall(r"[a-z]+", str(text).lower())
        return " ".join(stem(w) for w in tokens)

def contains_phrase(text, phrase):
        return bool(re.search(r"\b" + re.escape(phrase) + r"\b", text))


EXCLUDED = {normalize(w) for w in NOT_MAIN}

FOOD_GROUPS = (
    {normalize(w) for w in PROTEINS} - EXCLUDED,
    {normalize(w) for w in VEGETABLES} - EXCLUDED,
    {normalize(w) for w in STARCHES} - EXCLUDED,
    {normalize(w) for w in FRUITS} - EXCLUDED,
    {normalize(w) for w in OTHERS} - EXCLUDED,
)

KNOWN_FOODS = set().union(*FOOD_GROUPS)

ALIASES = {
    "meatloaf": "meat", "meatball": "meat", "meatless": None, "hamburger": "beef",
    "cheeseburger": "beef", "burger": "beef", "hotdog": "sausage", "hot dog": "sausage",

    "latke": "potato", "fries": "potato", "russet": "potato", "garnet yam": "sweet potato",
    "sweet potato fries": "potato",

    "chicken nugget": "chicken", "chicken tender": "chicken", "chicken wing": "chicken",
    "chicken breast": "chicken", "chicken thigh": "chicken", "chicken drumstick": "chicken",

    "ground beef": "beef", "beef steak": "beef", "onion ring": "onion",

    "ziti": "pasta", "spaghetti": "pasta",
}

NORMALIZED_ALIASES = {
    normalize(alias): normalize(result) if result else None
    for alias, result in ALIASES.items()
}

def main_ingredient(title, ingredients):

    normalized_title = normalize(title)

    # Checking title aliases first (longest phrase first)
    for alias in sorted(NORMALIZED_ALIASES, key=len, reverse=True):
        if contains_phrase(normalized_title, alias):
            result = NORMALIZED_ALIASES[alias]
            if result:
                return result

    # Matching recognized foods directly in the title
    for food in sorted(KNOWN_FOODS, key=len, reverse=True):
        if contains_phrase(normalized_title, food):
            return food

    # Extracting recognized foods from ingredients
    candidates = []
    for ing in ingredients:
        raw_text = normalize(ing)
        candidates.extend(food for food in KNOWN_FOODS if contains_phrase(raw_text, food))

        cleaned = clean_ingredient(ing)

        words = (cleaned if isinstance(cleaned, list) else re.findall(r"[a-z]+", str(cleaned).lower()))

        candidates.extend(w for word in words if (w := normalize(word)) in KNOWN_FOODS and w not in PREP)

    candidates = list(dict.fromkeys(candidates))

    # To prioritize ingredients also mentioned in the title
    for food in candidates:
        if contains_phrase(normalized_title, food):
            return food

    # To apply group priority
    for group in FOOD_GROUPS:
        for food in candidates:
            if food in group:
                return food

    return "unknown"

def extract_total_minutes(instructions: str):
    text = str(instructions).lower()
    total = 0
    found = False

    # "1 hour 30 minutes" / "1 1/2 hours" / "2 hrs"
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:and a half\s*)?(hours?|hrs?|h)\b", text):
        total += float(m.group(1)) * 60
        found = True

    # "30 minutes" / "15 mins"
    for m in re.finditer(r"(\d+)\s*(?:to|-)?\s*(\d+)?\s*(minutes?|mins?)\b", text):
        low = int(m.group(1))
        high = int(m.group(2)) if m.group(2) else low
        total += (low + high) / 2  
        found = True

    # "overnight" means a long time so:
    if "overnight" in text:
        total += 480
        found = True

    return int(round(total)) if found else None

def extract_total_minutes(instructions):
    text = str(instructions).lower()
    total, found = 0.0, False
    pattern = r"(\d+(?:\.\d+)?)\s*(?:to|-|–|or)?\s*(\d+(?:\.\d+)?)?\s*(hours?|hrs?|minutes?|mins?)\b"
    for m in re.finditer(pattern, text):
        low = float(m.group(1))
        high = float(m.group(2)) if m.group(2) else low
        value = (low + high) / 2
        unit = m.group(3)
        total += value * (60 if unit.startswith("h") else 1)
        found = True
    if "overnight" in text:
        total += 480
        found = True
    return int(round(total)) if found else None

def time_category(minutes):
    if minutes is None:
        return "unknown"
    if minutes <= 30:
        return "fast"
    if minutes <= 60:
        return "medium"
    return "slow"

def _tokens(ingredients):
    text = " ".join(str(i).lower() for i in ingredients)
    return re.findall(r"[a-z]+", text), text

def _has_any(words, tokens, text):
    for w in words:
        if " " in w:
            if w in text:
                return True
        elif w in tokens:
            return True
    return False

def is_vegetarian(ingredients):
    if not ingredients:
        return "unknown"
    tokens, text = _tokens(ingredients)
    return "false" if _has_any(NON_VEG, set(tokens), text) else "true"

def is_halal(ingredients):
    if not ingredients:
        return "unknown"
    tokens, text = _tokens(ingredients)
    return "false" if _has_any(NOT_HALAL, set(tokens), text) else "true"


def rule_based(row):
    ings = parse_list(row["ingredients_raw"])
    mins = extract_total_minutes(row["directions_raw"])
    return {
        "main_ingredient": main_ingredient(row["recipe_title"], ings),
        "total_time_minutes": mins,
        "total_time_category": time_category(mins),
        "is_vegetarian": is_vegetarian(ings),
        "is_halal": is_halal(ings),
    }


def time_from_difficulty(difficulty):
    return DIFFICULTY_TO_TIME.get(str(difficulty).strip().lower(), "unknown")
