{{config(materialized='table')}}

SELECT 
    MD5('address-' || address_id::TEXT) as address_key,
    address_id,
    customer_id,
    address_type,
    street,
    city,
    state,
    postal_code,
    created_at,
    updated_at

FROM {{ ref('stg_addresses') }}