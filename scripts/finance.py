"""Financial model of the series. Data in content/finance/, formulas here.

Usage: .venv/Scripts/python scripts/finance.py [--save YYYY-MM-DD]
Prints the report; --save also writes it to content/finance/reports/.
"""
import csv
import math
import re
import sys
from pathlib import Path

import yaml

FINANCE = Path(__file__).resolve().parent.parent / "content" / "finance"
STATUSES = {"confirmed", "approved", "hypothesis"}


def load():
    data = yaml.safe_load((FINANCE / "assumptions.yaml").read_text(encoding="utf-8"))
    for name, p in data["parameters"].items():
        if p.get("status") not in STATUSES or not p.get("source") or not p.get("date"):
            sys.exit(f"{name}: needs a status ({', '.join(sorted(STATUSES))}), a source and a date")
    p = {k: v["value"] for k, v in data["parameters"].items()}
    losing = [x for x in data["prices"] + [p["price_usd"], data["plan"]["new_price"]] if net(x, p) <= 0]
    if losing:
        sys.exit(f"these prices leave nothing per copy: {losing}")
    book_costs = {c["name"]: c["usd"] for c in data["new_book_costs"]}
    for c in data["plan"]["costs"]:
        if "same_as" in c:
            c["usd"] = book_costs[c["same_as"]]
    return p, data


def rows(name):
    with open(FINANCE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def net(price, p):
    rate = p["royalty_rate"] if price >= p["royalty_threshold_usd"] else p["royalty_rate_below"]
    after_withholding = (price * rate - p["print_cost_usd"]) * (1 - p["us_withholding"])
    return after_withholding * (1 - p["brazil_tax"] - p["bank_fees"])


def project(scenario, plan, p, new_price):
    """Monthly units, income earned, income received and spending."""
    months, lag = plan["months"], p["payment_lag_months"]
    units, earned = [0.0] * months, [0.0] * months
    spent = [0.0] * months
    for m in range(months):
        price = new_price if m >= plan["price_change_month"] else p["price_usd"]
        for book in plan["books"]:
            if m >= book["month"]:
                units[m] += scenario["organic_units_per_title"]
        for ads in plan["ads"]:
            if ads["month"] == m:
                orders = ads["usd"] / p["cpc_usd"] * scenario["conversion"][ads["name"]]
                units[m] += orders * (1 + (scenario["buy_both"] if ads["two_books"] else 0))
                spent[m] += ads["usd"]
        spent[m] += sum(c["usd"] for c in plan["costs"] if c["month"] == m)
        earned[m] = units[m] * net(price, p)
    received = [earned[m - lag] if m >= lag else 0.0 for m in range(months)]
    cash, low = 0.0, 0.0
    for m in range(months):
        cash += received[m] - spent[m]
        low = min(low, cash)
    return {"units": sum(units), "earned": sum(earned), "spent": sum(spent),
            "result": sum(earned) - sum(spent), "cash": cash, "lowest_cash": low}


def table(head, body):
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    return lines + ["| " + " | ".join(map(str, r)) + " |" for r in body] + [""]


def report(p, data):
    plan, base = data["plan"], p["price_usd"]
    out = ["# Financial report", "", "Made by `scripts/finance.py` from `content/finance/`. USD. Scenarios are not forecasts.", ""]

    out += ["## One copy", ""]
    body = []
    for price in data["prices"]:
        n = net(price, p)
        body.append([f"{price:.2f}", f"{n:.2f}", f"{n / price:.1%}", f"{p['cpc_usd'] / n:.1%}",
                     f"{n * p['conversion']:.2f}", f"{1 - net(base, p) / n:.0%}"])
    out += table(["Price", "Net", "Break-even ACOS", "Break-even conversion", "Highest cost per click",
                  "Sales we can lose against today"], body)

    out += ["## Ads", "", "What 100 clicks return, against what they cost:", ""]
    body = []
    for c in data["click_cases"]:
        back = 100 * c["conversion"] * (1 + c["buy_both"]) * net(c["price"], p)
        body.append([c["name"], f"{c['conversion']:.1%}", f"{c['price']:.2f}", f"{100 * p['cpc_usd']:.0f}", f"{back:.0f}"])
    out += table(["Case", "Buy", "Price", "Cost", "Back"], body)
    test, window = plan["ads"][0], data["first_window_months"]
    clicks = test["usd"] / p["cpc_usd"]
    out += [f"The test, if it spends its whole cap of {test['usd']}: {clicks:.0f} clicks, at {base:.2f}.", ""]
    body = []
    for name, s in data["scenarios"].items():
        sold = clicks * s["conversion"][test["name"]]
        first = sold + s["organic_units_per_title"] * window
        body.append([name, f"{sold:.1f}", f"{sold * net(base, p) - test['usd']:+.0f}", f"{first:.1f}",
                     f"{first * net(base, p) - test['usd']:+.0f}"])
    out += table(["Scenario", "Copies from ads", "Result", f"All copies in {window} months", "Result after the test"], body)

    out += ["## One new book", ""]
    cost = sum(c["usd"] for c in data["new_book_costs"])
    out += table(["Price", "Cash cost", "Copies to recover it"],
                 [[f"{x:.2f}", f"{cost:.0f}", math.ceil(cost / net(x, p))] for x in (base, plan["new_price"])])

    out += [f"## Plan, {plan['months']} months from {plan['start']}", ""]
    body = []
    for name, s in data["scenarios"].items():
        for price in (base, plan["new_price"]):
            r = project(s, plan, p, price)
            body.append([name, f"{price:.2f}", f"{r['units']:.0f}", f"{r['earned']:.0f}", f"{r['spent']:.0f}",
                         f"{r['result']:+.0f}", f"{r['cash']:+.0f}", f"{r['lowest_cash']:.0f}"])
    out += ["Copies = sales from ads plus sales without ads, two separate hypotheses.", ""]
    out += table(["Scenario", "Price", "Copies", "Earned", "Spent", "Result", "Cash at the end", "Lowest cash"], body)

    out += ["## Whole series, a normal month without ads", ""]
    n, size = net(plan["new_price"], p), data["series_size"]
    body = [[x, x * size, f"{x * size * n:.0f}"] for x in data["series_units_per_title"]]
    out += table(["Copies per title", f"Copies, {size} books", f"Net at {plan['new_price']:.2f}"], body)
    target = data["monthly_target_usd"]
    out += [f"A target of {target} a month takes {math.ceil(target / n)} copies, {math.ceil(target / n / size)} per title.", ""]

    out += ["## Real numbers", ""]
    actual, spent = rows("actuals.csv"), rows("expenses.csv")
    total = lambda rs, k: sum(float(r[k] or 0) for r in rs)
    out += [f"- Copies sold: {total(actual, 'units'):.0f}" if actual else "- Copies sold: no report yet.",
            f"- Royalties after withholding: {total(actual, 'royalty_net_usd'):.2f}" if actual else "- Royalties: no report yet.",
            f"- Expenses with proof: {total([r for r in spent if r['proof']], 'usd'):.2f}",
            f"- Expenses Juani confirmed, proof pending: {total([r for r in spent if not r['proof']], 'usd'):.2f}", ""]
    return "\n".join(out)


def main(args):
    if args and (len(args) != 2 or args[0] != "--save" or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args[1])):
        sys.exit(__doc__)
    text = report(*load())
    print(text)
    if args:
        path = FINANCE / "reports" / f"{args[1]}-financial-report.md"
        path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
