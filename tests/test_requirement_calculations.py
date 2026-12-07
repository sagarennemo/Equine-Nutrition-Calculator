import pytest

from conftest import make_test_profile
from requirement_calculations import *


@pytest.mark.parametrize(
    "keeper_type, expected",
    [("easy_keeper", 53), ("normal_keeper", 56), ("hard_keeper", 58)],
)
def test_energy_by_keeper_type(ctx, keeper_type, expected):
    result = energy_maintenance(ctx, 500, keeper_type, False)
    assert result == expected


@pytest.mark.parametrize(
    "keeper_type, expected",
    [("easy_keeper", 58), ("normal_keeper", 61), ("hard_keeper", 64)],
)
def test_stallion_energy_addition(ctx, keeper_type, expected):
    result = energy_maintenance(ctx, 500, keeper_type, True)
    assert result == expected


def test_resting_total_energy(ctx):
    profile = make_test_profile()
    result = calc_energy_protein_dm(ctx, profile)
    assert result.maintenance_mj == result.total_mj

# workload_percent=61.8 is not realistic input (the CLI only produces
# integers), but is chosen deliberately so maintenance * (workload/100)
# lands on a value with a decimal remainder — this verifies round()
# behaves as expected rather than truncating.
def test_additional_energy(ctx):
    profile = make_test_profile(workload_percent=61.8)
    result = calc_energy_protein_dm(ctx, profile)
    assert result.additional_mj == 35


@pytest.mark.parametrize(
    "keeper_type, expected",
    [("easy_keeper", 5), ("normal_keeper", 7.5), ("hard_keeper", 10)],
)
def test_dm_recomendation(ctx, keeper_type, expected):
    profile = make_test_profile(keeper_type=keeper_type)
    result = calc_energy_protein_dm(ctx, profile)
    assert result.dry_matter == expected


def test_protein_calculetions(ctx):
    profile = make_test_profile(workload_percent=25)
    result = calc_energy_protein_dm(ctx, profile)
    assert result.total_dcp_g == result.total_mj * 6


def test_energy_protein_req(ctx):
    profile = make_test_profile()
    result = calc_energy_protein_dm(ctx, profile)
    assert result.maintenance_mj == 56
    assert result.additional_mj == 0
    assert result.total_mj == 56
    assert result.total_dcp_g == 336
    assert result.dry_matter == 7.5


@pytest.mark.parametrize(
    "workload, expected",
    [
        (0, ("maintenance", "maintenance", "maintenance")),
        (29, ("lt30", "working_horses", "maintenance")),
        (30, ("30_50", "working_horses", "maintenance")),
        (51, ("50_75", "working_horses", "maintenance")),
        (76, ("75_130", "working_horses", "very_hard_working")),
        (131, ("75_130", "working_horses", "very_hard_working")),
    ],
)
def test_workload(workload, expected):
    result = workload_to_column(workload)
    assert result == expected


def test_macro_mineral_scales_with_workload(ctx):
    profile_rest = make_test_profile()
    profile_work = make_test_profile(workload_percent=75)

    rest_result = calc_micro_nutrients(ctx, profile_rest)
    work_result = calc_micro_nutrients(ctx, profile_work)

    assert rest_result.macrominerals["calcium"] != work_result.macrominerals["calcium"]


def test_micro_mineral_scales_with_workload(ctx):
    profile_rest = make_test_profile()
    profile_work = make_test_profile(workload_percent=75)

    rest_result = calc_micro_nutrients(ctx, profile_rest)
    work_result = calc_micro_nutrients(ctx, profile_work)

    assert rest_result.microminerals["iron"] != work_result.microminerals["iron"]


def test_vitamin_scales_with_workload(ctx):
    profile_rest = make_test_profile()
    profile_work = make_test_profile(workload_percent=76)

    rest_result = calc_micro_nutrients(ctx, profile_rest)
    work_result = calc_micro_nutrients(ctx, profile_work)

    assert rest_result.vitamins["A"] != work_result.vitamins["A"]


@pytest.mark.parametrize(
    "level, expected",
    [("maintenance", 0), ("light", 25), ("moderate", 50), ("hard", 75), ("very_hard", 120)],
)
def test_workload_level_percent(ctx, level, expected):
    assert workload_level_percent(ctx, level) == expected


@pytest.mark.parametrize("level", ["extreme", "description", "advanced"])
def test_unknown_workload_level_raises(ctx, level):
    # "description" is a text field in the dataset's work_factors, not a level
    with pytest.raises(ValueError):
        workload_level_percent(ctx, level)


def test_advanced_workload_percent():
    # 500 kg: 30 min walk + 20 min trot daily = 5 × (0.2 × 3 + 1.3 × 2) = 16 MJ,
    # which is 16 / 56 ≈ 29 % of a 56 MJ maintenance
    assert advanced_workload_percent(500, 56, 30, 20, 7) == 29


def test_advanced_workload_is_spread_over_the_week():
    # The same session on 3.5 days a week gives half the daily energy
    daily = advanced_workload_percent(500, 56, 30, 20, 7)
    half_week = advanced_workload_percent(500, 56, 30, 20, 3.5)
    assert half_week == pytest.approx(daily / 2, abs=1)


def test_advanced_workload_without_training_is_zero():
    assert advanced_workload_percent(500, 56, 30, 20, 0) == 0
    assert advanced_workload_percent(500, 56, 0, 0, 7) == 0


@pytest.mark.parametrize(
    "walk, trot, days",
    [(-1, 20, 3), (30, -5, 3), (30, 20, -1), (30, 20, 8)],
)
def test_advanced_workload_rejects_invalid_input(walk, trot, days):
    with pytest.raises(ValueError):
        advanced_workload_percent(500, 56, walk, trot, days)
