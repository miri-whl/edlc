"""CRUD routes for coupons in a made-up shop (version 1).

Group G4: every handler maps ``RepositoryInternalError`` to HTTP 500 with the same
six-line ``except`` block.
"""

import logging

from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query, status

from shop.api.auth import (
    ADMIN_KEY_403_RESPONSE,
    require_admin_key,
    require_read_key,
)
from shop.api.errors import ErrorResponse
from shop.db.errors import (
    DuplicateError,
    NotFoundError,
    RepositoryInternalError,
    ValidationError,
)
from shop.db.coupon_repository import (
    CouponRepository,
    coupons,
)
from shop.db.coupon_repository import (
    create_coupon as create_stored_coupon,
)
from shop.db.coupon_repository import (
    get_coupon as get_stored_coupon,
)
from shop.db.coupon_repository import (
    update_coupon as update_stored_coupon,
)
from shop.db.coupon_repository import (
    upsert_coupon as upsert_stored_coupon,
)
from shop.db.session import get_db
from shop.db.session_handle import DbSession

from .models.crud import (
    CouponCreateModel,
    CouponListResponse,
    CouponResponseModel,
    CouponUpdateModel,
)

router = APIRouter(prefix="/v1/coupons")
logger = logging.getLogger(__name__)


@router.post(
    "",
    response_model=CouponResponseModel,
    status_code=status.HTTP_201_CREATED,
    summary="Create a New Coupon",
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": "Bad Request",
        },
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Unauthorized",
        },
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponse,
            "description": "Coupon already exists",
        },
        status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE,
    },
)
def create_coupon(
    coupon_in: CouponCreateModel = Body(...),  # noqa: B008
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> CouponResponseModel:
    """Create a new coupon.

    Args:
        coupon_in: Coupon creation data
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        CouponResponseModel: Created coupon
    """
    try:
        coupon = create_stored_coupon(db, coupon_in)
        logger.info("Coupon created successfully: id={}", coupon.id)
        return CouponResponseModel.from_record(coupon)
    except ValidationError as e:
        logger.warning("Validation error creating coupon: {}", str(e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e
    except DuplicateError as e:
        logger.warning("Duplicate coupon: {}", str(e))
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e
    except RepositoryInternalError as e:
        logger.error("Internal error creating coupon: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.put(
    "/upsert",
    response_model=CouponResponseModel,
    status_code=status.HTTP_200_OK,
    summary="Create or Update Coupon (Upsert)",
    responses={status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE},
)
def upsert_coupon(
    coupon_in: CouponCreateModel = Body(...),  # noqa: B008
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> CouponResponseModel:
    """Create or update a coupon (upsert pattern).

    Args:
        coupon_in: Coupon creation data
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        CouponResponseModel: Created or updated coupon
    """
    try:
        outcome = upsert_stored_coupon(db, coupon_in)
        logger.info("Coupon {} successfully: id={}", outcome.action, outcome.entity.id)
        return CouponResponseModel.from_record(outcome.entity)
    except ValidationError as e:
        logger.warning("Validation error in upsert: {}", str(e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e
    except RepositoryInternalError as e:
        logger.error("Internal error in upsert: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.get(
    "/{coupon_id}",
    response_model=CouponResponseModel,
    status_code=status.HTTP_200_OK,
    summary="Get Coupon by ID",
)
def get_coupon(
    coupon_id: int = Path(..., description="Coupon ID", ge=1),
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_read_key),
) -> CouponResponseModel:
    """Get a coupon by ID.

    Args:
        coupon_id: Coupon ID
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        CouponResponseModel: Coupon details
    """
    try:
        return CouponResponseModel.from_record(get_stored_coupon(db, coupon_id))
    except NotFoundError as e:
        logger.warning("Coupon not found: {}", str(e))
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    except RepositoryInternalError as e:
        logger.error("Internal error getting coupon: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.get(
    "",
    response_model=CouponListResponse,
    status_code=status.HTTP_200_OK,
    summary="List Coupons",
)
def list_coupons(
    vendor: str | None = Query(None, description="Filter by vendor"),
    is_active: bool | None = Query(
        None,
        description="Only active (true) or only inactive (false) coupons; omit for both",
    ),
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_read_key),
) -> CouponListResponse:
    """List coupons, filtered by vendor and by active status when given (both apply together).

    Args:
        vendor: Filter by vendor name
        is_active: Only active (true) or only inactive (false) coupons
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        CouponListResponse: List of coupons
    """
    try:
        found = coupons(db, vendor=vendor, active=is_active)
        return CouponListResponse(
            coupons=[CouponResponseModel.from_record(coupon) for coupon in found],
            total=len(found),
        )
    except RepositoryInternalError as e:
        logger.error("Internal error listing coupons: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.patch(
    "/{coupon_id}",
    response_model=CouponResponseModel,
    status_code=status.HTTP_200_OK,
    summary="Update Coupon",
    responses={status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE},
)
def update_coupon(
    coupon_id: int = Path(..., description="Coupon ID", ge=1),
    coupon_in: CouponUpdateModel = Body(...),  # noqa: B008
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> CouponResponseModel:
    """Update an existing coupon.

    Args:
        coupon_id: Coupon ID
        coupon_in: Coupon update data
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        CouponResponseModel: Updated coupon
    """
    try:
        coupon = update_stored_coupon(db, coupon_id, coupon_in)
        logger.info("Coupon updated successfully: id={}", coupon_id)
        return CouponResponseModel.from_record(coupon)
    except NotFoundError as e:
        logger.warning("Coupon not found: {}", str(e))
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    except ValidationError as e:
        logger.warning("Validation error updating coupon: {}", str(e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e
    except RepositoryInternalError as e:
        logger.error("Internal error updating coupon: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.delete(
    "/{coupon_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
    summary="Delete Coupon",
    responses={status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE},
)
def delete_coupon(
    coupon_id: int = Path(..., description="Coupon ID", ge=1),
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> None:
    """Delete a coupon.

    Args:
        coupon_id: Coupon ID
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        None
    """
    try:
        repo = CouponRepository()
        repo.delete(db, coupon_id)
        logger.info("Coupon deleted successfully: id={}", coupon_id)
    except NotFoundError as e:
        logger.warning("Coupon not found: {}", str(e))
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    except RepositoryInternalError as e:
        logger.error("Internal error deleting coupon: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e
