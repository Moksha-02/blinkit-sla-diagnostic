import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"
CLEAN_FILE = "orders_clean.csv"


# Step 1: Clean the data
def clean(raw: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:

    # Remove exact duplicates
    df = raw.drop_duplicates().copy()

    # Remove test customers
    df = df[df["customer_id"] != "test_01"].copy()

    # Validate store IDs
    if stores["store_id"].duplicated().any():
        raise ValueError("Duplicate store IDs found")

    # Join store details
    df = df.drop(columns=["city"])

    df = df.merge(
        stores[["store_id", "city", "cluster"]],
        on="store_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    # Check unmatched stores
    unmatched = (df["_merge"] == "left_only").sum()

    if unmatched:
        raise ValueError(f"{unmatched} orders have unmatched store IDs")

    # Remove merge indicator
    df = df.drop(columns=["_merge"])

    return df


# Step 2: Reconciliation
def check(raw: pd.DataFrame, cleaned: pd.DataFrame) -> None:

    raw_count = len(raw)

    # Count duplicates
    after_duplicates = raw.drop_duplicates()
    duplicates_removed = raw_count - len(after_duplicates)

    # Count test records
    test_records_removed = (
        after_duplicates["customer_id"] == "test_01"
    ).sum()

    # Expected count
    expected_count = (
        raw_count
        - duplicates_removed
        - test_records_removed
    )

    clean_count = len(cleaned)

    # Count order statuses
    cancelled = cleaned["status"].eq("cancelled").sum()
    delivered = cleaned["status"].eq("delivered").sum()

    # Reconciliation
    if expected_count != clean_count:
        raise ValueError("Reconciliation failed")

    print("\n=== D3 RECONCILIATION ===")
    print(f"Raw rows          : {raw_count:,}")
    print(f"Duplicates removed: {duplicates_removed:,}")
    print(f"Test rows removed : {test_records_removed:,}")
    print(f"Clean rows        : {clean_count:,}")
    print(f"Cancelled orders  : {cancelled:,}")
    print(f"Delivered orders  : {delivered:,}")
    print("Reconciliation    : PASSED")


# Step 3: Delivery compliance summary
def summarize(cleaned: pd.DataFrame) -> None:

    # Select delivered orders
    delivered = cleaned[
        cleaned["status"] == "delivered"
    ].copy()

    if delivered.empty:
        print("\nNo delivered orders available.")
        return

    # Convert delivery time to numeric
    delivered["delivery_minutes"] = pd.to_numeric(
        delivered["delivery_minutes"],
        errors="coerce"
    )

    # Exclude records without valid delivery time
    delivered = delivered[
        delivered["delivery_minutes"].notna()
        & (delivered["delivery_minutes"] >= 0)
    ].copy()

    if delivered.empty:
        print("\nNo delivered orders with valid delivery times.")
        return

    # Calculate on-time delivery
    delivered["on_time"] = (
        delivered["delivery_minutes"] <= 10
    ).astype(int)

    # Overall compliance
    overall = delivered["on_time"].mean() * 100

    print("\n=== D3 DELIVERY SUMMARY ===")
    print(f"Overall compliance: {overall:.2f}%")

    # City-wise compliance
    city_summary = (
        delivered.groupby("city")["on_time"]
        .agg(orders="count", on_time="sum")
        .reset_index()
    )

    city_summary["compliance_pct"] = (
        city_summary["on_time"]
        / city_summary["orders"] * 100
    )

    print("\n=== CITY-WISE COMPLIANCE ===")

    for _, row in city_summary.iterrows():
        print(
            f"{row['city']}: "
            f"{row['compliance_pct']:.2f}% "
            f"({row['orders']:,} delivered)"
        )

    # Cluster-wise compliance
    cluster_summary = (
        delivered.groupby(["city", "cluster"])["on_time"]
        .agg(orders="count", on_time="sum")
        .reset_index()
    )

    cluster_summary["compliance_pct"] = (
        cluster_summary["on_time"]
        / cluster_summary["orders"] * 100
    )

    if cluster_summary.empty:
        print("\nNo cluster data available.")
        return

    # Find worst-performing cluster
    worst = cluster_summary.loc[
        cluster_summary["compliance_pct"].idxmin()
    ]

    print("\n=== WORST PERFORMING CLUSTER ===")
    print(f"City       : {worst['city']}")
    print(f"Cluster    : {worst['cluster']}")
    print(f"Compliance : {worst['compliance_pct']:.2f}%")
    print(f"Orders     : {worst['orders']:,}")


# Step 4: Execute pipeline
def main():

    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv(STORES_FILE)

    cleaned = clean(raw, stores)

    check(raw, cleaned)

    summarize(cleaned)

    cleaned.to_csv(CLEAN_FILE, index=False)

    print(f"\nCleaned data saved to {CLEAN_FILE}")


if __name__ == "__main__":
    main()