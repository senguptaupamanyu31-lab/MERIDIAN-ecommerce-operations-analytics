SET search_path TO olist;

-- Q1. Delivered-order on-time rate. Negative/zero days means on time.
SELECT
  COUNT(*) FILTER (WHERE order_delivered_customer_date <= order_estimated_delivery_date) AS on_time_orders,
  COUNT(*) FILTER (WHERE order_delivered_customer_date IS NOT NULL
                     AND order_estimated_delivery_date IS NOT NULL) AS eligible_orders,
  ROUND(
    100.0 * COUNT(*) FILTER (WHERE order_delivered_customer_date <= order_estimated_delivery_date)
    / NULLIF(COUNT(*) FILTER (WHERE order_delivered_customer_date IS NOT NULL
                                AND order_estimated_delivery_date IS NOT NULL), 0), 2
  ) AS on_time_pct
FROM orders
WHERE order_status = 'delivered';

-- Q2. Freight-to-item-price ratio by product category.
SELECT
  COALESCE(p.product_category_name, 'unknown') AS category,
  SUM(i.price) AS item_value_brl,
  SUM(i.freight_value) AS freight_brl,
  ROUND(SUM(i.freight_value) / NULLIF(SUM(i.price), 0), 4) AS freight_to_item_ratio
FROM order_items i
LEFT JOIN products p USING (product_id)
GROUP BY 1
ORDER BY freight_to_item_ratio DESC NULLS LAST;

-- Q3. Seller delivery scorecard. One order may contain multiple sellers;
-- count distinct orders for seller-level order exposure.
WITH seller_orders AS (
  SELECT DISTINCT i.seller_id, o.order_id,
         o.order_status, o.order_delivered_customer_date,
         o.order_estimated_delivery_date
  FROM order_items i
  JOIN orders o USING (order_id)
)
SELECT seller_id,
  COUNT(*) AS orders,
  COUNT(*) FILTER (WHERE order_status = 'delivered') AS delivered_orders,
  ROUND(100.0 * COUNT(*) FILTER (
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date <= order_estimated_delivery_date
  ) / NULLIF(COUNT(*) FILTER (WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL), 0), 2) AS on_time_pct
FROM seller_orders
GROUP BY seller_id
HAVING COUNT(*) >= 20
ORDER BY on_time_pct ASC NULLS LAST, orders DESC;

-- Q4. Review scores by delivery outcome. Reviews are aggregated to order first.
WITH review_by_order AS (
  SELECT order_id, AVG(review_score) AS avg_review_score
  FROM order_reviews
  WHERE review_score IS NOT NULL
  GROUP BY order_id
)
SELECT
  CASE WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date
       THEN 'On time' ELSE 'Late' END AS delivery_group,
  COUNT(*) AS orders,
  ROUND(AVG(r.avg_review_score), 2) AS avg_review_score
FROM orders o
JOIN review_by_order r USING (order_id)
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY 1;

-- Q5. Monthly order volume and item value (not profit).
SELECT DATE_TRUNC('month', o.order_purchase_timestamp)::date AS order_month,
  COUNT(DISTINCT o.order_id) AS orders,
  SUM(i.price) AS item_value_brl,
  SUM(i.freight_value) AS freight_value_brl
FROM orders o
JOIN order_items i USING (order_id)
GROUP BY 1
ORDER BY 1;
