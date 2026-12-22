import sqlite3
import numpy as np
import pandas as pd

DB_PATH = "qc.db"
CLEAN_CSV = "orders_clean.csv"


def run_sql_file(con, path):
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    return pd.read_sql(sql, con)


def ci_check(s1, s2, label):
    m1, m2 = s1.mean(), s2.mean()
    sd1, sd2 = s1.std(ddof=1), s2.std(ddof=1)
    n1, n2 = len(s1), len(s2)
    gap = m1 - m2
    se = np.sqrt(sd1**2 / n1 + sd2**2 / n2)
    lo, hi = gap - 1.96 * se, gap + 1.96 * se
    print(
        f"{label}: n1={n1}, mean1={m1:.3f}, n2={n2}, mean2={m2:.3f}, "
        f"gap={gap:.3f}, SE={se:.3f}, 95%CI=[{lo:.3f}, {hi:.3f}], includes_zero={lo <= 0 <= hi}"
    )


def main():
    clean = pd.read_csv(CLEAN_CSV)
    con = sqlite3.connect(DB_PATH)
    clean.to_sql("orders_clean", con, if_exists="replace", index=False)

    deliv = clean[clean["status"] == "delivered"].copy()
    deliv["delivery_minutes"] = deliv["delivery_minutes"].astype(float)
    deliv["on_time_le"] = (deliv["delivery_minutes"] <= 10.0).astype(int)
    deliv["on_time_lt"] = (deliv["delivery_minutes"] < 10.0).astype(int)
    deliv["late"] = (deliv["delivery_minutes"] > 10.0).astype(int)

    print("=== A2 <=10 vs <10 ===")
    print(f"<= 10.0: {deliv['on_time_le'].mean()*100:.2f}% ({deliv['on_time_le'].sum()}/{len(deliv)})")
    print(f"<  10.0: {deliv['on_time_lt'].mean()*100:.2f}% ({deliv['on_time_lt'].sum()}/{len(deliv)})")
    print(f"== 10.0: {(deliv['delivery_minutes'] == 10.0).sum()}")

    print("\n=== A3 SQL vs pandas ===")
    print(run_sql_file(con, "sql/a3_overall.sql").to_string(index=False))
    print(run_sql_file(con, "sql/a3_by_city.sql").to_string(index=False))
    print(run_sql_file(con, "sql/a3_by_week.sql").to_string(index=False))
    print("pandas overall:", round(deliv["on_time_le"].mean() * 100, 2))
    print("pandas by city:", deliv.groupby("city")["on_time_le"].apply(lambda s: round(s.mean()*100, 2)).to_dict())

    print("\n=== B1 SQL ===")
    print(run_sql_file(con, "sql/b1_dayparts.sql").to_string(index=False))

    print("\n=== B2 SQL ===")
    print(run_sql_file(con, "sql/b2_clusters.sql").to_string(index=False))

    deliv["hour"] = pd.to_datetime(deliv["order_ts"]).dt.hour
    deliv["is_evening"] = np.where(deliv["hour"].between(19, 21), "Evening (19-21)", "Other Hours")
    deliv["day_part"] = np.select(
        [
            deliv["hour"].between(7, 10),
            deliv["hour"].between(11, 14),
            deliv["hour"].between(15, 18),
            deliv["hour"].between(19, 21),
            deliv["hour"].between(22, 23),
        ],
        ["Morning (07-10)", "Midday (11-14)", "Afternoon (15-18)", "Evening (19-21)", "Night (22-23)"], default="Other",
    )

    print("\n=== B3 Categories ===")
    cat_tbl = deliv.groupby("category").agg(
        orders=("order_id", "count"),
        late=("late", "sum"),
        compliance_pct=("on_time_le", lambda s: round(s.mean() * 100, 2)),
    ).sort_values("compliance_pct")
    print(cat_tbl.to_string())

    weak2 = cat_tbl.index[:2].tolist()
    print("\nB3 Split by city (2 weakest):")
    print(deliv[deliv["category"].isin(weak2)].groupby(["category", "city"])["on_time_le"].agg(orders="count", compliance_pct=lambda s: round(s.mean()*100, 2)))
    print("\nB3 Split by Evening vs Other (2 weakest):")
    print(deliv[deliv["category"].isin(weak2)].groupby(["category", "is_evening"])["on_time_le"].agg(orders="count", compliance_pct=lambda s: round(s.mean()*100, 2)))

    overall_late_rate = deliv["late"].mean()
    print(f"\n=== B4 Excess Late Orders (overall_late_rate={overall_late_rate:.6f}) ===")
    for name, cols in [("Day-part", ["day_part"]), ("Cluster", ["city", "cluster"]), ("City x Category", ["city", "category"])]:
        g = deliv.groupby(cols).agg(orders=("order_id", "count"), late=("late", "sum"), on_time=("on_time_le", "sum")).reset_index()
        g["compliance_pct"] = (g["on_time"] / g["orders"] * 100).round(2)
        g["excess_late"] = (g["late"] - g["orders"] * overall_late_rate).round(2)
        print(f"-- {name} --")
        print(g.sort_values("excess_late", ascending=False).head(3).to_string(index=False))

    print("\n=== B5 95% CIs ===")
    ci_check(deliv[deliv["day_part"] == "Evening (19-21)"]["delivery_minutes"], deliv[deliv["day_part"] != "Evening (19-21)"]["delivery_minutes"], "Evening vs other day-parts")
    ci_check(deliv[deliv["cluster"] == "Whitefield"]["delivery_minutes"], deliv[deliv["cluster"] != "Whitefield"]["delivery_minutes"], "Whitefield vs other clusters")
    mum = deliv[deliv["city"] == "Mumbai"]
    ci_check(mum[mum["category"] == "Fruits & Vegetables"]["delivery_minutes"], mum[mum["category"] != "Fruits & Vegetables"]["delivery_minutes"], "Mumbai F&V vs other Mumbai cats")
    ci_check(deliv[deliv["category"] == "Ice Cream & Frozen"]["delivery_minutes"], deliv[deliv["category"] == "Grocery & Staples"]["delivery_minutes"], "Ice Cream vs Grocery (all hours)")
    non_ev = deliv[deliv["day_part"] != "Evening (19-21)"]
    ci_check(non_ev[non_ev["category"] == "Ice Cream & Frozen"]["delivery_minutes"], non_ev[non_ev["category"] == "Grocery & Staples"]["delivery_minutes"], "Ice Cream vs Grocery (outside Evening)")

    print("\n=== D2 Proofs ===")
    raw = pd.read_csv("orders_raw.csv")
    print("raw_cols:", list(raw.columns))
    print("mumbai_delivered:", int((deliv["city"] == "Mumbai").sum()))
    print("overall_mean_mins:", round(deliv["delivery_minutes"].mean(), 2))
    print("clean_min_mins:", deliv["delivery_minutes"].min())
    print("raw_min_mins:", raw["delivery_minutes"].min())

    print("\n=== E3 (X3) Trend ===")
    print(run_sql_file(con, "sql/e3_x3_trend.sql").to_string(index=False))


if __name__ == "__main__":
    main()

