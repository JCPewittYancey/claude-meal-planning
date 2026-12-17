"""Tests for validate_plan.py (since 2.10.1): a snack the user asks for overrides snack recency,
the same way user_requested already overrides recency for main-slot recipes.

Run from the repo root:  python3 tests/test_snack_user_request.py
"""
import json, subprocess, sys, tempfile, os

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATOR = os.path.join(HERE, "..", "validate_plan.py")
P = lambda k, v, c="Script": {"key": k, "value": v, "checked_by": c}
PARAMS = [P("recency_days","28"),P("new_recipe_min","0"),P("variety_breakfast_per_person","2"),
 P("variety_lunch_per_person","2"),P("variety_dinner_per_person","3"),P("rating_exclude_at_or_below","3"),
 P("no_breakfast_days","none"),P("restaurant_lunch_days","none"),P("default_quick_dinner_days","none"),
 P("time_buffer_multiplier","1.5"),P("instant_pot_max_uses_per_day","1"),P("seafood_allowed_people","none"),
 P("simple_assembly_people","none"),P("simple_prep_people","none"),P("simple_prep_hands_on_max_minutes","10"),
 P("simple_prep_raw_total_max_minutes","30"),P("flavor_variety_people","none"),P("quick_dinner_people","none"),
 P("protein_shake_recipe_name","Shake"),P("a_calories_target","none"),P("a_calories_tolerance","none"),
 P("a_protein_min","none"),P("a_protein_soft_min","none"),P("a_fiber_min","none"),P("a_fiber_max","none"),
 P("a_restaurant_meal_calories","none"),P("a_protein_shakes_default_per_day","none"),
 P("a_protein_shakes_max_per_day","none"),P("a_daily_dessert_calories","none"),
 P("a_daily_dessert_protein","none"),P("a_daily_dessert_fiber","none")]
RECIPE = {"id": 1, "name": "Protein balls", "category": "Snack", "source": "Web", "flavor_key": None,
          "last_used": "2026-11-09", "last_used_a": "2026-11-09", "times_used": 1, "rating_a": "5",
          "retired": False, "notes": "", "works_for_a": "Yes", "shared_meal_safe": "Yes",
          "batch_cook_or_fresh": "Batch Cook", "primary_appliance": "None", "quick_dinner": False,
          "prep_time_minutes": 23, "cook_time_minutes": 0, "prep_time_minutes_raw": 15,
          "cook_time_minutes_raw": 0, "protein_per_serving": 9, "fiber_per_serving": 2,
          "calories_per_serving": 184, "fasting_lvl_1": True, "fasting_lvl_2": False,
          "fasting_lvl_3": False, "fasting_lvl_4": False, "fasting_lvl_5": False}
SNACK_HISTORY = [{"recipe_id": 1, "week_of": "2026-11-09", "person": "A"}]
def plan(meal_extra):
    meal = {"slot": "Snack", "eaters": ["A"], "name": "Protein balls", "source": "database", "recipe_id": 1,
            "servings_consumed": {"A": 1}, "multiplier": 1, "eggs_in_recipe": 0, "instant_pot": False,
            "contains_seafood": False}
    meal.update(meal_extra)
    return {"plan_monday": "2026-11-16", "scope": "full", "people": ["A"], "quick_dinner_requested_days": [],
            "restaurant_lunch_requested_days": [], "days": [{"date": "2026-11-16", "day": "Monday",
            "fasting_effective_level": {"A": 0}, "meals": [meal]}]}
def run(p):
    d = tempfile.mkdtemp()
    files = {"params": PARAMS, "plan": p, "recipes": [RECIPE], "snack": SNACK_HISTORY, "flavor": []}
    paths = {}
    for k, v in files.items():
        paths[k] = os.path.join(d, k + ".json"); json.dump(v, open(paths[k], "w"))
    r = subprocess.run([sys.executable, VALIDATOR, paths["params"], paths["plan"], paths["recipes"],
                        paths["snack"], paths["flavor"]], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr
cases = [
    ("recent snack without a user request fails", {"user_requested": False}, 1,
     "snack component eaten by A within the last 28 days"),
    ("recent snack the user asked for passes with a warning", {"user_requested": True}, 0,
     "snack recency overridden for A by explicit user request"),
]
failed = 0
for name, extra, want_code, want_text in cases:
    code, out = run(plan(extra))
    ok = code == want_code and want_text in out
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        failed += 1; print(out)
sys.exit(1 if failed else 0)
