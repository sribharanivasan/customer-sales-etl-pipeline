-- Run these queries against output/sales.db

-- 1. Revenue by product
SELECT product, ROUND(SUM(revenue), 2) AS total_revenue
FROM sales
GROUP BY product
ORDER BY total_revenue DESC;

-- 2. Revenue by region
SELECT region, ROUND(SUM(revenue), 2) AS total_revenue
FROM sales
GROUP BY region
ORDER BY total_revenue DESC;

-- 3. Daily sales trend
SELECT order_date, ROUND(SUM(revenue), 2) AS daily_revenue
FROM sales
GROUP BY order_date
ORDER BY order_date;

-- 4. Top customers
SELECT customer_id, customer_name, ROUND(SUM(revenue), 2) AS lifetime_value
FROM sales
GROUP BY customer_id, customer_name
ORDER BY lifetime_value DESC;
