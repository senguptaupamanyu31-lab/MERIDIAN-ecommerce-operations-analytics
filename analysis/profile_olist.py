"""Profile the Olist CSV files and generate evidence-backed summary metrics.

Usage:
  python analysis/profile_olist.py --input-dir data/raw --output-dir data/processed
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd

REQUIRED = {
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv",
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default="data/raw")
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()
    source, out = Path(args.input_dir), Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    present = {p.name for p in source.glob("*.csv")}
    missing = sorted(REQUIRED - present)
    if missing:
        raise SystemExit("Missing required CSV files in {}:\n{}".format(source, "\n".join(missing)))

    tables = {}
    inventory = []
    for filename in sorted(REQUIRED):
        path = source / filename
        # Read large geolocation file only for metadata; avoid loading it into memory.
        df = pd.read_csv(path, low_memory=False)
        tables[filename] = df
        inventory.append({
            "file": filename, "rows": int(len(df)), "columns": int(len(df.columns)),
            "missing_cells": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "memory_mb": round(float(df.memory_usage(deep=True).sum() / 1024**2), 2)
        })

    orders = tables["olist_orders_dataset.csv"]
    items = tables["olist_order_items_dataset.csv"]
    reviews = tables["olist_order_reviews_dataset.csv"]
    customers = tables["olist_customers_dataset.csv"]

    delivered = orders[orders["order_status"].eq("delivered")].copy()
    delivered["order_delivered_customer_date"] = pd.to_datetime(
        delivered["order_delivered_customer_date"], errors="coerce"
    )
    delivered["order_estimated_delivery_date"] = pd.to_datetime(
        delivered["order_estimated_delivery_date"], errors="coerce"
    )
    delivered["delivery_days_late"] = (
        delivered["order_delivered_customer_date"] - delivered["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400
    valid_delivery = delivered["delivery_days_late"].dropna()
    on_time = int((valid_delivery <= 0).sum())
    delivery_n = int(valid_delivery.shape[0])

    item_order = items.groupby("order_id", as_index=False).agg(
        item_revenue=("price", "sum"), freight_value=("freight_value", "sum")
    )
    item_order["freight_to_item_ratio"] = (
        item_order["freight_value"] / item_order["item_revenue"].replace(0, pd.NA)
    )

    review_order = reviews.groupby("order_id", as_index=False).agg(
        review_score=("review_score", "mean")
    )
    delivery_review = delivered[["order_id", "delivery_days_late"]].merge(
        review_order, on="order_id", how="inner"
    )
    delivery_review = delivery_review.dropna(subset=["delivery_days_late", "review_score"])
    late_group = delivery_review[delivery_review["delivery_days_late"] > 0]["review_score"]
    ontime_group = delivery_review[delivery_review["delivery_days_late"] <= 0]["review_score"]

    metrics = {
        "orders_total": int(orders["order_id"].nunique()),
        "orders_delivered": int(delivered["order_id"].nunique()),
        "customers": int(customers["customer_id"].nunique()),
        "item_revenue_brl": round(float(items["price"].sum()), 2),
        "freight_value_brl": round(float(items["freight_value"].sum()), 2),
        "freight_to_item_ratio": round(float(items["freight_value"].sum() / items["price"].sum()), 4)
            if items["price"].sum() else None,
        "on_time_delivery_rate": round(on_time / delivery_n, 4) if delivery_n else None,
        "delivery_orders_with_valid_dates": delivery_n,
        "late_delivery_review_mean": round(float(late_group.mean()), 3) if len(late_group) else None,
        "on_time_delivery_review_mean": round(float(ontime_group.mean()), 3) if len(ontime_group) else None,
    }
    summary = {
        "status": "analysis_complete",
        "currency": "BRL",
        "metrics": metrics,
        "inventory": inventory,
        "hypotheses": [
            {"id":"H1","question":"Are late deliveries associated with lower review scores?",
             "status":"descriptive_comparison_available",
             "late_review_mean":metrics["late_delivery_review_mean"],
             "on_time_review_mean":metrics["on_time_delivery_review_mean"],
             "caveat":"Association is not proof of causation."},
            {"id":"H2","question":"Are delivery failures concentrated among a small number of sellers?",
             "status":"requires_seller_level_followup"},
            {"id":"H3","question":"Do some categories have higher freight-to-item-price ratios?",
             "status":"requires_category_level_followup"},
        ],
        "methodology_notes":[
            "Olist is an historical Brazilian marketplace dataset, not a current operating company dataset.",
            "Item price and freight are observed transaction fields; they are not profit or full logistics cost.",
            "Only delivered orders with valid delivery and estimated dates are used for on-time calculations.",
            "Reviews are aggregated to order level before joining to avoid row multiplication."
        ]
    }
    (out/"summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    pd.DataFrame(inventory).to_csv(out/"data_inventory.csv", index=False)
    print("Created:", out/"summary.json")
    print("Created:", out/"data_inventory.csv")
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()
