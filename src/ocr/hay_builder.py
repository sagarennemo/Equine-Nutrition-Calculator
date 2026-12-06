import models

# medians of 124 forage samples, Müller 2015
TYPICAL_MICRONUTRIENTS = {"koppar": 4.5, "zink": 21.2, "mangan": 72.1, "järn": 91.6}  # Müller 2015, medians

# Report key (Swedish, as in report_parser.KEYWORDS) → HayAnalysis field.
# "natrium" is not here: it is converted to salt instead.
FIELD_NAMES = {
    "torrsubstans": "dry_matter_pct",
    "energi": "energy_mj_per_kg_dm",
    "smältbart": "digestible_protein_g_per_kg_dm",
    "kalcium": "calcium_g_per_kg_dm",
    "fosfor": "phosphorus_g_per_kg_dm",
    "magnesium": "magnesium_g_per_kg_dm",
    "koppar": "copper_mg_per_kg_dm",
    "zink": "zinc_mg_per_kg_dm",
    "mangan": "manganese_mg_per_kg_dm",
    "järn": "iron_mg_per_kg_dm",
}
# nutrients that must have a value due to hard requirements from the optimiser.
REQUIRED = ["torrsubstans", "energi", "smältbart", "kalcium", "fosfor", "magnesium"]

# Reports give sodium (Na), ut the optimezer works with salt.
# Sodium needs to be converted to salt and 1 g sodium corresponds to 2.54 g salt
NA_TO_SALT = 2.54

def fill_micronutrient_defaults(checked):
    all_missing = True
    for nutrient in TYPICAL_MICRONUTRIENTS:
        if checked[nutrient]["value"] is not None:
            all_missing = False
    
    filled = {}
    for nutrient, entry in checked.items():
        if all_missing and nutrient in TYPICAL_MICRONUTRIENTS:
            filled[nutrient] = {"value": TYPICAL_MICRONUTRIENTS[nutrient],
                                "is_normal": True,
                                "defaulted": True,}
        else:
            filled[nutrient] = {
                "value": entry["value"],
                "is_normal": entry["is_normal"],
                "defaulted": False,
            }
    return filled




def build_hay_analysis(values):
    for nutrient in REQUIRED:
        if values.get(nutrient) is None:
            raise ValueError(f"Missing value for required nutrient: {nutrient}")
    
    fields = {}
    for nutrient, field in FIELD_NAMES.items():
        value = values.get(nutrient)
        if value is None:
            value = 0
        fields[field] = value
    
    sodium = values.get("natrium")
    if sodium is None:
        sodium = 0
    salt = sodium * NA_TO_SALT

    return models.HayAnalysis(**fields, salt_g_per_kg_dm=salt)
    
            

