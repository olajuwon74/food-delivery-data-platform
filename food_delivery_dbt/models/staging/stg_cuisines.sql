SELECT
    cuisine_id,
    LOWER(TRIM(cuisine_name)) as cuisine_name,
    created_at,
    updated_at
FROM {{ source('food_delivery', 'cuisines')}}