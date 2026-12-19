850 addresses, 10 cuisines, 600 customers, 350 menu_items, 12955 order_items, 6000 orders, 70 restaurants, 7224 payments

addresses
242 customer_id appear to have more than one address
216 customer_id have only one address
170 addresses have NULL postal code

customers
14 customers have no phone number
8 customers have the same email, but different fullnames and customer_id

menu_items
4 menu_items have a cost_price of NULL

order_items
4 items have a quantity of -1 and the line_total was also negative

orders
discrepancy with the order_status with regarding spelling some are uppercased others a lowercased
14 orders have an order_total of 0, 1 have a negative order_total (-2500)

payments
2136 have paid_at as null 
18 have amount as 0, 1 have a negative amount
1070 order_id have more than one occurence
6 transactions have the same transaction_ref
154 order_id occurs 3 times
916 order_id occured 2 times

