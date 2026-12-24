{{config(materialized='table')}}

SELECT 
    MD5('customer-' || customer_id::TEXT) as customer_key,
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    created_at,
    updated_at

FROM {{ ref('stg_customers') }}