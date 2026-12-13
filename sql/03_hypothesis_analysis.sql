SET search_path TO olist;

-- H1: Order-level review comparison by delivery outcome.
-- Aggregate reviews to order grain before joining to avoid row multiplication.
WITH review_by_order AS (
  SELECT order_id, AVG(review_score)::numeric AS avg_review_score
  FROM order_reviews
  WHERE review_score IS NOT NULL
  GROUP BY order_id
),
delivery_outcome AS (
  SELECT order_id,
         CASE WHEN order_delivered_customer_date <= order_estimated_delivery_date
              THEN 'On time' ELSE 'Late' END AS delivery_group
  FROM orders
  WHERE order_status = 'delivered'
    AND order_delivered_customer_date IS NOT NULL
    AND order_estimated_delivery_date IS NOT NULL
)
SELECT d.delivery_group, COUNT(*) AS reviewed_orders,
       ROUND(AVG(r.avg_review_score), 3) AS mean_review_score,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY r.avg_review_score) AS median_review_score
FROM delivery_outcome d
JOIN review_by_order r USING (order_id)
GROUP BY d.delivery_group;

-- H2: Seller-level scorecard, with a minimum sample threshold.
WITH seller_order AS (
  SELECT DISTINCT seller_id, order_id
  FROM order_items
),
seller_delivery AS (
  SELECT so.seller_id, so.order_id,
         (o.order_delivered_customer_date IS NOT NULL
          AND o.order_estimated_delivery_date IS NOT NULL) AS eligible,
         (o.order_delivered_customer_date > o.order_estimated_delivery_date) AS late
  FROM seller_order so
  JOIN orders o USING (order_id)
  WHERE o.order_status = 'delivered'
)
SELECT seller_id,
       COUNT(*) FILTER (WHERE eligible) AS eligible_seller_order_exposures,
       COUNT(*) FILTER (WHERE eligible AND late) AS late_seller_order_exposures,
       ROUND(100.0 * COUNT(*) FILTER (WHERE eligible AND late)
         / NULLIF(COUNT(*) FILTER (WHERE eligible), 0), 2) AS late_rate_pct
FROM seller_delivery
GROUP BY seller_id
HAVING COUNT(*) FILTER (WHERE eligible) >= 20
ORDER BY late_rate_pct DESC NULLS LAST;

-- H3: Freight-to-item-value ratio by category, suppressing small categories.
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       COUNT(DISTINCT i.order_id) AS orders,
       SUM(i.price) AS item_value_brl,
       SUM(i.freight_value) AS freight_brl,
       ROUND(100.0 * SUM(i.freight_value) / NULLIF(SUM(i.price), 0), 2) AS freight_to_item_value_pct
FROM order_items i
LEFT JOIN products p USING (product_id)
LEFT JOIN product_category_name_translation t USING (product_category_name)
GROUP BY 1
HAVING COUNT(DISTINCT i.order_id) >= 100
ORDER BY freight_to_item_value_pct DESC;

-- H4: Regional delivery rate with minimum volume.
SELECT c.customer_state,
       COUNT(DISTINCT o.order_id) AS eligible_delivered_orders,
       COUNT(DISTINCT o.order_id) FILTER (
         WHERE o.order_delivered_customer_date > o.order_estimated_delivery_date
       ) AS late_orders,
       ROUND(100.0 * COUNT(DISTINCT o.order_id) FILTER (
         WHERE o.order_delivered_customer_date > o.order_estimated_delivery_date
       ) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS late_rate_pct
FROM orders o
JOIN customers c USING (customer_id)
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY c.customer_state
HAVING COUNT(DISTINCT o.order_id) >= 500
ORDER BY late_rate_pct DESC;

-- H5: Repeat purchase rate by customer_unique_id.
WITH customer_purchase_counts AS (
  SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count
  FROM customers c
  JOIN orders o USING (customer_id)
  GROUP BY c.customer_unique_id
)
SELECT COUNT(*) AS unique_customers,
       COUNT(*) FILTER (WHERE order_count > 1) AS repeat_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE order_count > 1) / NULLIF(COUNT(*),0), 2) AS repeat_customer_pct
FROM customer_purchase_counts;
