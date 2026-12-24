{{config(materialized='table')}}

SELECT 
    MD5('menu-item-' || menu_item_id::TEXT) as menu_item_key,
    m.menu_item_id,
    r.restaurant_id,
    r.restaurant_name,
    c.cuisine_id,
    c.cuisine_name,
    m.item_name,
    m.description,
    m.price,
    m.cost_price,
    m.is_available,
    m.created_at,
    m.updated_at

FROM {{ ref('stg_menu_items') }} m
LEFT JOIN {{ ref('stg_restaurants') }} r
    ON m.restaurant_id = r.restaurant_id
LEFT JOIN {{ ref('stg_cuisines') }} c
    ON r.cuisine_id = c.cuisine_id