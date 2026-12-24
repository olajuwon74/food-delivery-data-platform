SELECT
    address_id,
    customer_id,
    LOWER(TRIM(address_type)) AS address_type,
    NULLIF(TRIM(street), '') AS street,
    LOWER(TRIM(city)) AS city,
    LOWER(TRIM(state)) AS state,
    NULLIF(TRIM(postal_code), '') AS postal_code,
    created_at,
    updated_at
FROM {{ source('food_delivery', 'addresses') }}

    