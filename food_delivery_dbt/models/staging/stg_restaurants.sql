SELECT
    restaurant_id,
    TRIM(restaurant_name) as restaurant_name,
    cuisine_id,
    LOWER(TRIM(city)) AS city,
    is_active,
    created_at,
    updated_at
FROM {{source('food_delivery', 'restaurants')}}