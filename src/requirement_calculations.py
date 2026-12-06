import models


def energy_maintenance(ctx, ideal_weight, keeper_type, is_stallion):
    data = ctx.energy_protein
    calc_ideal = ideal_weight**0.75

    calc_maintenance = (
        data["energy_maintenance"]["keeper_type"][keeper_type] * calc_ideal
    )

    maintenance = round(calc_maintenance)

    if is_stallion:
        maintenance = round(calc_maintenance * 1.1)

    return maintenance


def workload_level_percent(ctx, level):
    """Energy increase in percent for a named workload level (e.g. "light" → 25)."""
    if level == "maintenance":
        return 0

    work_factors = ctx.energy_protein["energy_maintenance"]["work_factors"]
    if level not in work_factors or level == "description":
        raise ValueError(f"unknown workload level: {level}")

    return round(work_factors[level] * 100)


def advanced_workload_percent(
    current_weight, maintenance, walk_minutes, trot_canter_minutes, days_per_week
):
    """Energy increase in percent from an exercise routine.

    walk_minutes and trot_canter_minutes are per training day; they are spread
    over the week, so 30 minutes on 3.5 days counts as 15 minutes per day.
    Energy per 10 minutes per 100 kg body weight: 0.2 MJ walking,
    1.3 MJ trot/canter/gallop.
    """
    if walk_minutes < 0 or trot_canter_minutes < 0:
        raise ValueError("training minutes must be 0 or more")
    if not 0 <= days_per_week <= 7:
        raise ValueError("training days must be between 0 and 7")

    walk_per_day = (walk_minutes * days_per_week) / 7
    trot_canter_per_day = (trot_canter_minutes * days_per_week) / 7

    additional_mj = (current_weight / 100) * (
        (0.2 * (walk_per_day / 10)) + (1.3 * (trot_canter_per_day / 10))
    )

    return round((additional_mj / maintenance) * 100)


def calc_energy_protein_dm(ctx, profile):
    ideal_weight = profile.ideal_weight
    is_stallion = profile.is_stallion
    workload = profile.workload_percent
    keeper_type = profile.keeper_type

    data = ctx.energy_protein

    weight_factor_dm = ideal_weight / 100

    dry_matter = data["dry_matter"]["keeper_type"][keeper_type] * weight_factor_dm

    maintenance = energy_maintenance(ctx, ideal_weight, keeper_type, is_stallion)

    additional_energy = round(maintenance * (workload / 100))
    total_energy_need = maintenance + additional_energy
    protein_need = total_energy_need * data["protein"]["grams"]

    return models.EnergyProteinReq(
        maintenance_mj=maintenance,
        additional_mj=additional_energy,
        total_mj=total_energy_need,
        total_dcp_g=protein_need,
        dry_matter=dry_matter,
    )


def workload_to_column(wl):
    if wl == 0:
        return "maintenance", "maintenance", "maintenance"
    elif wl < 30:
        return "lt30", "working_horses", "maintenance"
    elif wl <= 50:
        return "30_50", "working_horses", "maintenance"
    elif wl <= 75:
        return "50_75", "working_horses", "maintenance"
    elif wl <= 130:
        return "75_130", "working_horses", "very_hard_working"
    elif wl > 130:
        return "75_130", "working_horses", "very_hard_working"


def calc_micro_nutrients(ctx, profile):
    wl = profile.workload_percent
    weight_factor = profile.ideal_weight / 100
    macro_col, micro_col, vitamin_col = workload_to_column(wl)

    macro_df = ctx.macro.set_index("mineral")
    micro_df = ctx.micro.set_index("mineral")
    vitamin_df = ctx.vitamins.set_index("vitamin")

    vitamins = (vitamin_df[vitamin_col] * weight_factor).to_dict()
    macro_units = macro_df["unit"].to_dict()
    macro_minerals = (macro_df[macro_col] * weight_factor).to_dict()
    micro_minerals = (micro_df[micro_col] * weight_factor).to_dict()
    micro_units = micro_df["unit"].to_dict()

    return models.MicroNutrients(
        vitamins=vitamins,
        micro_mineral_units=micro_units,
        microminerals=micro_minerals,
        macro_mineral_units=macro_units,
        macrominerals=macro_minerals,
    )
