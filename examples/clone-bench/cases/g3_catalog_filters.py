"""Type-safe enums for the product catalog of a made-up shop client.

Group G3: seven of the eleven ``_missing_`` copies, with a longer docstring than the other four.
Closed enums: an unknown value is ``None`` on the field, never an ``OTHER`` member.
"""

from __future__ import annotations

from enum import StrEnum

class DeliveryZone(StrEnum):
    """Where a product can be delivered: inside the country, abroad, or both.

    Closed enum: only the three declared values are valid. An unknown
    zone is represented as ``None`` on the field (absent), never as an enum
    member, so there is no ``OTHER``/``UNKNOWN`` value here.

    Examples:
        >>> from shop_client.filters import DeliveryZone
        >>>
        >>> DeliveryZone.INTERNATIONAL.is_international  # True
        >>> DeliveryZone("DOMESTIC")  # case-insensitive
    """

    DOMESTIC = "domestic"
    INTERNATIONAL = "international"
    BOTH = "both"

    @classmethod
    def _missing_(cls, value: object) -> DeliveryZone | None:
        """Case-insensitive lookup for the three known delivery zones.

        Args:
            value: Candidate delivery zone value (any casing).

        Returns:
            The matching member, or ``None`` when no member has that value
            (Pydantic then rejects the input).
        """
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None

    @property
    def is_domestic(self) -> bool:
        """Whether this product ships inside the country only.

        Returns:
            True if the zone is DOMESTIC.
        """
        return self is DeliveryZone.DOMESTIC

    @property
    def is_international(self) -> bool:
        """Whether this product ships abroad only.

        Returns:
            True if the zone is INTERNATIONAL.
        """
        return self is DeliveryZone.INTERNATIONAL

    @property
    def is_both(self) -> bool:
        """Whether this product ships both inside the country and abroad.

        Returns:
            True if the zone is BOTH.
        """
        return self is DeliveryZone.BOTH


class StorageCondition(StrEnum):
    """How a product must be stored in the warehouse.

    Closed enum: only the three declared values are valid. An unknown
    condition is represented as ``None`` on the field (absent), never as an enum
    member, so there is no ``OTHER``/``UNKNOWN`` value here.

    Examples:
        >>> from shop_client.filters import StorageCondition
        >>>
        >>> StorageCondition.AMBIENT.is_ambient  # True
        >>> StorageCondition("CHILLED")  # case-insensitive
    """

    AMBIENT = "ambient"
    CHILLED = "chilled"
    FROZEN = "frozen"

    @classmethod
    def _missing_(cls, value: object) -> StorageCondition | None:
        """Case-insensitive lookup for the three known storage conditions.

        Args:
            value: Candidate storage condition value (any casing).

        Returns:
            The member with that value, or ``None`` when there is none.
        """
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None

    @property
    def is_ambient(self) -> bool:
        """Whether this product is stored at room temperature.

        Returns:
            True if the condition is AMBIENT.
        """
        return self is StorageCondition.AMBIENT

    @property
    def is_chilled(self) -> bool:
        """Whether this product is stored chilled.

        Returns:
            True if the condition is CHILLED.
        """
        return self is StorageCondition.CHILLED

    @property
    def is_frozen(self) -> bool:
        """Whether this product is stored frozen.

        Returns:
            True if the condition is FROZEN.
        """
        return self is StorageCondition.FROZEN


class PriceType(StrEnum):
    """How a product's price is set.

    Closed enum: only the three declared types are valid. An unknown price
    type is represented as ``None`` on the field (absent), never as an enum
    member.

    Examples:
        >>> from shop_client.filters import PriceType
        >>>
        >>> PriceType.FIXED.is_fixed  # True
        >>> PriceType("DYNAMIC")  # case-insensitive
    """

    FIXED = "fixed"
    DISCOUNTED = "discounted"
    DYNAMIC = "dynamic"

    @classmethod
    def _missing_(cls, value: object) -> PriceType | None:
        """Case-insensitive lookup for the three known price types.

        Args:
            value: Candidate price type value (any casing).

        Returns:
            The member with that value, or ``None`` when there is none.
        """
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None

    @property
    def is_fixed(self) -> bool:
        """Whether this price is fixed (the list price applies).

        Returns:
            True if the price type is FIXED.
        """
        return self is PriceType.FIXED

    @property
    def is_discounted(self) -> bool:
        """Whether this price is discounted (a sale is running).

        Returns:
            True if the price type is DISCOUNTED.
        """
        return self is PriceType.DISCOUNTED

    @property
    def is_dynamic(self) -> bool:
        """Whether this price is dynamic (set by demand).

        Returns:
            True if the price type is DYNAMIC.
        """
        return self is PriceType.DYNAMIC


class GiftOccasion(StrEnum):
    """The occasion(s) a product is typically bought as a gift for.

    Set-valued on the product. Drives the gift-finder pages.
    Closed enum: a product with no known occasion has an empty list,
    and there is no member for it.

    Examples:
        >>> from shop_client.filters import GiftOccasion
        >>>
        >>> GiftOccasion("HOLIDAY")  # case-insensitive
    """

    BIRTHDAY = "birthday"
    WEDDING = "wedding"
    HOLIDAY = "holiday"
    GRADUATION = "graduation"
    ANNIVERSARY = "anniversary"
    HOUSEWARMING = "housewarming"
    ANY = "any"

    @classmethod
    def _missing_(cls, value: object) -> GiftOccasion | None:
        """Case-insensitive lookup for the known gift occasions.

        Args:
            value: Candidate gift occasion value (any casing).

        Returns:
            The member with that value, or ``None`` when there is none.
        """
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None


class ReviewEvidence(StrEnum):
    """What backs a product review: a checked purchase, a seller statement, or nothing.

    **``UNVERIFIED_CLAIM`` means nobody has checked that the reviewer bought the product.** A
    review backed by such a claim still shows on the product page, with its star rating, but
    a rating average, a best-seller list or a marketing quote built on reviews
    must leave it out. Check :attr:`is_confirmed` rather than comparing member names.

    A seller statement counts as confirmed because the shop can ask the seller for the order
    number. A claim that the reviewer typed into the form has no order number behind it, so the
    product page prints it with a plain label and leaves the badge off.

    A review without any evidence has ``None`` in this field. There is no member for it.

    Examples:
        >>> from shop_client.filters import ReviewEvidence
        >>>
        >>> ReviewEvidence("VERIFIED_PURCHASE").is_confirmed
        True
    """

    SELLER_DECLARED = "seller_declared"
    VERIFIED_PURCHASE = "verified_purchase"
    UNVERIFIED_CLAIM = "unverified_claim"

    @property
    def is_confirmed(self) -> bool:
        """Whether the review rests on a checked purchase or a seller statement.

        Returns:
            ``True`` for a checked purchase or a seller statement, ``False`` otherwise.
        """
        return self is not ReviewEvidence.UNVERIFIED_CLAIM

    @classmethod
    def _missing_(cls, value: object) -> ReviewEvidence | None:
        """Case-insensitive lookup for the known evidence kinds.

        Args:
            value: Candidate evidence value (any casing).

        Returns:
            The member with that value, or ``None`` when there is none.
        """
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None


class ListingSource(StrEnum):
    """Where a product listing's details came from.

    Closed enum: a listing whose source nobody recorded has ``None`` here,
    and there is no member for it.

    Examples:
        >>> from shop_client.filters import ListingSource
        >>>
        >>> ListingSource("IMPORTED")  # case-insensitive
    """

    SUPPLIER_FEED = "supplier_feed"
    STAFF_SET = "staff_set"
    IMPORTED = "imported"
    DEFAULT = "default"

    @classmethod
    def _missing_(cls, value: object) -> ListingSource | None:
        """Case-insensitive lookup for the known listing sources.

        Args:
            value: Candidate source value (any casing).

        Returns:
            The member with that value, or ``None`` when there is none.
        """
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None


class PriceSource(StrEnum):
    """Who stands behind a product's price.

    Used for ``price_source`` / ``shipping_source`` and for every entry of
    ``Product.field_sources``. Closed enum: a price without a known source has
    no entry there, and there is no member for it.

    The shop fills in ``STAFF`` and ``ESTIMATED`` prices by itself. Read :attr:`is_published`
    first when a page shows a price next to the supplier's name, and ask the supplier
    about the others.

    Examples:
        >>> from shop_client.filters import PriceSource
        >>>
        >>> PriceSource("ESTIMATED").is_published
        False
    """

    LIST_PRICE = "list_price"
    CONTRACT = "contract"
    STAFF = "staff"
    ESTIMATED = "estimated"

    @property
    def is_published(self) -> bool:
        """Whether the value comes from a published source rather than from the shop side.

        Returns:
            True for ``LIST_PRICE`` and ``CONTRACT``; False for ``STAFF`` and ``ESTIMATED``.
        """
        return self in (PriceSource.LIST_PRICE, PriceSource.CONTRACT)

    @classmethod
    def _missing_(cls, value: object) -> PriceSource | None:
        """Case-insensitive lookup for the known sources.

        Args:
            value: Candidate source value (any casing).

        Returns:
            The member with that value, or ``None`` when there is none.
        """
        if isinstance(value, str):
            lower = value.lower()
            for member in cls:
                if member.value == lower:
                    return member
        return None
