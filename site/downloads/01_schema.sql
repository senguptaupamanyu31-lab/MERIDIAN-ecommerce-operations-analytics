-- PostgreSQL starter schema. Load CSVs into staging tables first.
CREATE SCHEMA IF NOT EXISTS olist;
SET search_path TO olist;

CREATE TABLE IF NOT EXISTS customers (
  customer_id TEXT PRIMARY KEY,
  customer_unique_id TEXT,
  customer_zip_code_prefix INTEGER,
  customer_city TEXT,
  customer_state CHAR(2)
);
CREATE TABLE IF NOT EXISTS sellers (
  seller_id TEXT PRIMARY KEY,
  seller_zip_code_prefix INTEGER,
  seller_city TEXT,
  seller_state CHAR(2)
);
CREATE TABLE IF NOT EXISTS products (
  product_id TEXT PRIMARY KEY,
  product_category_name TEXT,
  product_name_lenght INTEGER,
  product_description_lenght INTEGER,
  product_photos_qty INTEGER,
  product_weight_g NUMERIC,
  product_length_cm NUMERIC,
  product_height_cm NUMERIC,
  product_width_cm NUMERIC
);
CREATE TABLE IF NOT EXISTS orders (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT REFERENCES customers(customer_id),
  order_status TEXT,
  order_purchase_timestamp TIMESTAMP,
  order_approved_at TIMESTAMP,
  order_delivered_carrier_date TIMESTAMP,
  order_delivered_customer_date TIMESTAMP,
  order_estimated_delivery_date TIMESTAMP
);
CREATE TABLE IF NOT EXISTS order_items (
  order_id TEXT REFERENCES orders(order_id),
  order_item_id INTEGER,
  product_id TEXT REFERENCES products(product_id),
  seller_id TEXT REFERENCES sellers(seller_id),
  shipping_limit_date TIMESTAMP,
  price NUMERIC(12,2),
  freight_value NUMERIC(12,2),
  PRIMARY KEY (order_id, order_item_id)
);
CREATE TABLE IF NOT EXISTS order_payments (
  order_id TEXT REFERENCES orders(order_id),
  payment_sequential INTEGER,
  payment_type TEXT,
  payment_installments INTEGER,
  payment_value NUMERIC(12,2),
  PRIMARY KEY (order_id, payment_sequential)
);
CREATE TABLE IF NOT EXISTS order_reviews (
  review_id TEXT,
  order_id TEXT REFERENCES orders(order_id),
  review_score INTEGER,
  review_comment_title TEXT,
  review_comment_message TEXT,
  review_creation_date TIMESTAMP,
  review_answer_timestamp TIMESTAMP
);
-- Geolocation is intentionally kept separate: its source contains many
-- repeated zip-prefix coordinates. Deduplicate/aggregate before joining.
