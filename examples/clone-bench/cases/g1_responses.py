"""Order-count responses for a made-up shop.

Group G1: the same ``from_result`` constructor on four response models, renamed per entity.
The fourth copy wraps one value in an extra call.
"""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field

from shop.api.models import BaseResponse, DateRangeInfo, ResponseMeta, ResponseStatus
from shop.api.names import FieldAbsence, ServedWarehouseName, served_warehouse_name
from shop.api.percent import PERCENTAGE_MAX, calculate_percentage
from shop.db.order_results import (
    OrderCountWindow,
    OrdersByCustomerResult,
    OrdersByProductResult,
    OrdersByStoreResult,
    OrdersByWarehouseResult,
)

class CustomerOrderCount(BaseModel):
    """Single customer with its order count.

    Represents one customer and the number of orders they placed.
    """

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    customer_id: int = Field(
        description="Unique identifier for the customer",
        ge=1,
    )
    customer_name: str | None = Field(
        default=None,
        description="Name of the customer (if available)",
    )
    order_count: int = Field(
        description="Number of orders placed by this customer",
        ge=0,
    )
    percentage: float = Field(
        description="Percentage of total orders from this customer",
        ge=0.0,
        le=PERCENTAGE_MAX,
    )


class OrdersByCustomerResponse(BaseResponse):
    """Response model for orders grouped by customer.

    Provides order counts per customer, showing which customers are
    placing the most orders.
    """

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    customers: list[CustomerOrderCount] = Field(
        description="List of customers with order counts, ordered by count descending",
    )
    total_orders: int = Field(
        description="Total number of orders across all customers",
        ge=0,
    )
    total_customers: int = Field(
        description="Total number of unique customers that generated orders",
        ge=0,
    )
    date_range: DateRangeInfo = Field(
        description="Date range that was queried",
    )
    meta: ResponseMeta = Field(
        default_factory=lambda: ResponseMeta(filter_count=None, processing_time=None),
        description="Response metadata including timestamp",
    )

    @classmethod
    def from_result(cls, result: OrdersByCustomerResult, window: OrderCountWindow) -> Self:
        """Shape the grouped counts, each customer with its share of the total.

        Args:
            result: The per-customer counts and the totals, over one window.
            window: The first and last day of the count.

        Returns:
            The response, with the window as its ``date_range``.
        """
        return cls(
            status=ResponseStatus.SUCCESS,
            customers=[
                CustomerOrderCount(
                    customer_id=customer.customer_id,
                    customer_name=customer.customer_name,
                    order_count=customer.order_count,
                    percentage=calculate_percentage(
                        customer.order_count, result.total_orders
                    ),
                )
                for customer in result.customers
            ],
            total_orders=result.total_orders,
            total_customers=result.total_customers,
            date_range=DateRangeInfo.from_window(window),
        )


class ProductOrderCount(BaseModel):
    """Single product with its order count."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    product_id: int = Field(
        description="Unique identifier for the product",
        ge=1,
    )
    product_title: str | None = Field(
        default=None,
        description="Catalog title of the product (if available)",
    )
    order_count: int = Field(
        description="Number of orders associated with this product",
        ge=0,
    )
    percentage: float = Field(
        description="Percentage of total orders from this product",
        ge=0.0,
        le=PERCENTAGE_MAX,
    )


class OrdersByProductResponse(BaseResponse):
    """Response model for orders grouped by product."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    products: list[ProductOrderCount] = Field(
        description="List of products with order counts, ordered by count descending",
    )
    total_orders: int = Field(
        description="Total number of orders across all products",
        ge=0,
    )
    total_products: int = Field(
        description="Total number of unique products that generated orders",
        ge=0,
    )
    date_range: DateRangeInfo = Field(
        description="Date range that was queried",
    )
    meta: ResponseMeta = Field(
        default_factory=lambda: ResponseMeta(filter_count=None, processing_time=None),
        description="Response metadata including timestamp",
    )

    @classmethod
    def from_result(cls, result: OrdersByProductResult, window: OrderCountWindow) -> Self:
        """Shape the grouped counts, each product with its share of the total.

        Args:
            result: The per-product counts and the totals, over one window.
            window: The first and last day of the count.

        Returns:
            The response, with the window as its ``date_range``.
        """
        return cls(
            status=ResponseStatus.SUCCESS,
            products=[
                ProductOrderCount(
                    product_id=p.product_id,
                    product_title=p.product_title,
                    order_count=p.order_count,
                    percentage=calculate_percentage(p.order_count, result.total_orders),
                )
                for p in result.products
            ],
            total_orders=result.total_orders,
            total_products=result.total_products,
            date_range=DateRangeInfo.from_window(window),
        )


class StoreOrderCount(BaseModel):
    """Single store with its order count."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    store_id: int = Field(
        description="Unique identifier for the store",
        ge=1,
    )
    store_name: str | None = Field(
        default=None,
        description="Name of the store (if available)",
    )
    order_count: int = Field(
        description="Number of orders associated with this store",
        ge=0,
    )
    percentage: float = Field(
        description="Percentage of total orders from this store",
        ge=0.0,
        le=PERCENTAGE_MAX,
    )


class OrdersByStoreResponse(BaseResponse):
    """Response model for orders grouped by store."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    stores: list[StoreOrderCount] = Field(
        description="List of stores with order counts, ordered by count descending",
    )
    total_orders: int = Field(
        description="Total number of orders across all stores",
        ge=0,
    )
    total_stores: int = Field(
        description="Total number of unique stores that generated orders",
        ge=0,
    )
    date_range: DateRangeInfo = Field(
        description="Date range that was queried",
    )
    meta: ResponseMeta = Field(
        default_factory=lambda: ResponseMeta(filter_count=None, processing_time=None),
        description="Response metadata including timestamp",
    )

    @classmethod
    def from_result(
        cls, result: OrdersByStoreResult, window: OrderCountWindow
    ) -> Self:
        """Shape the grouped counts, each store with its share of the total.

        Args:
            result: The per-store counts and the totals, over one window.
            window: The first and last day of the count.

        Returns:
            The response, with the window as its ``date_range``.
        """
        return cls(
            status=ResponseStatus.SUCCESS,
            stores=[
                StoreOrderCount(
                    store_id=s.store_id,
                    store_name=s.store_name,
                    order_count=s.order_count,
                    percentage=calculate_percentage(s.order_count, result.total_orders),
                )
                for s in result.stores
            ],
            total_orders=result.total_orders,
            total_stores=result.total_stores,
            date_range=DateRangeInfo.from_window(window),
        )


class WarehouseOrderCount(BaseModel):
    """Single warehouse with its order count."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    warehouse_id: int = Field(
        description="Unique identifier for the warehouse",
        ge=1,
    )
    warehouse_name: ServedWarehouseName = Field(
        default=FieldAbsence.UNSET.value,
        description=(
            "Name of the warehouse, or ``unset`` when it has none (test with "
            "``FieldAbsence.is_absent``). Never null."
        ),
    )
    order_count: int = Field(
        description="Number of orders associated with this warehouse",
        ge=0,
    )
    percentage: float = Field(
        description="Percentage of total orders from this warehouse",
        ge=0.0,
        le=PERCENTAGE_MAX,
    )


class OrdersByWarehouseResponse(BaseResponse):
    """Response model for orders grouped by warehouse."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
        frozen=True,
    )

    warehouses: list[WarehouseOrderCount] = Field(
        description="List of warehouses with order counts, ordered by count descending",
    )
    total_orders: int = Field(
        description="Total number of orders across all warehouses",
        ge=0,
    )
    total_warehouses: int = Field(
        description="Total number of unique warehouses that generated orders",
        ge=0,
    )
    date_range: DateRangeInfo = Field(
        description="Date range that was queried",
    )
    meta: ResponseMeta = Field(
        default_factory=lambda: ResponseMeta(filter_count=None, processing_time=None),
        description="Response metadata including timestamp",
    )

    @classmethod
    def from_result(cls, result: OrdersByWarehouseResult, window: OrderCountWindow) -> Self:
        """Shape the grouped counts, each warehouse with its share of the total.

        Args:
            result: The per-warehouse counts and the totals, over one window.
            window: The first and last day of the count.

        Returns:
            The response, with the window as its ``date_range``.
        """
        return cls(
            status=ResponseStatus.SUCCESS,
            warehouses=[
                WarehouseOrderCount(
                    warehouse_id=wh.warehouse_id,
                    warehouse_name=served_warehouse_name(wh.warehouse_name),
                    order_count=wh.order_count,
                    percentage=calculate_percentage(wh.order_count, result.total_orders),
                )
                for wh in result.warehouses
            ],
            total_orders=result.total_orders,
            total_warehouses=result.total_warehouses,
            date_range=DateRangeInfo.from_window(window),
        )
