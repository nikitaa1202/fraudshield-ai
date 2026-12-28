# Alert review guide
A learning guide written for this demo. It is not an official bank policy.

## High amount
A large amount compared with usual genuine payments deserves a check.
In the training data, 3 out of 4 genuine payments were below about 83 US dollars.
Check whether the customer has paid amounts like this before and confirm the purchase with them.

## Night time payment
Payments between 10 pm and 4 am (night) had a much higher fraud rate in the training data.
Check whether the customer usually pays at this time. Night time alone does not prove fraud.

## Online purchase
Online shopping and other online categories (shopping_net, misc_net) had high fraud rates.
The card is not physically present online. Check the merchant name and ask whether the customer placed the order.

## In store purchase
For in store categories (grocery_pos, shopping_pos), check whether the customer still has the card
and whether they were near the shop at that time.

## Deciding the result
A fraud score is not proof. Contact the customer before deciding.
Mark the alert reviewed only after someone has looked at it.
Never ask the customer for a PIN, password or one time code.
