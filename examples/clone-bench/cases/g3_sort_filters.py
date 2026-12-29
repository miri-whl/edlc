"""Type-safe sort direction for list queries in a made-up shop client.

Group G3: one ``_missing_`` (case-insensitive lookup) copy of eleven.
"""

from __future__ import annotations

from enum import StrEnum

class ListOrder(StrEnum):
    """Which way a list of products or orders runs.

    Has a property for each way and a method that flips it.

    Examples:
        >>> from shop_client.filters import ListOrder
        >>>
        >>> newest_first = ListOrder.DESC
        >>> newest_first.is_descending  # True
        >>> newest_first.reverse()  # gives ListOrder.ASC
        >>>
        >>> ListOrder("ASC")  # any casing works
        >>> ListOrder.from_string("oldest")  # falls back to ListOrder.ASC
    """

    ASC = "asc"
    DESC = "desc"

    @classmethod
    def _missing_(cls, value: object) -> ListOrder | None:
        """Allow case-insensitive lookup."""
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None

    @classmethod
    def from_string(cls, value: str) -> ListOrder:
        """Read a list order in any casing, and fall back to ASC.

        Args:
            value: The text to read, such as a query parameter.

        Returns:
            The order it names, or ASC when it names none.
        """
        try:
            return cls(value)
        except ValueError:
            return cls.ASC

    @property
    def is_ascending(self) -> bool:
        """True when the smallest value comes first."""
        return self == ListOrder.ASC

    @property
    def is_descending(self) -> bool:
        """True when the largest value comes first."""
        return self == ListOrder.DESC

    def reverse(self) -> ListOrder:
        """Flip the list order.

        Returns:
            ASC for DESC, and DESC for ASC.
        """
        return ListOrder.ASC if self == ListOrder.DESC else ListOrder.DESC
