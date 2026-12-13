from datetime import date
from typing import Literal, TypedDict

from utils.validators import END_ORDERS_STATUS, VALID_ORDERS_STATUS

OrderStatusType = Literal["new", "in_progress", "done", "cancelled"]

class OrderDict(TypedDict):
    id: int
    title: str
    amount: float
    email: str
    status: OrderStatusType
    tags: set[str]
    created_at: date | None
    due: date | None
    closed_at: date | None


# Хранилище заказов в памяти и счетчик ID
orders: list[OrderDict] = []
_next_id: int = 1


def create_order(
    title: str,
    amount: float,
    email: str,
    status: OrderStatusType = "new",
    tags: set[str] | None = None,
    due: date | None = None,
) -> OrderDict:
    global _next_id

    closed_at = date.today() if status in END_ORDERS_STATUS else None

    if status not in VALID_ORDERS_STATUS:
        raise ValueError(f'Status must be one of: {VALID_ORDERS_STATUS}')

    new_order: OrderDict = {
        "id": _next_id,
        "title": title,
        "amount": amount,
        "email": email,
        "status": status,
        "tags": set(tags) if tags is not None else set(),
        "created_at": date.today(),
        "due": due,
        "closed_at": closed_at,
    }

    orders.append(new_order)
    _next_id += 1
    return new_order


def list_orders(status: OrderStatusType | None = None) -> list[OrderDict]:
    if status is None:
        return [OrderDict(order) for order in orders]
    return [OrderDict(order) for order in orders if order["status"] == status]


def edit_order(
    order_id: int,
    *,
    title: str | None = None,
    amount: float | None = None,
    email: str | None = None,
    status: OrderStatusType | None = None,
    tags: set[str] | None = None,
    due: date | None = None,
    clear_due: bool = False,
) -> OrderDict | None:
    for order in orders:
        if order["id"] == order_id:
            if title is not None:
                order["title"] = title
            if amount is not None:
                order["amount"] = amount
            if email is not None:
                order["email"] = email
            if tags is not None:
                order["tags"] = set(tags)

            # Обработка даты дедлайна (позволяет как обновить, так и сбросить в None)
            if clear_due:
                order["due"] = None
            elif due is not None:
                order["due"] = due

            # Автоматическое проставление/сброс даты закрытия при смене статуса
            if status is not None and status != order["status"]:
                order["status"] = status
                if status in END_ORDERS_STATUS:
                    order["closed_at"] = date.today()
                else:
                    order["closed_at"] = None

            return order

    return None


def remove_order(order_id: int) -> bool:
    for index, order in enumerate(orders):
        if order["id"] == order_id:
            orders.pop(index)
            return True
    return False
