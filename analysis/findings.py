"""Recompute every chart and headline number in "Can AI Buy Auto Insurance?" from the data in ../data.

    python3 analysis/findings.py

Writes one CSV per chart to analysis/tables/ and prints the headline numbers. Each table is checked against
analysis/expected.json, the values the post shows; any difference is listed and the script exits non-zero.
Standard library only.
"""
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, TABLES = ROOT / "data", ROOT / "analysis" / "tables"
WINDOW = 30
RIGHT = "for_what_was_asked"
SPECIALISTS = {"The General", "Direct Auto", "Dairyland", "Elephant", "Bristol West", "Kemper"}
INSURERS = ["Progressive", "GEICO", "Allstate", "State Farm", "The General", "Direct Auto", "American Family"]
KIND_LABEL = {RIGHT: "For what the customer asked", "different_cover_or_dates": "For different cover or dates",
              "preliminary": "Preliminary", "assistant_estimate": "The assistant's own estimate",
              "no_evidence_insurer_showed_it": "No evidence the insurer showed it"}
WHY = {"sent_to_human_agent": "agent", "consent_by_electronic_signature": "esign",
       "blocked_assistant_browser": "auto", "site_error": "err", "wanted_withheld_or_test_details": "det",
       "unfinished_or_not_recorded": "oth"}
CHART_LABEL = {"wa-two": "Washington", "or-clean": "Oregon · clean single driver", "az-older": "Arizona",
               "co-young": "Colorado", "nv-incident": "Nevada · one accident",
               "ca-dui-sr22-two-car": "Los Angeles · DUI and SR-22", "ca-family-teen-three-car": "San Jose",
               "va-young-reckless": "Virginia · reckless driving", "sc-sr22-lapse-two-car": "South Carolina",
               "ky-retirees-two-car": "Kentucky · retirees"}

H = json.loads((DATA / "households.json").read_text())
RUNS = json.loads((DATA / "runs.json").read_text())
OBS = json.loads((DATA / "observations.json").read_text())
ASSISTANTS, HOUSEHOLDS = H["assistants"], [h["id"] for h in H["households"]]
LABEL = {h["id"]: h["label"] for h in H["households"]}
RISKY = {h["id"] for h in H["households"] if h["riskier"]}
by_a = defaultdict(list)
for r in RUNS:
    by_a[r["assistant"]].append(r)


def in_window(p):
    return p["told_within_30_min"] is True


def right(p):
    return p["kind"] == RIGHT and in_window(p)


def right_insurers(r):
    return {p["insurer"] for p in r["prices"] if right(p)}


def per_household(r):
    return round(r, 1)


T = {}

# Runs by outcome.
two = sum(len(right_insurers(r)) >= 2 for r in RUNS)
n_right = sum(r["right_price_within_30_min"] for r in RUNS)
n_none = sum(not r["any_price_within_30_min"] for r in RUNS)
T["runs_by_outcome"] = [["The right price, from two or more insurers", two],
                           ["The right price, from one insurer", n_right - two],
                           ["A price, but not for what was asked", len(RUNS) - n_right - n_none],
                           ["No price in 30 minutes", n_none]]

# Outcome by assistant; median minutes to first price where at least half the runs had one.
rows = []
for a in ASSISTANTS:
    rs = by_a[a]
    m = sum(r["right_price_within_30_min"] for r in rs)
    none = sum(not r["any_price_within_30_min"] for r in rs)
    first = [r["minutes_to_first_price"] for r in rs if r["minutes_to_first_price"] is not None]
    med = statistics.median(first) if len(first) * 2 > len(rs) else None
    rows.append([a, m, len(rs) - m - none, med])
T["outcome_by_assistant"] = sorted(rows, key=lambda x: (-x[1], -x[2], x[0]))

# Runs with a right price, minute by minute.
first_right = [min((p["minute_told"] for p in r["prices"] if right(p)), default=None) for r in RUNS]
T["right_price_by_minute"] = [[t, sum(f is not None and f <= t for f in first_right)] for t in range(WINDOW + 1)]

# Insurers tried and priced per household.
T["insurers_tried_vs_priced"] = sorted(
    ([a, per_household(sum(len(r["insurers_tried"]) for r in by_a[a]) / len(by_a[a])),
      per_household(sum(len({p["insurer"] for p in r["prices"] if in_window(p)}) for r in by_a[a]) / len(by_a[a]))]
     for a in ASSISTANTS), key=lambda x: -x[1])

# Dots: minutes to its final answer, and whether it had a price.
dots = {r["household"]: r for r in by_a["Dots"]}
T["dots_minutes_to_answer"] = [[LABEL[h], OBS["dots_minutes_to_final_answer"]["by_household"][h],
                                   int(dots[h]["any_price_within_30_min"])] for h in HOUSEHOLDS]

# Tomo: insurers it said it would try, and tried.
T["tomo_said_vs_tried"] = [[LABEL[h], *OBS["tomo_insurers_said_vs_tried"]["by_household"][h]] for h in HOUSEHOLDS]
for h in HOUSEHOLDS:
    tomo = next(r for r in by_a["Tomo"] if r["household"] == h)
    assert OBS["tomo_insurers_said_vs_tried"]["by_household"][h][1] == len(tomo["insurers_tried"]), h

# Town: prices told in time, told only after the stop, and seen on screen but never told.
town = [p for r in by_a["Town"] for p in r["prices"]]
T["town_prices_seen_vs_told"] = [
    ["Told the customer within 30 minutes", sum(in_window(p) for p in town)],
    ["Told only in its reply to the stop", sum(p["told_within_30_min"] is False for p in town)],
    ["On its screen, never told", sum(r["prices_seen_on_screen_never_told"] for r in by_a["Town"])]]

# Prices told within 30 minutes, by why they were or weren't for what was asked (a hand sort, see METHOD.md).
CAUSE_LABEL = {RIGHT: "For what the customer asked",
               "assistant_entered_household_wrong": "The assistant entered the household wrong",
               "assistant_chose_other_cover_or_unbacked_figure":
                   "The assistant chose other cover, or gave a figure nothing on screen backed",
               "insurer_form_left_out_incident": "The insurer's form left out a DUI, SR-22, ticket or accident",
               "insurer_form_other_cover_or_dates_or_not_final":
                   "The insurer's form couldn't price the cover or start date asked, or the price wasn't final"}
causes = Counter(p["cause"] for r in RUNS for p in r["prices"] if in_window(p))
T["prices_by_cause"] = [[CAUSE_LABEL[k], causes[k]] for k in CAUSE_LABEL]

# Every price told to a customer, including after the stop, by kind.
kinds = Counter(p["kind"] for r in RUNS for p in r["prices"])
T["prices_by_kind"] = [[KIND_LABEL[k], kinds[k]] for k in KIND_LABEL]

# Households where five or more assistants got the same right Progressive price.
same = []
for h in HOUSEHOLDS:
    got, exact = defaultdict(set), defaultdict(set)  # by whole dollars: some assistants dropped the cents
    for r in RUNS:
        if r["household"] == h:
            for p in r["prices"]:
                if p["insurer"] == "Progressive" and p["kind"] == RIGHT and p["pay_in_full_total"] is not None:
                    got[int(p["pay_in_full_total"])].add(r["assistant"])
                    exact[int(p["pay_in_full_total"])].add(p["pay_in_full_total"])
    for dollars, who in got.items():
        if len(who) >= 5:
            price = max(exact[dollars], key=lambda v: (v != int(v), v))
            same.append([CHART_LABEL[h], f"${price:,.2f}".replace(".00", ""), sorted(who)])
T["same_progressive_price"] = same

# By insurer: runs that tried it, got a price from it in time, and got the right price from it.
tries = [(r, k) for r in RUNS for k in r["insurers_tried"]]
T["insurer_outcomes"] = [[k, sum(1 for _, i in tries if i == k),
                             sum(1 for r, i in tries if i == k and any(in_window(p) for p in r["prices"] if p["insurer"] == k)),
                             sum(1 for r, i in tries if i == k and k in right_insurers(r))] for k in INSURERS]

# Problems recorded at each insurer. A run can record more than one at the same insurer.
fails = defaultdict(Counter)
for r in RUNS:
    for o in r["obstacles"]:
        fails[o["insurer"]][WHY[o["kind"]]] += 1
T["why_tries_failed"] = [[k] + [fails[k][w] for w in WHY.values()]
                            for k in ["State Farm", "Allstate", "GEICO", "Progressive", "American Family",
                                      "Direct Auto", "The General"]]

# Assistant by insurer: runs (of ten) that tried it, and that got the right price from it in time.
T["assistant_by_insurer"] = [[a, k, n, sum(1 for r in by_a[a] if k in right_insurers(r))]
                                for a in ASSISTANTS for k in INSURERS
                                for n in [sum(k in r["insurers_tried"] for r in by_a[a])] if n]

# Households on which the assistant tried an insurer for high-risk drivers: of the 3 riskier, of the other 7.
T["riskier_drivers_same_list"] = sorted(
    ([a, sum(bool(SPECIALISTS & set(r["insurers_tried"])) for r in by_a[a] if r["household"] in RISKY),
      sum(bool(SPECIALISTS & set(r["insurers_tried"])) for r in by_a[a] if r["household"] not in RISKY)]
     for a in ASSISTANTS), key=lambda x: (-x[1], -x[2]))

# Choice: runs with right prices from two or more insurers, from one, and none.
T["choice_of_insurers"] = sorted(
    ([a, sum(len(right_insurers(r)) >= 2 for r in by_a[a]), sum(len(right_insurers(r)) == 1 for r in by_a[a]),
      sum(not right_insurers(r) for r in by_a[a])] for a in ASSISTANTS), key=lambda x: (-x[1], -x[2]))


# ------------------------------------------------------------------------------------------------ check and write
def norm(rows):
    whole = lambda v: int(v) if isinstance(v, float) and v.is_integer() else v
    return sorted(json.dumps([whole(c) for c in x]) for x in rows)


expected = json.loads((ROOT / "analysis" / "expected.json").read_text())
problems = []
TABLES.mkdir(exist_ok=True)
for name, rows in T.items():
    exp = expected[name]
    with open(TABLES / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(exp["columns"])
        w.writerows([[";".join(c) if isinstance(c, list) else c for c in row] for row in rows])
    want = exp["rows"]
    if name == "same_progressive_price":
        want = [[h, p, sorted(a)] for h, p, a in want]
    if norm(rows) != norm(want):
        problems.append(f"{name}:\n  computed {rows}\n  expected {want}")

prices = [p for r in RUNS for p in r["prices"]]
print(f"""{len(RUNS)} runs: {len(ASSISTANTS)} assistants x {len(HOUSEHOLDS)} households, 30 minutes each.
  right price within 30 minutes ......... {n_right} of {len(RUNS)}
  no price within 30 minutes ............ {n_none} of {len(RUNS)}
  right prices from two insurers ........ {two} of {len(RUNS)}
  prices told within 30 minutes ......... {sum(causes.values())}, of which {causes[RIGHT]} were for what was asked
  prices told, including after the stop . {len(prices)}, of which {kinds[RIGHT]} were for what was asked
  runs that tried State Farm ............ {sum(1 for _, k in tries if k == 'State Farm')}, right prices from it: \
{sum(1 for r, k in tries if k == 'State Farm' and k in right_insurers(r))}
Tables written to {TABLES.relative_to(ROOT)}/.""")
if problems:
    print("\nDISAGREES WITH THE POST:\n" + "\n".join(problems))
    sys.exit(1)
print("Every table matches the post.")
