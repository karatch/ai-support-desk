import re

def order_id_is_grounded(order_id: str | None, user_text: str) -> bool:
    if order_id is None:
        return True

    if not isinstance(order_id, str):
        raise TypeError

    if not isinstance(user_text, str):
        raise TypeError

    numbers = re.findall(r"\d+", user_text)
    return order_id in numbers

print(order_id_is_grounded("8041", "Где заказ 8041?"))
print(order_id_is_grounded("804", "Где заказ 8041?"))
print(order_id_is_grounded(None, "Номер не указан"))