# Plausible ranges per kg dry matter, used to flag likely OCR misreads.
# Energy and protein: SLU page 26, table 20, (Jansson 2013). Minerals: min-max of 124 forage
# samples (Müller 2015). Full references in README.
PLAUSIBLE_RANGES = {
    "torrsubstans": (1, 100), # a percentage ; logical bound, not from a source
    "energi": (6, 12.5),
    "smältbart": (0, 200),
    "kalcium": (0.1, 26.6),
    "fosfor": (0.1, 6.5),
    "magnesium": (0.02, 4.54),
    "natrium": (0.1, 3.5),
    "koppar": (1.8, 11),
    "järn": (44, 1991),
    "mangan": (12, 364),
    "zink": (13, 96)
}

def in_range(nutrient, value):
   if nutrient not in PLAUSIBLE_RANGES:
       return True # No sources range (e.g. dry matter)
   low, high = PLAUSIBLE_RANGES[nutrient]
   return low <= value <= high

def columns_agree(per_feed, per_dm, dry_matter_pct, tolerance=0.1, rounding=0.05):
    try:
        expected = dry_matter_pct / 100
        actual = per_feed / per_dm
        # rounding: reports print one decimal, so each value can be off by up to 0.05.
        # That matters a lot for 0.2 and barely at all for 9.4.
        allowed = tolerance + rounding / per_feed + rounding / per_dm
        return abs(actual / expected - 1) <= allowed
    except ZeroDivisionError:
        return False
    
def check_nutrients(nutrients):
    found = 0
    with_two = 0

    if nutrients["torrsubstans"] is None:
        dry_matter = None
    else:
        dry_matter = nutrients["torrsubstans"][0]

    for name, values in nutrients.items():
        if name == "torrsubstans" or values is None:
            continue
        found += 1
        if len(values) >= 2:
            with_two += 1
    
    two_columns = with_two > found / 2
    checked = {}
    for nutrient, values in nutrients.items():
        if values is None:
            checked[nutrient] = {"value": None, "is_normal": False}
            continue

        value = max(values)
        is_normal = in_range(nutrient, value)
        if nutrient != "torrsubstans":
            if len(values) >= 2:
                if dry_matter is not None:
                    is_normal = is_normal and columns_agree(min(values), value, dry_matter)
            elif two_columns:
                is_normal = False
        checked[nutrient] = {"value": value, "is_normal": is_normal}
    return checked
