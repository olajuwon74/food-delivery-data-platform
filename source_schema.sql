-- Food Delivery Platform: source-system schema
-- Run once against a dedicated local PostgreSQL source database.
CREATE SCHEMA IF NOT EXISTS food_delivery;

CREATE TABLE IF NOT EXISTS food_delivery.cuisines (
  cuisine_id INTEGER PRIMARY KEY,
  cuisine_name TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS food_delivery.customers (
  customer_id INTEGER PRIMARY KEY,
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  email TEXT,
  phone TEXT,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS food_delivery.addresses (
  address_id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES food_delivery.customers(customer_id),
  address_type TEXT,
  street TEXT,
  city TEXT,
  state TEXT,
  postal_code TEXT,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS food_delivery.restaurants (
  restaurant_id INTEGER PRIMARY KEY,
  restaurant_name TEXT NOT NULL,
  cuisine_id INTEGER REFERENCES food_delivery.cuisines(cuisine_id),
  city TEXT,
  is_active BOOLEAN,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS food_delivery.menu_items (
  menu_item_id INTEGER PRIMARY KEY,
  restaurant_id INTEGER NOT NULL REFERENCES food_delivery.restaurants(restaurant_id),
  item_name TEXT NOT NULL,
  description TEXT,
  price NUMERIC(12,2),
  cost_price NUMERIC(12,2),
  is_available BOOLEAN,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS food_delivery.orders (
  order_id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES food_delivery.customers(customer_id),
  delivery_address_id INTEGER REFERENCES food_delivery.addresses(address_id),
  order_status TEXT,
  order_total NUMERIC(12,2),
  order_date TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS food_delivery.order_items (
  order_item_id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL REFERENCES food_delivery.orders(order_id),
  menu_item_id INTEGER NOT NULL REFERENCES food_delivery.menu_items(menu_item_id),
  quantity INTEGER,
  unit_price NUMERIC(12,2),
  discount_pct NUMERIC(5,2),
  line_total NUMERIC(12,2),
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS food_delivery.payments (
  payment_id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL REFERENCES food_delivery.orders(order_id),
  payment_method TEXT,
  payment_status TEXT,
  amount NUMERIC(12,2),
  transaction_ref TEXT,
  paid_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);
