"""The Order aggregate."""
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, model_validator


class Customer(BaseModel):
    """The Customer aggregate."""

    model_config = ConfigDict(strict=True, frozen=True)

    customer_id: str
    credit_limit: Decimal
    open_balance: Decimal


class Order(BaseModel):
    """The Order aggregate: lines, a total and the customer who placed it."""

    model_config = ConfigDict(strict=True, frozen=True)

    order_id: str
    customer: Customer
    lines: tuple[Decimal, ...]
    total: Decimal

    @model_validator(mode="after")
    def check_invariants(self) -> "Order":
        """INV-1 and INV-2."""
        if self.total != sum(self.lines, Decimal(0)):
            raise ValueError("INV-1: the total is the sum of the lines")
        if self.customer.open_balance + self.total > self.customer.credit_limit:
            raise ValueError("INV-2: the open balance plus the order stays within the credit limit")
        return self
