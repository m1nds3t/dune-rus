"""Label requirements in the staged Russian build, never in the Workshop copy."""
from pathlib import Path

from .loc_reader import ROOT, entries

EP3 = "decisions/dlc_decisions/ep_3/"
SAND = "NOT = { location.county ?= { has_variable = dune_open_sand } }"
HOUSE = "NOT = { has_variable = dune_is_house_title }"
EXILE = "NOT = { has_character_flag = dune_cast_out }"

# Exact anchors for 0.24.010. Stop on upstream drift rather than annotate a
# similarly named condition in an effect, AI check or another decision.
RULES = {
    "decisions/zz_dune_prophecy_decisions": [
        (9, "dune_claimant_has_sign_trigger = yes", "prophecy_sign"),
        (9, "dune_can_be_claimant_trigger = yes", "prophecy_eligible"),
        (31, "NOT = { has_character_flag = dune_claim_discredited }", "claim_valid"),
    ],
    "decisions/zz_dune_cast_out_decision": [
        (10, "dune_cast_out_return_open_trigger = yes", "return_open"),
    ],
    "character_interactions/zz_dune_naib_challenge_interaction": [(32, EXILE, "not_exiled")],
    "character_interactions/zz_dune_support_candidacy_override": [(61, HOUSE, "not_house")],
    EP3 + "06_ep3_laamp_decisions": [(1554, SAND, "outside_sand"), (2879, SAND, "outside_sand")],
    EP3 + "zz_dune_suppress_flavour_decisions": [(51, SAND, "outside_sand")],
    "domiciles/types/zz_dune_domicile_types": [
        (913, "has_character_flag = dune_exiled_house", "exiled_house"),
    ],
    "scripted_triggers/zz_dune_ambient_spice_triggers": [
        (8, "capital_county = { has_variable = dune_eco_desert }", "arrakis_seat"),
    ],
    "scripted_triggers/zz_dune_fedaykin_triggers": [(12, EXILE, "not_exiled")],
    "scripted_triggers/zz_dune_fief_contest_triggers": [(144, HOUSE, "not_house")],
    "scripted_triggers/zz_dune_judge_triggers": [
        (71, "has_character_flag = dune_under_judge_ban", "judge_ban"),
    ],
    "scripted_triggers/zz_dune_ls_enforce_triggers": [
        (74, "has_character_flag = dune_ls_enforcement_licensed", "enforcement"),
    ],
    "scripted_triggers/zz_dune_ls_hostage_triggers": [
        (41, "NOT = { has_character_flag = dune_ls_hostage }", "not_hostage"),
        (82, "has_character_flag = dune_ls_hostage", "hostage"),
    ],
    "scripted_triggers/zz_dune_pup_action_triggers": [
        (74, "NOT = { has_character_flag = dune_ls_docket_cooldown }", "may_table"),
        (75, "NOT = { has_character_flag = dune_sanction_vote_suspended }", "may_vote"),
    ],
    "scripted_triggers/zz_dune_rank_petition_triggers": [
        (26, "NOT = { has_character_flag = dune_elevation_recently_contributed }", "pledge_ready"),
    ],
    "scripted_triggers/zz_dune_restore_triggers": [
        (52, "NOT = { has_variable = dune_is_tupile_hold }", "not_tupile"),
        (53, HOUSE, "not_house"),
    ],
    "scripted_triggers/zz_dune_reveal_triggers": [
        (21, "has_variable = dune_fremen_estimate", "estimate"),
    ],
}


def add_sign_tooltips(mod: Path, stage: Path) -> None:
    if stage.resolve().is_relative_to(mod.resolve()):
        raise ValueError("Build outside Workshop")
    ui = ROOT / "localization/replace/russian/dune_ru_interface_l_russian.yml"
    keys = {k for _, k, _, text in entries(ui, True) if text.strip()}
    outputs = {}
    for name, rules in RULES.items():
        relative = Path("common") / (name + ".txt")
        original = (mod / relative).read_bytes()
        lines = original.splitlines(keepends=True)
        wrappers = []
        for number, condition, label in rules:
            key = "dune_ru_" + label + "_tt"
            raw = condition.encode("ascii")
            code = lines[number - 1].split(b"#", 1)[0] if number <= len(lines) else b""
            if key not in keys or code.count(raw) != 1:
                raise ValueError(f"{relative}:{number}: verify {key} against Workshop")
            wrapper = b"custom_tooltip = { text = " + key.encode("ascii") + b" " + raw + b" }"
            lines[number - 1] = lines[number - 1].replace(raw, wrapper, 1)
            wrappers.append((wrapper, raw))
        result = b"".join(lines)
        restored = result
        for wrapper, raw in wrappers:
            restored = restored.replace(wrapper, raw, 1)
        if restored != original:
            raise ValueError(f"Unexpected change in {relative}")
        outputs[stage / relative] = result
    for dest, data in outputs.items():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
