"""Type-safe enums for order filtering in a made-up shop client.

Group G3: one ``_missing_`` (case-insensitive lookup) copy of eleven.
"""

from __future__ import annotations

from enum import StrEnum

class ItemKind(StrEnum):
    """Item kind values with identity helpers.

    Use for order filtering and line-item routing.

    Examples:
        >>> from shop_client.filters import ItemKind
        >>>
        >>> t = ItemKind.PRODUCT
        >>> t.is_product  # True
        >>> t.is_bundle  # False
        >>>
        >>> ItemKind("BUNDLE")  # case-insensitive
    """

    PRODUCT = "product"
    """Line item is a single product."""

    BUNDLE = "bundle"
    """Line item is a bundle of products."""

    GIFT_CARD = "gift_card"
    """Line item is a gift card."""

    @classmethod
    def _missing_(cls, value: object) -> ItemKind | None:
        """Allow case-insensitive lookup."""
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None

    @classmethod
    def from_string(cls, value: str) -> ItemKind:
        """Case-insensitive parsing with PRODUCT default for unrecognized values.

        Args:
            value: Item kind string (any casing).

        Returns:
            Matching ItemKind, or PRODUCT if not recognized.
        """
        try:
            return cls(value)
        except ValueError:
            return cls.PRODUCT

    @property
    def is_product(self) -> bool:
        """Whether this is a product item.

        Returns:
            True for PRODUCT alone.
        """
        return self == ItemKind.PRODUCT

    @property
    def is_bundle(self) -> bool:
        """Whether this is a bundle item.

        Returns:
            True for BUNDLE alone.
        """
        return self == ItemKind.BUNDLE

    @property
    def is_gift_card(self) -> bool:
        """Whether this is a gift card item.

        Returns:
            True for GIFT_CARD alone.
        """
        return self == ItemKind.GIFT_CARD
