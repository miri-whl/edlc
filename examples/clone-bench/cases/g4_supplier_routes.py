"""CRUD routes for suppliers in a made-up shop (version 1).

Group G4: every handler maps ``RepositoryInternalError`` to HTTP 500 with the same
six-line ``except`` block.
"""

import logging

from fastapi import APIRouter, Body, Depends, HTTPException, Path, status

from shop.api.auth import (
    ADMIN_KEY_403_RESPONSE,
    require_admin_key,
    require_read_key,
)
from shop.api.errors import ErrorResponse
from shop.db import supplier_repository
from shop.db.supplier_repository import (
    SupplierRepository,
)
from shop.db.errors import (
    DuplicateError,
    NotFoundError,
    RepositoryInternalError,
    ValidationError,
)
from shop.db.session import get_db
from shop.db.session_handle import DbSession

from .models.crud import (
    SupplierCreateModel,
    SupplierListResponse,
    SupplierResponseModel,
    SupplierUpdateModel,
)

router = APIRouter(prefix="/v1/suppliers")
logger = logging.getLogger(__name__)


@router.post(
    "",
    response_model=SupplierResponseModel,
    status_code=status.HTTP_201_CREATED,
    summary="Create a New Supplier",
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
            "description": "Supplier already exists",
        },
        status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE,
    },
)
def create_supplier(
    supplier_in: SupplierCreateModel = Body(...),  # noqa: B008
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> SupplierResponseModel:
    """Create a new supplier.

    Args:
        supplier_in: Supplier creation data
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        Created supplier

    Raises:
        HTTPException: 400 for validation errors, 409 for duplicates
    """
    try:
        supplier = supplier_repository.create_supplier(db, supplier_in)

        logger.info("Supplier created successfully: id={}", supplier.id)
        return SupplierResponseModel.from_record(supplier)

    except ValidationError as e:
        logger.warning("Validation error creating supplier: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except DuplicateError as e:
        logger.warning("Duplicate supplier: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        ) from e
    except RepositoryInternalError as e:
        logger.error("Internal error creating supplier: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.put(
    "/upsert",
    response_model=SupplierResponseModel,
    status_code=status.HTTP_200_OK,
    summary="Create or Update Supplier (Upsert)",
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": "Bad Request",
        },
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Unauthorized",
        },
        status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE,
    },
)
def upsert_supplier(
    supplier_in: SupplierCreateModel = Body(...),  # noqa: B008
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> SupplierResponseModel:
    """Create or update a supplier (upsert pattern).

    If a supplier with the same name exists, it will be updated.
    Otherwise, a new supplier will be created.

    Args:
        supplier_in: Supplier creation/update data
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        Created or updated supplier

    Raises:
        HTTPException: 400 for validation errors
    """
    try:
        outcome = supplier_repository.upsert_supplier(db, supplier_in)

        logger.info(
            "Supplier {} successfully: id={}", outcome.action, outcome.entity.id
        )

        return SupplierResponseModel.from_record(outcome.entity)

    except ValidationError as e:
        logger.warning("Validation error in upsert: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except RepositoryInternalError as e:
        logger.error("Internal error in upsert: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.get(
    "/{supplier_id}",
    response_model=SupplierResponseModel,
    status_code=status.HTTP_200_OK,
    summary="Get Supplier by ID",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Unauthorized",
        },
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "Supplier not found",
        },
    },
)
def get_supplier(
    supplier_id: int = Path(..., description="Supplier ID", ge=1),
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_read_key),
) -> SupplierResponseModel:
    """Get a supplier by ID.

    Args:
        supplier_id: Supplier ID
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        Supplier details

    Raises:
        HTTPException: 404 if supplier not found
    """
    try:
        supplier = supplier_repository.get_supplier(db, supplier_id)
        return SupplierResponseModel.from_record(supplier)

    except NotFoundError as e:
        logger.warning("Supplier not found: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except RepositoryInternalError as e:
        logger.error("Internal error getting supplier: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.get(
    "",
    response_model=SupplierListResponse,
    status_code=status.HTTP_200_OK,
    summary="List All Suppliers",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Unauthorized",
        },
    },
)
def list_suppliers(
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_read_key),
) -> SupplierListResponse:
    """List all suppliers.

    Args:
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        List of all suppliers
    """
    try:
        suppliers = supplier_repository.list_suppliers(db)

        return SupplierListResponse(
            suppliers=[
                SupplierResponseModel.from_record(m) for m in suppliers
            ],
            total=len(suppliers),
        )

    except RepositoryInternalError as e:
        logger.error("Internal error listing suppliers: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.patch(
    "/{supplier_id}",
    response_model=SupplierResponseModel,
    status_code=status.HTTP_200_OK,
    summary="Update Supplier",
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": "Bad Request",
        },
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Unauthorized",
        },
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "Supplier not found",
        },
        status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE,
    },
)
def update_supplier(
    supplier_id: int = Path(..., description="Supplier ID", ge=1),
    supplier_in: SupplierUpdateModel = Body(...),  # noqa: B008
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> SupplierResponseModel:
    """Update an existing supplier.

    Args:
        supplier_id: Supplier ID
        supplier_in: Supplier update data
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        Updated supplier

    Raises:
        HTTPException: 404 if supplier not found, 400 for validation errors
    """
    try:
        supplier = supplier_repository.update_supplier(
            db, supplier_id, supplier_in
        )

        logger.info("Supplier updated successfully: id={}", supplier_id)
        return SupplierResponseModel.from_record(supplier)

    except NotFoundError as e:
        logger.warning("Supplier not found: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except ValidationError as e:
        logger.warning("Validation error updating supplier: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except RepositoryInternalError as e:
        logger.error("Internal error updating supplier: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e


@router.delete(
    "/{supplier_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
    summary="Delete Supplier",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Unauthorized",
        },
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "Supplier not found",
        },
        status.HTTP_403_FORBIDDEN: ADMIN_KEY_403_RESPONSE,
    },
)
def delete_supplier(
    supplier_id: int = Path(..., description="Supplier ID", ge=1),
    db: DbSession = Depends(get_db),
    shop_id: int = Depends(require_admin_key),
) -> None:
    """Delete a supplier.

    Args:
        supplier_id: Supplier ID
        db: Database session
        shop_id: Shop ID from API key

    Returns:
        None

    Raises:
        HTTPException: 404 if supplier not found
    """
    try:
        SupplierRepository().delete(db, supplier_id)

        logger.info("Supplier deleted successfully: id={}", supplier_id)

    except NotFoundError as e:
        logger.warning("Supplier not found: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except RepositoryInternalError as e:
        logger.error("Internal error deleting supplier: {}", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from e
