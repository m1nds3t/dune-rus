"""Compare the partial Russian translation with a local Workshop installation."""
import re
import sys
from collections import Counter
from pathlib import Path

if __package__:
    from .dynasty_names import surname_keys
    from .given_names import given_keys, russian_name, verify_given_names
    from .investiture import PANEL, planet_panel
    from .loc_reader import DEFAULT, ROOT, entries, skipped
else:
    from dynasty_names import surname_keys
    from given_names import given_keys, russian_name, verify_given_names
    from investiture import PANEL, planet_panel
    from loc_reader import DEFAULT, ROOT, entries, skipped

# A closing tag can immediately precede text, e.g. "#!Blades".
TOKEN = re.compile(r'\$[^$]+\$|@[^\s!]+!|#!|#\w+|\\n|\[[^\]]+\]')
INFLECTED = re.compile(r"\[Concept\(\s*'([\w.]+)'\s*,\s*'[^'\[\]]+'\s*\)\|E\]")


def tokens(text):
    # A Russian display form must still link to the same concept.
    return Counter(TOKEN.findall(INFLECTED.sub(r"[\1|E]", text)))


# Only these custom tooltips add native CK3 formatting to plain English.
decorations = {
    "dune_om7.0001.a.tt": "[stress_i] #N #! [stress|E]",
    "dune_om7.0001.b.tt": "[GetModifier('dune_om7_voices_heard').GetNameWithTooltip] [learning_i] #P #! [intrigue_i] #P #!",
    "dune_om7.0001.c.tt": "[GetModifier('dune_om7_guided').GetNameWithTooltip] [stress_i] #P #!",
    "dune_om7a.0001.a.tt": "#P #!",
    "dune_om7a.0001.b.tt": "#P #!",
    "dune_om7a.0001.c.tt": "[stress_i] #P #! [stress|E]",
}
for skill in ("diplomacy", "martial", "stewardship", "intrigue", "learning"):
    decorations[f"dune_om7a.0002.{skill}.tt"] = (
        f"[GetModifier('dune_om7a_counsel_{skill}').GetNameWithTooltip] [{skill}_i] #P #!"
    )


def scripts(folder):
    return "\n".join(
        re.sub(r"#.*", "", file.read_text("utf-8-sig"))
        for file in sorted((source.parents[1] / "common" / folder).rglob("*.txt"))
    )


def generated_labels():
    # CK3 looks up these keys even when there is no corresponding English line.
    yield from re.findall(r"(?m)^(dune_\w+)\s*=\s*\{", scripts("opinion_modifiers"))
    for key in re.findall(r"(?m)^(\w+)\s*=\s*\{", scripts("religion/religion_types")):
        yield key + "_desc"
    for key in re.findall(r"(?m)^[ \t]*(dune_academy_\w*study_phase)\s*=\s*\{",
                          scripts("activities/activity_types")):
        yield key + "_desc"
    for key, body in re.findall(r"(?ms)^(dune_\w+_government)\s*=\s*\{(.*?)^\}",
                                scripts("governments")):
        if re.search(r"\bdomicile_type\s*=", body):
            yield key + "_potential_domicile"
    yield from re.findall(r"(?m)^(dune_cb_\w+)\s*=\s*\{", scripts("casus_belli_types"))
    # Unused placeholders and hidden AI cooldowns in 0.24.010.
    hidden = {"dune_hap_gap_bgt", "dune_hap_gap_nav", "dune_hap_gap_tlx", "dune_hap_gap_taster",
              "dune_i3_ai_blackmail_cooldown", "dune_i3_ai_forum_cooldown", "dune_mov_ai_responded_cooldown"}
    yield from set(re.findall(r"(?m)^(dune_\w+)\s*=\s*\{", scripts("modifiers"))) - hidden


# In Russian CK3 GetName on a faith returns a stem for adding a case ending.
standalone_faith = re.compile(r"\[([\w.]*GetFaith|\w*_faith)\.GetName(NoTooltip)?\](?![а-яё])")
faith_names = {
    "dune_fief_contest.0001.desc", "ep3_contract_event.0085.desc_bad",
    "laamp_extra_contract_schemes.0002.desc_learning", "laamp_base_contract_schemes.0311.b",
    "coronation_events.1028.t", "coronation_events.6130.ending_dharmic_guest",
    "coronation_events.6130.a.flavor",
}


def check_display_names(mod, values):
    for key, value in values.items():
        if key.startswith("trait_") and value.strip() and value == values.get(key + "_desc"):
            sys.exit(f"{key}: trait name repeats its description")
        if standalone_faith.search(value) or re.search(r"\.GetCollectiveNoun(?:NoTooltip)?\](?![а-яё])", value):
            sys.exit(f"{key}: standalone adjective stem")
    # Conservative character budgets for the fixed-width slots in the two tabs.
    for key, limit in {"head_field": 10, "head_bid": 12, "head_works": 16,
                       "head_patrons": 28, "ph2": 8, "bidders": 11}.items():
        if len(values["dune_fcup_" + key]) > limit:
            sys.exit(f"dune_fcup_{key}: check label width in the fief contest")
    for kind in ("culture", "faith"):
        key = f"dune_gp_planet_{kind}_label"
        if len(TOKEN.sub("", values[key]).strip()) > 16:
            sys.exit(f"{key}: check label width in the planet panel")
    panel, labels = planet_panel(mod)
    for key in labels["culture"] | labels["faith"]:
        if not values.get(key, "").strip():
            sys.exit(f"{PANEL}: missing Russian name for {key}")
    stems = set(re.findall(r"(?m)^(\w+)\s*=\s*\{", scripts("religion/faith_types")))
    stems.update(k + "_collective_noun" for k in re.findall(
        r"(?m)^(\w+)\s*=\s*\{", scripts("culture/cultures")))
    for path in (mod / "gui").rglob("*.gui"):
        content = panel if path == mod / PANEL else path.read_text("utf-8-sig")
        used = stems.intersection(re.findall(r'\btext\s*=\s*"(\w+)"', re.sub(r"#.*", "", content)))
        if used:
            sys.exit(f"{path.name}: check standalone names: {sorted(used)}")


source = (Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT) / "localization/english"
files = sorted(source.rglob("*.yml"))
if not files:
    sys.exit(f"No English files in {source}")
english = {}
for path in files:
    english[path.relative_to(source)] = {k: (v, s) for _, k, v, s in entries(path)}
keys = {k for group in english.values() for k in group}
target = ROOT / "localization/replace/russian"
translated = set()
russian = {}
supplement = target / "dune_ru_interface_l_russian.yml"
extra_keys = set()
ui_values = {}
court_calls = {}
required_ui = set("""
guild_collective_noun sietch_fremen_collective_noun arrakeen_fremen_collective_noun
deep_desert_fremen_collective_noun Iqrami pam_saint_title_noun_plural_other
ADVENTURER VASSAL_TOOLTIP CV_REALM_TYPE_HOF FAITH_VIEW_SUB_WINDOW_SAINTS_HEADER TRADE_MARKET_NAME
hold_court.0021.t
rule_dune_canon_births
setting_dune_canon_births_enabled
setting_dune_canon_births_enabled_desc
setting_dune_canon_births_disabled
setting_dune_canon_births_disabled_desc
rule_dune_dev_tools_rule
setting_dune_dev_tools_hidden
setting_dune_dev_tools_hidden_desc
setting_dune_dev_tools_available
setting_dune_dev_tools_available_desc
rule_dune_ai_heir_grooming
setting_dune_ai_heir_grooming_on
setting_dune_ai_heir_grooming_on_desc
setting_dune_ai_heir_grooming_off
setting_dune_ai_heir_grooming_off_desc
dune_dyncycle_hidden_decision_desc
dune_dyncycle_hidden_decision_tooltip
dune_p1_show_audit_decision_desc
dune_sys_show_audit_decision_desc
dune_laamp_missionaria_succession_law
dune_laamp_missionaria_succession_law_effects
RELATION_LIST
dune_acad_log_month_title
dune_acad_bg_log_month_title
dune_acad_suk_log_month_title
dune_acad_ginaz_log_month_title
trait_breeding_keyline
arrakeen_fremen_prefix
sietch_fremen_prefix
deep_desert_fremen_prefix
dune_ru_prophecy_sign_tt
dune_ru_prophecy_eligible_tt
not_dune_hc_requires_leaked_child_desc_first
NOT_dune_hc_requires_leaked_child_desc
holy_order_founded_title
someone_created_holy_order_message
dune_zensunni_focus_effect_desc
dune_era_bloc_effects_concept
LANDED_TITLE_THIS_EQUAL
COURT_VISUAL_DUNE_IMPERIAL_ELWYN_R16_1_G1_TITLE
COURT_VISUAL_DUNE_IMPERIAL_ELWYN_R16_1_G1_DESC
COURT_VISUAL_DUNE_IMPERIAL_ELWYN_R16_1_G2_TITLE
COURT_VISUAL_DUNE_IMPERIAL_ELWYN_R16_1_G2_DESC
COURT_VISUAL_DUNE_IMPERIAL_ELWYN_R16_1_G3_TITLE
COURT_VISUAL_DUNE_IMPERIAL_ELWYN_R16_1_G3_DESC
""".split())
generated = set(generated_labels())
required_ui.update(generated - keys)
surname_file = target / "dune_ru_dynasty_names_l_russian.yml"
name_keys = surname_keys(source.parent.parent) - keys - required_ui
name_seen = set()
given_file = target / "dune_ru_given_names_l_russian.yml"
given = given_keys(source.parent.parent)
given_seen = set()
ui_refs = set()
paths = sorted(target.rglob("*.yml"))
if not paths:
    sys.exit("No Russian files")
for path in paths:
    if path in (surname_file, given_file):
        allowed = name_keys if path == surname_file else given - keys - required_ui - name_keys
        seen = name_seen if path == surname_file else given_seen
        for n, key, version, value in entries(path, True):
            if key not in allowed or key in extra_keys or version != "0" or not russian_name(value):
                sys.exit(f"{path}:{n} {key}: invalid name")
            seen.add(key)
            extra_keys.add(key)
        continue
    if path == supplement:
        for n, key, version, value in entries(path, True):
            if (key in keys or key in extra_keys or not value.strip() or
                    (key in given and not russian_name(value)) or
                    (key not in required_ui and not key.startswith("dune_ru_")) or
                    value.count("[") != value.count("]") or version != "0"):
                sys.exit(f"{path}:{n} {key}: invalid Russian supplement")
            extra_keys.add(key)
            ui_values[key] = value
            if key in generated or key in {"dune_ru_seat_name", "dune_ru_seat_desc", "dune_ru_high_table"}:
                ui_refs.update(set(re.findall(r"\$(\w+)\$", value)) - {"potential_domicile"})
                ui_refs.update(re.findall(r"'(dune_\w+)'", value))
            ui_refs.update(re.findall(r"\bdune_ru_\w+", value))
        continue
    origin = path.relative_to(target).with_name(path.name.replace("_l_russian.", "_l_english."))
    if origin not in english:
        sys.exit(f"No source file for {path}")
    for n, key, version, value in entries(path, True):
        where = f"{path.name}:{n} {key}"
        if key in translated or key not in english[origin]:
            sys.exit(f"{where}: duplicate or unknown key")
        old_version, old = english[origin][key]
        if key in faith_names:
            old = standalone_faith.sub(r"[\1.GetAdjective\2]", old)
        if key == "prelude_events.0110.desc":
            old = old.replace("[guest_culture.GetCollectiveNounNoTooltip]", "[guest_culture.GetNameNoTooltip]")
        if key in given and not russian_name(value):
            sys.exit(f"{where}: expected a Russian given name")
        # Some hidden labels deliberately contain one space. Preserve it exactly.
        if version != old_version or (old and not value.strip() and value != old):
            sys.exit(f"{where}: version mismatch or empty value")
        # Vanilla Russian CK3 uses this marker for mercenary company articles.
        # A decision's root is a scope. Resolve the character before its house.
        if key == "dune_continue_house_line_tt":
            old = old.replace("[ROOT.GetHouse.GetName]", "[ROOT.Char.GetHouse.GetName]")
        # In these interactions ROOT is not the selected opponent or leader.
        if key == "dune_declare_resistance_desc":
            old = old.replace("[ROOT.Char.GetTitledFirstName]", "[recipient.GetName]")
        if key == "dune_join_resistance_desc":
            old = old.replace("[ROOT.Char.GetTitledFirstName]", "").replace("[ROOT.Char.", "[recipient.")
        if re.fullmatch(r"building_(?:type_)?castle_0[1-4](?:_desc)?", key):
            part, suffix = ("desc", "_desc") if key.endswith("_desc") else ("name", "")
            if tokens(old) or (not suffix and old != "House Citadel"):
                sys.exit(f"{where}: review new castle text")
            old = f"[SelectLocalization(GetPlayer.IsValid, 'dune_ru_seat_{part}', 'dune_ru_citadel{suffix}')]"
        if key == "court_food_quality_exotic" and old == "[GetPlayer.Custom('dune_court_food_quality_exotic')]":
            old = "[SelectLocalization(GetPlayer.IsValid, 'dune_ru_high_table', 'dune_court_food_quality_exotic_noble')]"
        ui_refs.update(re.findall(r"\bdune_ru_\w+", value))
        # The main-menu encyclopedia has no player. Keep the original
        # character-dependent call in a separate in-game localization key.
        if key.startswith("game_concept_") and value.startswith("[SelectLocalization(GetPlayer.IsValid, 'dune_ru_"):
            call = re.fullmatch(r"\[GetPlayer\.Custom\('(dune_\w+)'\)\]", old)
            if not call or call[1] + "_noble" not in keys:
                sys.exit(f"{where}: missing default court text")
            court_calls["dune_ru_" + key] = old
            old = f"[SelectLocalization(GetPlayer.IsValid, 'dune_ru_{key}', '{call[1]}_noble')]"
        expected = decorations.get(key, "")
        if (key.startswith("mercenary_company_dune_") and key.endswith("_article")
                and old.strip() == "the" and value == "$POSSESSIVE_SPECIAL$"):
            expected = value
        # Match vanilla Russian activity_adult_education_host_an_a.
        if (key in {f"dune_activity_academy_{school}_host_an_a"
                    for school in ("visit", "bg", "suk", "ginaz")}
                and old == "an" and value == "$host_activity_a$"):
            expected = value
        # The education panel reserves one line for a multiline title list.
        # Move that list to the crown tooltip, using the player heir there.
        if key == "dune_hedp_heir_to" and old == "[Character.GetHeirToDesc]":
            if "подсказке" not in value or "корон" not in value:
                sys.exit(f"{where}: missing heir tooltip hint")
            old = ""
        if key == "dune_hedp_heir_role_tt":
            expected = r"\n\n[GetPlayer.GetPlayerHeir.GetHeirToDesc]"
        if tokens(value) != tokens(old) + tokens(expected):
            sys.exit(f"{where}: check formatting or substitutions")
        translated.add(key)
        russian[key] = value
check_display_names(source.parent.parent, russian | ui_values)
for alias, call in court_calls.items():
    if ui_values.get(alias) != call:
        sys.exit(f"{alias}: missing or changed in-game court text")
if name_keys != name_seen:
    sys.exit(f"Missing Russian dynasty names: {sorted(name_keys - name_seen)[:10]}")
print(f"Additional dynasty keys: {len(name_seen)}")
print(f"Additional given names: {len(given_seen)}")
verify_given_names(source.parent.parent, given, translated | extra_keys)
missing_ui = (required_ui | ui_refs | generated) - extra_keys - translated
if missing_ui:
    sys.exit("Missing Russian UI keys: " + ", ".join(sorted(missing_ui)))
print(f"EN {len(files)} files, RU {len(paths)} files. Keys: {len(translated)}/{len(keys)}")
if extra_keys:
    print(f"Additional Russian UI keys: {len(extra_keys - name_seen - given_seen)}")
if skipped:
    print(f"Unparsed English lines: {len(skipped)}. First: {skipped[0]}")


def check_bookmarks():
    cards = scripts("bookmarks/bookmarks")
    houses = scripts("dynasty_houses")
    titles = set(re.findall(r"(?m)^\s*(bm_\w+)\s*=", cards))
    required = set(re.findall(r"(?m)^\s*(bm_group_\w+)\s*=", scripts("bookmarks/groups")))
    for tab in titles:
        required.update((tab, tab + "_desc"))
    names = re.findall(r'\bname\s*=\s*"?(bookmark_\w+)', cards)
    if not names or not titles:
        sys.exit("No Dune bookmarks found")
    for name in names:
        required.update((name, name + "_subheading", name + "_desc"))
    for field, key in re.findall(r'(?m)^\s*(culture|religion|government|title|dynasty_house)\s*=\s*"?(\w+)', cards):
        if field == "dynasty_house":
            match = re.search(r'(?m)^\s*' + re.escape(key) + r'\s*=\s*\{[^}]*?\bname\s*=\s*"?(\w+)', houses)
            if not match:
                sys.exit(f"Unknown dynasty house: {key}")
            required.add(match[1])
        else:
            required.add(key)
            if field == "government":
                required.add(key + "_with_icon")
            elif field == "religion":
                required.add(key + "_adj")
    missing = required - translated
    if missing:
        sys.exit("Missing bookmark keys: " + ", ".join(sorted(missing)))
    print(f"Bookmarks: {len(names)} characters, {len(required)} keys checked")


if __name__ == "__main__":
    check_bookmarks()
