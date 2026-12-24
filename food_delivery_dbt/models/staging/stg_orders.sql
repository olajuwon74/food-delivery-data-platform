
SELECT
    o.order_id,
    o.customer_id,
    o.delivery_address_id,
    COALESCE(m.standard_status, LOWER(TRIM(o.order_status))) AS order_status,
    o.order_total,
    o.order_date,
    o.created_at,
    o.updated_at

FROM {{ source('food_delivery', 'orders') }} o

LEFT JOIN {{ ref('order_status_mapping') }} m
    ON TRIM(o.order_status) = m.source_status