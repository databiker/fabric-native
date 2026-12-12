SELECT TRIM(sub_id) AS record_id,
       TRIM(cust_id) AS customer_id,
       UPPER(TRIM(plan_name)) AS plan
FROM bronze_subscriptions
