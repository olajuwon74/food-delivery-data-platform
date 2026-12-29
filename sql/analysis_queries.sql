1. What is the monthly order revenue, and how does it compare with the previous month? Use a CTE and `LAG`.

with monthly_revenue as (
   select 
   date_trunc('month', paid_at) as month,
   sum(fp.amount) as revenue
   from analytics.fact_payments as fp
   where paid_at is not null 
        and lower(fp.payment_status) = 'successful'
    group by 1;
),

revenue_lag as (
    select 
        month,
        revenue,
        lag(revenue) over(order by month) as prev_month_rev
    from monthly_revenue
)

select 
    month,
    revenue,
    prev_month_rev,
    CASE
        when prev_month_rev is null
            or prev_month_rev = 0 then null
        else round((revenue - prev_month_rev)/ prev_month_rev * 100, 2)
    end as revenue_percentage_change
from revenue_lag
order by month;


2. What are the top five menu items by revenue within each cuisine? Use a window-function ranking approach.

with menu_revenue as (
   select df.menu_item_key, df.menu_item_id, df.item_name, df.cuisine_name, sum(foi.line_total) as revenue from analytics.dim_food df
    left join analytics.fact_order_items foi
    on df.menu_item_key = foi.menu_item_key
    left join analytics.fact_payments fp
    on foi.order_id = fp.order_id
    where exists (
        select 1
        from analytics.fact_payments fp
        where fp.order_id = foi.order_id
          and lower(fp.payment_status) = 'successful'
    )
    group by df.menu_item_key, df.menu_item_id, df.item_name, df.cuisine_name
),
    menu_revenue_ranked as (
        select menu_item_id, menu_item_key, item_name, cuisine_name, revenue,
         row_number() over (PARTITION BY cuisine_name order by revenue desc) as revenue_rank
        from menu_revenue
    )
select
    menu_item_id,
    menu_item_key,
    cuisine_name,
    revenue,
    revenue_rank
from menu_revenue_ranked
where revenue_rank <= 5
order by cuisine_name, revenue_rank;

-- 3. What is each customer's lifetime value, and which tier (Gold, Silver, Bronze) do they belong to? Use `CASE` or `NTILE`.

with customer_value as (
    select dc.customer_key, dc.customer_id, dc.customer_name, sum(fp.amount) as total_customer_spending
    from analytics.dim_customers dc
    left join analytics.fact_payments fp
    on dc.customer_key = fp.customer_key
    where lower(fp.payment_status) = 'successful'
    group by customer_key, customer_id, customer_name
)

select customer_key, customer_id, customer_name, total_customer_spending
    case ntile(3) over (order by total_customer_spending desc)
        when 1 then 'Gold'
        when 2 then 'Silver'
        when 3 then 'Bronze'
    end as customer_tier
from customer_value
order by total_customer_spending;


-- 4. What is the payment success rate by payment method?

with payment_method_stats as (
    select lower(fp.payment_method) as payment_method,
           count(*) filter (where lower(fp.payment_status) = 'successful') as successful_payments,
           count(*) as total_payments
    from analytics.fact_payments fp
    group by 1
)

select payment_method,
       successful_payments,
       total_payments,
       case when total_payments = 0 then 0
            else round(successful_payments::numeric / total_payments * 100, 2)
       end as success_rate
from payment_method_stats
order by success_rate desc;


-- 5. How many customers are new versus returning each month?

with first_customer_order as (
    select 
        foi.customer_key,
        foi.order_id,
        dd.full_date as order_date,
        date_trunc('month', dd.full_date) as order_month,
        min(dd.full_date) over (partition by foi.customer_key) as first_order_date
    from analytics.fact_order_items foi
    join analytics.dim_date dd
    on foi.order_date_key = dd.date_key
),

monthly_customer_order as (
    select distinct
        customer_key,
        order_month,
        date_trunc('month', first_order_date) as first_order_month
    from first_customer_order
)

select 
    order_month,
    count(distinct customer_key) as total_customers,
    count(distinct customer_key) filter (
        where order_month = first_order_month
    ) as new_customer,
    count(distinct customer_key) filter(
        where order_month > first_order_month
    ) as returning_customer
from monthly_customer_order
group by order_month
order by order_month;