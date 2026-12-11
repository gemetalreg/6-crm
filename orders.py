from typing import Literal, Optional, TypedDict

OrderStatusType = Literal["new", "in_progress", "done", "cancelled"]

class OrderDict(TypedDict):
    id: int
    title: str
    amount: float
    email: str
    status: OrderStatusType
    tags: set[str]
    created_at: str
    due: Optional[str]
    closed_at: Optional[str]


def create_order():
    pass

def list_orders():
    pass

def edit_order():
    pass

def remove_order():
    pass