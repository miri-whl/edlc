"""Type-safe enums for stock and order filtering in a made-up shop client.

Group G3: two of the eleven ``_missing_`` copies, with the one-line docstring.
The other files in this group hold the rest.
"""

from __future__ import annotations

from enum import StrEnum


class StockStatus(StrEnum):
    """Stock status with availability helpers.

    Examples:
        >>> from shop_client.filters import StockStatus
        >>>
        >>> s = StockStatus.IN_STOCK
        >>> s.is_in_stock  # True
        >>> s.is_sellable  # True (in stock)
        >>>
        >>> StockStatus("OUT_OF_STOCK")  # case-insensitive
    """

    IN_STOCK = "in_stock"
    """Item is on the shelf and can ship now."""

    OUT_OF_STOCK = "out_of_stock"
    """Item is not on the shelf."""

    UNKNOWN = "unknown"
    """Stock level cannot be determined."""

    @classmethod
    def _missing_(cls, value: object) -> StockStatus | None:
        """Allow case-insensitive lookup."""
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None

    @property
    def is_in_stock(self) -> bool:
        """Whether the item is in stock."""
        return self == StockStatus.IN_STOCK

    @property
    def is_out_of_stock(self) -> bool:
        """Whether the item is out of stock."""
        return self == StockStatus.OUT_OF_STOCK

    @property
    def is_unknown(self) -> bool:
        """Whether the stock level is unknown."""
        return self == StockStatus.UNKNOWN

    @property
    def is_sellable(self) -> bool:
        """Whether the item can be sold now (in stock)."""
        return self == StockStatus.IN_STOCK


class OrderPriority(StrEnum):
    """Order priority level with urgency helpers.

    Examples:
        >>> from shop_client.filters import OrderPriority
        >>>
        >>> pri = OrderPriority.CRITICAL
        >>> pri.is_urgent  # True (CRITICAL or HIGH)
    """

    CRITICAL = "critical"
    """Order must ship today, ahead of every other order in the queue."""

    HIGH = "high"
    """Order is high priority and should ship next."""

    MEDIUM = "medium"
    """Order has normal priority."""

    LOW = "low"
    """Order is low priority and can wait for the next batch."""

    @classmethod
    def _missing_(cls, value: object) -> OrderPriority | None:
        """Allow case-insensitive lookup."""
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None

    @property
    def is_urgent(self) -> bool:
        """Whether this priority level requires prompt attention (CRITICAL or HIGH)."""
        return self in {OrderPriority.CRITICAL, OrderPriority.HIGH}
