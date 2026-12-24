SELECT
    order_item_id,
    order_id,
    menu_item_id,
    quantity,
    unit_price,
    discount_pct,
    line_total,
    created_at,
    updated_at
FROM {{source('food_delivery', 'order_items')}}
