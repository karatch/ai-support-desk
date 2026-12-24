from app.tools.order_status import (
    GetOrderStatusArguments,
    get_order_status,
)


known = get_order_status(
    GetOrderStatusArguments(order_id="8041")
)
print(known.model_dump_json(indent=2))

unknown = get_order_status(
    GetOrderStatusArguments(order_id="1234")
)
print(unknown.model_dump_json(indent=2))

try:
    GetOrderStatusArguments(order_id="заказ-8041")
except:
    print(f"неправильный аргумент")