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
