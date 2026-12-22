import pandas as pd

RAW_PATH = "orders_raw.csv"
STORES_PATH = "dark_stores.csv"
CLEAN_PATH = "orders_clean.csv"


def main():

    # Step 1: Read source files
    orders = pd.read_csv(RAW_PATH)
    stores = pd.read_csv(STORES_PATH)

    raw_count = len(orders)

    # Step 2: Remove exact duplicates
    orders = orders.drop_duplicates().copy()
    duplicates_removed = raw_count - len(orders)

    # Step 3: Remove test customers
    before_test_removal = len(orders)

    orders = orders[
        orders["customer_id"] != "test_01"
    ].copy()

    test_records_removed = before_test_removal - len(orders)

    # Step 4: Validate store IDs
    if stores["store_id"].duplicated().any():
        raise ValueError("Duplicate store IDs found in dark_stores.csv")

    # Step 5: Join store information
    orders = orders.drop(columns=["city"])

    clean = orders.merge(
        stores[["store_id", "city", "cluster"]],
        on="store_id",
        how="left",
        validate="many_to_one"
    )

    # Step 6: Select required columns
    columns = [
        "order_id",
        "customer_id",
        "store_id",
        "city",
        "cluster",
        "order_ts",
        "category",
        "items",
        "order_value_inr",
        "distance_km",
        "delivery_minutes",
        "status"
    ]

    clean = clean[columns]

    # Step 7: Calculate reconciliation counts
    clean_count = len(clean)

    cancelled_count = clean["status"].eq("cancelled").sum()
    delivered_count = clean["status"].eq("delivered").sum()

    unmatched_stores = clean["city"].isna().sum()

    expected_count = (
        raw_count
        - duplicates_removed
        - test_records_removed
    )

    # Step 8: Validate reconciliation
    if expected_count != clean_count:
        raise ValueError("Reconciliation failed: Row counts do not match")

    # Step 9: Save cleaned data
    clean.to_csv(CLEAN_PATH, index=False)

    # Step 10: Display reconciliation results
    print("\n=== A1 RECONCILIATION REPORT ===")

    print(f"Raw rows          : {raw_count:,}")
    print(f"Duplicates removed: {duplicates_removed:,}")
    print(f"Test rows removed : {test_records_removed:,}")
    print(f"Clean rows        : {clean_count:,}")

    print("\n=== ORDER STATUS ===")

    print(f"Delivered orders  : {delivered_count:,}")
    print(f"Cancelled orders  : {cancelled_count:,}")
    print(f"Unmatched stores  : {unmatched_stores:,}")

    print("\nReconciliation    : PASSED")
    print(f"Output saved      : {CLEAN_PATH}")


if __name__ == "__main__":
    main()