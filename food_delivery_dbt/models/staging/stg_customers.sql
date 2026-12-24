SELECT
    customer_id,
    LOWER(TRIM(first_name)) as first_name,
    LOWER(TRIM(last_name)) as last_name,
    NULLIF(LOWER(TRIM(email)), '') as email,
    NULLIF(TRIM(phone), '') as phone,
    created_at,
    updated_at
FROM {{source('food_delivery', 'customers')}}
