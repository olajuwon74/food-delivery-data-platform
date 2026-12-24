SELECT
    menu_item_id,
    restaurant_id,
    TRIM(item_name) as item_name,
    NULLIF(TRIM(description), '') AS description,
    price,
    cost_price,
    is_available,
    created_at,
    updated_at
FROM {{source('food_delivery', 'menu_items')}}