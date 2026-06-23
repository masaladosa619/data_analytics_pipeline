-- ============================================================
-- Analytics Queries for E-Commerce Sales Pipeline
-- ============================================================

-- 1. Monthly Revenue with Month-over-Month Growth %
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS month,
        ROUND(SUM(total_price)::NUMERIC, 2) AS revenue
    FROM sales
    GROUP BY DATE_TRUNC('month', order_date)
)
SELECT
    month,
    revenue,
    ROUND(
        ((revenue - LAG(revenue) OVER (ORDER BY month)) /
         NULLIF(LAG(revenue) OVER (ORDER BY month), 0)) * 100,
        2
    ) AS mom_growth_pct
FROM monthly_revenue
ORDER BY month;


-- 2. Top 10 Customers by Lifetime Value
WITH customer_totals AS (
    SELECT
        customer_id,
        customer_name,
        COUNT(*) AS order_count,
        ROUND(SUM(total_price)::NUMERIC, 2) AS lifetime_value,
        ROUND(AVG(total_price)::NUMERIC, 2) AS avg_order_value
    FROM sales
    GROUP BY customer_id, customer_name
)
SELECT
    customer_id,
    customer_name,
    order_count,
    lifetime_value,
    avg_order_value
FROM customer_totals
ORDER BY lifetime_value DESC
LIMIT 10;


-- 3. Category Performance Summary
SELECT
    category,
    COUNT(*) AS total_orders,
    ROUND(SUM(total_price)::NUMERIC, 2) AS total_revenue,
    ROUND(AVG(total_price)::NUMERIC, 2) AS avg_order_value,
    ROUND(AVG(quantity)::NUMERIC, 2) AS avg_quantity
FROM sales
GROUP BY category
ORDER BY total_revenue DESC;


-- 4. Regional Breakdown with Rank
SELECT
    region,
    COUNT(*) AS total_orders,
    ROUND(SUM(total_price)::NUMERIC, 2) AS total_revenue,
    ROUND(AVG(total_price)::NUMERIC, 2) AS avg_order_value,
    RANK() OVER (ORDER BY SUM(total_price) DESC) AS revenue_rank
FROM sales
GROUP BY region
ORDER BY revenue_rank;


-- 5. Best Selling Products by Quantity and Revenue
WITH product_stats AS (
    SELECT
        product_name,
        category,
        SUM(quantity) AS total_units_sold,
        ROUND(SUM(total_price)::NUMERIC, 2) AS total_revenue,
        COUNT(*) AS order_count
    FROM sales
    GROUP BY product_name, category
)
SELECT
    product_name,
    category,
    total_units_sold,
    total_revenue,
    order_count,
    ROUND((total_revenue / total_units_sold)::NUMERIC, 2) AS avg_price_per_unit
FROM product_stats
ORDER BY total_units_sold DESC
LIMIT 15;