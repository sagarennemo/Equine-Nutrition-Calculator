from ocr.text_extraction import process_all
from difflib import get_close_matches

# The nutrients we want, each with the label keywords that identify its row.
KEYWORDS = [
    "torrsubstans",
    "smältbart",
    "energi",
    "fosfor",
    "kalcium",
    "magnesium",
    "natrium",
    "koppar",
    "zink",
    "mangan",
    "järn"
    ]

# Lookalike words that we don't want, so all words are as accurately matched as possible.
VOCABULARY = KEYWORDS + ["kalium", "råprotein", "svavel", "socker"]

# Words marking rows that mention nutrients but don't hold their values,
# e.g. the ratio row "Kvot smältbart råprotein/omsättbar energi 6.6".
SKIP_WORDS = ["kvot"]


def normalize(word):
    """Lowercase, and treat "rn" as "m".

    OCR often reads the letters r and n next to each other as an m
    (e.g. "Järn" → "Jäm"), so both are compared in their "m" form.
    """
    return word.lower().replace("rn", "m")


# Normalized form → the original word, e.g. "jäm" → "järn"
NORMALIZED_VOCABULARY = {normalize(word): word for word in VOCABULARY}

def is_number(token):
    """True if the token is a number (handles Swedish decimal commas)."""
    try:
        float(token.strip("<>").replace(",", "."))
        return True
    except ValueError:
        return False

def parse_line(line):
    label_parts, numbers = [], []
    for token in line.split():
        if not any(char.isalnum() for char in token):
            continue  # table borders read as "|", stray dashes etc.
        if is_number(token):
            numbers.append(float(token.strip("<>").replace(",",".")))
        elif numbers:
            break  # first non-number after the values: unit or other colums
        else:
            label_parts.append(token)

    return " ".join(label_parts), numbers

def match_nutrient(label):
    words = [normalize(word) for word in label.split()]

    for word in words:
        if get_close_matches(word, SKIP_WORDS, n=1, cutoff=0.75):
            return None

    for word in words:
        matches = get_close_matches(word, list(NORMALIZED_VOCABULARY), n=1, cutoff=0.75)
        if matches:
            original = NORMALIZED_VOCABULARY[matches[0]]
            if original in KEYWORDS:
                return original
    return None

def extract_nutrients(text):
    nutrients = {}
    for line in text.splitlines():
        label, numbers = parse_line(line)
        if not numbers:
            continue
        nutrient = match_nutrient(label)
        if nutrient is None:
            continue
        if nutrient == "torrsubstans":
            if nutrient not in nutrients:
                nutrients[nutrient] = [min(numbers)]
        elif nutrient not in nutrients:
            nutrients[nutrient] = numbers
        else:
            nutrients[nutrient].extend(numbers) 

    return {nutrient: nutrients.get(nutrient) for nutrient in KEYWORDS}     



