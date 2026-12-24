SELECT
    payment_id,
    order_id,
    LOWER(TRIM(payment_method)) as payment_method,
    LOWER(TRIM(payment_status)) as payment_status,
    amount,
    NULLIF(LOWER(TRIM(transaction_ref)), '') as transaction_ref,
    paid_at,
    created_at,
    updated_at
FROM {{source('food_delivery', 'payments')}}