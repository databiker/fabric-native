WITH ranked AS (
    SELECT TRIM(cust_id) AS record_id, TRIM(full_name) AS customer_name,
           ROW_NUMBER() OVER (
               PARTITION BY TRIM(cust_id)
               ORDER BY updated_at DESC, event_id DESC
           ) AS version_rank
    FROM bronze_customers
)
SELECT record_id, customer_name
FROM ranked
WHERE version_rank = 1
