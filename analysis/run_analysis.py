"""Reproducible Olist diagnostic. Run from repository root:
python analysis/run_analysis.py --input-dir data/raw --output-dir data/processed --site-data site/data --site-assets site/assets
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

FILES = [
 "olist_customers_dataset.csv","olist_geolocation_dataset.csv","olist_order_items_dataset.csv",
 "olist_order_payments_dataset.csv","olist_order_reviews_dataset.csv","olist_orders_dataset.csv",
 "olist_products_dataset.csv","olist_sellers_dataset.csv","product_category_name_translation.csv"
]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input-dir",default="data/raw")
    ap.add_argument("--output-dir",default="data/processed")
    ap.add_argument("--site-data",default="site/data")
    ap.add_argument("--site-assets",default="site/assets")
    a=ap.parse_args()
    src,out,sd,sa=map(Path,[a.input_dir,a.output_dir,a.site_data,a.site_assets])
    out.mkdir(parents=True,exist_ok=True); sd.mkdir(parents=True,exist_ok=True); sa.mkdir(parents=True,exist_ok=True)
    missing=[f for f in FILES if not (src/f).exists()]
    if missing: raise SystemExit("Missing files in {}: {}".format(src,", ".join(missing)))
    d={Path(f).stem.replace("olist_","").replace("_dataset",""):pd.read_csv(src/f,low_memory=False) for f in FILES}
    inv=[]
    for f in FILES:
        x=d[Path(f).stem.replace("olist_","").replace("_dataset","")]
        inv.append({"file":f,"rows":len(x),"columns":len(x.columns),"missing_cells":int(x.isna().sum().sum()),"duplicate_rows":int(x.duplicated().sum())})
    pd.DataFrame(inv).to_csv(out/"data_inventory.csv",index=False)

    o=d["orders"].copy(); i=d["order_items"].copy(); r=d["order_reviews"].copy()
    c=d["customers"]; p=d["products"]; s=d["sellers"]; tr=d["product_category_name_translation"]
    for col in ["order_purchase_timestamp","order_approved_at","order_delivered_carrier_date","order_delivered_customer_date","order_estimated_delivery_date"]:
        o[col]=pd.to_datetime(o[col],errors="coerce")
    r["review_score"]=pd.to_numeric(r["review_score"],errors="coerce")
    i["price"]=pd.to_numeric(i["price"],errors="coerce"); i["freight_value"]=pd.to_numeric(i["freight_value"],errors="coerce")

    delivered=o[o.order_status.eq("delivered")].copy()
    delivered["delay_days"]=(delivered.order_delivered_customer_date-delivered.order_estimated_delivery_date).dt.total_seconds()/86400
    eligible=delivered.dropna(subset=["order_delivered_customer_date","order_estimated_delivery_date"]).copy()
    eligible["late"]=eligible.delay_days>0
    review_order=r.dropna(subset=["review_score"]).groupby("order_id",as_index=False).agg(review_score=("review_score","mean"))
    dr=eligible[["order_id","late","delay_days"]].merge(review_order,on="order_id",how="inner")
    late_rev=dr.loc[dr.late,"review_score"]; ontime_rev=dr.loc[~dr.late,"review_score"]
    gap=float(ontime_rev.mean()-late_rev.mean())
    try:
        from scipy.stats import mannwhitneyu, spearmanr
        pval=float(mannwhitneyu(ontime_rev,late_rev,alternative="two-sided").pvalue)
        rho=float(spearmanr(dr.delay_days,dr.review_score,nan_policy="omit").statistic)
    except ImportError:
        pval=None; rho=None

    # Seller-order grain: each distinct (seller, order) is one seller exposure.
    so=i[["order_id","seller_id"]].drop_duplicates().merge(
        o[["order_id","order_status","order_delivered_customer_date","order_estimated_delivery_date"]],on="order_id",how="left")
    sdeli=so[so.order_status.eq("delivered")].copy()
    sdeli["eligible"]=sdeli.order_delivered_customer_date.notna() & sdeli.order_estimated_delivery_date.notna()
    sdeli["late"]=sdeli.order_delivered_customer_date>sdeli.order_estimated_delivery_date
    ss=sdeli.groupby("seller_id").agg(
        delivered_orders=("order_id","nunique"),
        eligible_orders=("eligible","sum"),
        late_orders=("late",lambda z:int(z[sdeli.loc[z.index,"eligible"]].sum()))
    ).reset_index().merge(s[["seller_id","seller_city","seller_state"]],on="seller_id",how="left")
    ss["late_rate"]=ss.late_orders/ss.eligible_orders.replace(0,np.nan)
    ss.to_csv(out/"seller_delivery_scorecard.csv",index=False)
    ss_volume=ss.sort_values("late_orders",ascending=False)
    topn=max(1,int(np.ceil(len(ss_volume)*.10)))
    top=ss_volume.head(topn)
    top_late_share=float(top.late_orders.sum()/ss.late_orders.sum())
    top_order_share=float(top.eligible_orders.sum()/ss.eligible_orders.sum())
    top_late_rate=float(top.late_orders.sum()/top.eligible_orders.sum())
    all_seller_rate=float(ss.late_orders.sum()/ss.eligible_orders.sum())

    # Category ratios, aggregated from item lines; display thresholds avoid tiny denominators.
    cat=i.merge(p[["product_id","product_category_name"]],on="product_id",how="left").merge(tr,on="product_category_name",how="left")
    cat["category"]=cat.product_category_name_english.fillna(cat.product_category_name).fillna("unknown")
    cm=cat.groupby("category").agg(item_lines=("order_id","size"),orders=("order_id","nunique"),
        item_value_brl=("price","sum"),freight_brl=("freight_value","sum")).reset_index()
    cm["freight_to_item_ratio"]=cm.freight_brl/cm.item_value_brl.replace(0,np.nan)
    cm=cm.sort_values("freight_to_item_ratio",ascending=False)
    cm.to_csv(out/"category_freight_analysis.csv",index=False)

    rg=eligible.merge(c[["customer_id","customer_state"]],on="customer_id",how="left")
    reg=rg.groupby("customer_state").agg(eligible_delivered_orders=("order_id","nunique"),late_orders=("late","sum")).reset_index()
    reg["late_rate"]=reg.late_orders/reg.eligible_delivered_orders
    reg=reg.sort_values("late_rate",ascending=False)
    reg.to_csv(out/"regional_delivery_analysis.csv",index=False)
    dr.to_csv(out/"delivery_review_analysis.csv",index=False)

    co=o.merge(c[["customer_id","customer_unique_id"]],on="customer_id",how="left")
    counts=co.groupby("customer_unique_id").order_id.nunique()
    repeat_rate=float((counts>1).sum()/len(counts))
    item_value=float(i.price.sum()); freight=float(i.freight_value.sum())
    late_rate=float(eligible.late.mean()); ontime_rate=1-late_rate
    avg_late=float(eligible.loc[eligible.late,"delay_days"].mean())
    median_late=float(eligible.loc[eligible.late,"delay_days"].median())
    category_display=cm[cm.orders>=100]
    region_display=reg[reg.eligible_delivered_orders>=500]
    best_cat=category_display.iloc[0]
    worst_state=region_display.iloc[0]

    # Charts
    def save_bar(frame,x,y,title,xlabel,ylabel,filename):
        plt.figure(figsize=(10,5.5)); plt.barh(frame[x].astype(str),frame[y])
        plt.xlabel(xlabel); plt.ylabel(ylabel); plt.title(title); plt.tight_layout()
        plt.savefig(sa/filename,dpi=170,bbox_inches="tight"); plt.close()
    save_bar(region_display.head(10).sort_values("late_rate"),"customer_state","late_rate",
        "Highest late-delivery rates by state (minimum 500 eligible orders)","Late delivery rate","Customer state","regional_late_delivery.png")
    save_bar(category_display.head(10).sort_values("freight_to_item_ratio"),"category","freight_to_item_ratio",
        "Highest freight-to-item-value ratios (minimum 100 orders)","Freight / item value","Category","category_freight_ratio.png")
    plt.figure(figsize=(7,5)); means=[ontime_rev.mean(),late_rev.mean()]
    plt.bar(["On-time","Late"],means); plt.ylim(0,5); plt.ylabel("Average review score (1–5)")
    plt.title("Average review score by delivery outcome")
    for j,v in enumerate(means): plt.text(j,v+.08,f"{v:.2f}",ha="center")
    plt.tight_layout(); plt.savefig(sa/"review_by_delivery.png",dpi=170,bbox_inches="tight"); plt.close()
    plt.figure(figsize=(8,5)); vals=[all_seller_rate*100,top_late_rate*100]
    plt.bar(["All seller-order\\nexposures","Top 10% sellers\\nby late-order count"],vals)
    plt.ylabel("Late delivery rate (%)"); plt.title("Seller concentration: rate comparison")
    for j,v in enumerate(vals): plt.text(j,v+.15,f"{v:.2f}%",ha="center")
    plt.tight_layout(); plt.savefig(sa/"seller_late_rate.png",dpi=170,bbox_inches="tight"); plt.close()

    p_display=("<1e-300 (floating-point underflow)" if pval==0 else (f"{pval:.3e}" if pval is not None else "not calculated"))
    summary={
      "status":"analysis_complete","dataset":"Olist Brazilian E-Commerce Public Dataset","currency":"BRL",
      "metrics":{
       "orders_total":int(o.order_id.nunique()),"orders_delivered":int(delivered.order_id.nunique()),
       "eligible_delivered_orders":int(len(eligible)),"late_orders":int(eligible.late.sum()),
       "on_time_delivery_rate":round(ontime_rate,6),"late_delivery_rate":round(late_rate,6),
       "average_late_days":round(avg_late,2),"median_late_days":round(median_late,2),
       "item_value_brl":round(item_value,2),"freight_value_brl":round(freight,2),
       "freight_to_item_value_ratio":round(freight/item_value,6),
       "repeat_customer_rate":round(repeat_rate,6),
       "review_mean_on_time":round(float(ontime_rev.mean()),3),"review_mean_late":round(float(late_rev.mean()),3),
       "review_score_gap":round(gap,3),"review_mannwhitney_pvalue_display":p_display,
       "delay_review_spearman_rho":round(float(rho),4) if rho is not None else None,
       "top10pct_seller_late_order_share":round(top_late_share,4),
       "top10pct_seller_order_exposure_share":round(top_order_share,4),
       "top10pct_seller_late_rate":round(top_late_rate,4),"all_seller_late_rate":round(all_seller_rate,4)
      },
      "findings":[
       {"id":"F1","title":"Late delivery is associated with substantially lower reviews",
        "evidence":f"On-time orders averaged {ontime_rev.mean():.2f}/5; late orders averaged {late_rev.mean():.2f}/5, a {gap:.2f}-point gap.",
        "interpretation":"Descriptive observational association; not proof that lateness alone caused lower ratings.",
        "test":f"Mann–Whitney U, two-sided; p-value {p_display}.",
        "sample":{"on_time_reviewed_orders":int(len(ontime_rev)),"late_reviewed_orders":int(len(late_rev))}},
       {"id":"F2","title":"Late delivery varies materially by customer state",
        "evidence":f"Among states with at least 500 eligible delivered orders, {worst_state.customer_state} had the highest late rate at {worst_state.late_rate*100:.1f}% ({int(worst_state.late_orders):,}/{int(worst_state.eligible_delivered_orders):,}).",
        "interpretation":"Investigate seller mix, carrier coverage, distance and product mix before prescribing a regional fix."},
       {"id":"F3","title":"Freight exposure differs by product category",
        "evidence":f"Among categories with at least 100 orders, {best_cat.category.replace('_',' ')} had the highest freight-to-item-value ratio at {best_cat.freight_to_item_ratio*100:.1f}%.",
        "interpretation":"This is freight charged relative to item price, not actual carrier cost or profit."},
       {"id":"F4","title":"Late orders are somewhat concentrated among high-volume sellers",
        "evidence":f"Top 10% of sellers by late-order count account for {top_late_share*100:.1f}% of late seller-order exposures and {top_order_share*100:.1f}% of eligible seller-order exposures. Their late rate is {top_late_rate*100:.1f}% versus {all_seller_rate*100:.1f}% overall.",
        "interpretation":"Concentration is partly explained by volume; the rate difference is modest. Use seller scorecards and investigate context rather than blanket penalties."}
      ],
      "data_quality":{"inventory":inv,"notes":[
       "Geolocation contains over one million rows and substantial duplicates; deduplicate or aggregate by zip prefix before joining.",
       "Aggregate reviews to order grain before joining to avoid row multiplication.",
       "Exclude delivered orders missing actual or estimated delivery timestamps from timeliness denominator.",
       "Use customer_unique_id, not customer_id, for repeat-customer analysis."
      ]},
      "methodology_notes":[
       "Historical observational marketplace data; not a current operating-company feed.",
       "Freight value is the customer-facing freight charge in the dataset, not necessarily the marketplace's carrier cost.",
       "No product acquisition cost or full operating cost data is provided; do not calculate profit from these fields.",
       "Seller metrics are at distinct seller-order grain; multi-seller orders create one exposure per seller.",
       "Statistical association does not establish causation."
      ]
    }
    (out/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    (sd/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Analysis complete. Summary:",out/"summary.json")
    print(json.dumps(summary["metrics"],indent=2))

if __name__=="__main__": main()
