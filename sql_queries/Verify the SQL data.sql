
SELECT COUNT(*) AS product_count
FROM dbo.products;

SELECT COUNT(*) AS store_count
FROM dbo.stores;

SELECT COUNT(*) AS transaction_count
FROM dbo.transactions;




SELECT
    SUM(t.quantity) AS total_units,
    SUM(t.quantity * p.price) AS total_sales,
    COUNT(DISTINCT t.customer_id) AS unique_customers
FROM dbo.transactions t
JOIN dbo.products p
    ON t.product_id = p.product_id;

