# services.py
# Defines the public API of your database. Contains business logic and service methods
# that orchestrate interactions between models. All database access must occur through
# this layer; application code should never interact directly with models or SQL.




### EXAMPLE CODE BELOW
# def create_user(first_name, last_name, email):
#     """
#     Creates a new user and persists it to the database.
#     """
#     user = User(
#         first_name=first_name,
#         last_name=last_name,
#         email=email
#     )
#     user.save()
#     return user
#
#
# def create_order_for_user(user_id, items):
#     """
#     Creates an order for an existing user.
#
#     items is expected to be a list of dictionaries:
#     [
#         {"product_name": "Keyboard", "quantity": 1, "price": 99.99},
#         {"product_name": "Mouse", "quantity": 2, "price": 29.99}
#     ]
#     """
#     order = Order(
#         user_id=user_id,
#         status="CREATED",
#         created_at=now()
#     )
#     order.save()
#
#     for item in items:
#         OrderItem(
#             order_id=order.id,
#             product_name=item["product_name"],
#             quantity=item["quantity"],
#             price=item["price"]
#         ).save()
#
#     return order
#
#
# def get_user_orders(user_id):
#     """
#     Retrieves all orders for a given user using ORM relationships.
#     """
#     user = User.get(id=user_id)
#     return user.orders
#
#
# def get_order_details(order_id):
#     """
#     Retrieves an order and all its items using backreferences.
#     """
#     order = Order.get(id=order_id)
#     return {
#         "order_id": order.id,
#         "status": order.status,
#         "items": order.items
#     }