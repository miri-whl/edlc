"""Supplier repository for a made-up shop.

Group G2: ``delete`` is the same method in three repositories, renamed per entity.
"""

from uuid import UUID

from loguru import logger
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from shop.db.errors import NotFoundError, RepositoryInternalError
from shop.db.models import Supplier, SupplierInput, EntityType
from shop.db.repository import StandardRepository, apply_partial_update
from shop.db.update_rules import SUPPLIER_UPDATE_RULES as _SUPPLIER_UPDATE_RULES

class SupplierRepository(StandardRepository[Supplier, SupplierInput]): 
    """Repository for supplier operations following the repository pattern.

    Create one repository and call its methods with a session each time. The
    repository holds no state between calls.
    """

    def __init__(self) -> None:
        """Initialize the repository."""
        super().__init__(Supplier)

        # What a duplicate supplier is called
        self._duplicate_error_msg = "Supplier with this name already exists"
        self._duplicate_log_msg = "Duplicate supplier name"

    # ========================================================================
    # Supplier CRUD Operations
    # ========================================================================

    def update(
        self,
        session: Session,
        entity_id: int | str | UUID,
        data: BaseModel,
        commit: bool = True,
    ) -> Supplier:
        """Update an existing supplier.

        Args:
            session: Database session
            entity_id: ID of supplier to update
            data: Supplier update data as Pydantic model
            commit: Whether to commit the transaction

        Returns:
            The updated supplier

        Raises:
            NotFoundError: If supplier not found
            RepositoryInternalError: For database errors
        """
        try:
            supplier = self.get_by_id(session, entity_id)

            if not supplier:
                raise NotFoundError(
                    f"Supplier with id {entity_id} not found",
                    entity_type=EntityType.SUPPLIER,
                    entity_id=entity_id,
                )

            # Update fields
            apply_partial_update(
                supplier, data, _SUPPLIER_UPDATE_RULES, entity_id=entity_id
            )

            if commit:
                session.commit()
                session.refresh(supplier)

            logger.info("Supplier updated successfully: id={}", entity_id)
            return supplier

        except NotFoundError:
            raise
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(
                "Database error updating supplier",
                exc_info=True,
            )
            raise RepositoryInternalError(
                f"Database error: {e!s}",
            ) from e

    def delete(
        self,
        session: Session,
        entity_id: int | str | UUID,
        commit: bool = True,
    ) -> None:
        """Delete a supplier.

        Args:
            session: Database session
            entity_id: ID of supplier to delete
            commit: Whether to commit the transaction

        Raises:
            NotFoundError: If supplier not found
            RepositoryInternalError: For database errors
        Returns:
            None: None.

        """
        try:
            supplier = self.get_by_id(session, entity_id)

            if not supplier:
                raise NotFoundError(
                    f"Supplier with id {entity_id} not found",
                    entity_type=EntityType.SUPPLIER,
                    entity_id=entity_id,
                )

            session.delete(supplier)

            if commit:
                session.commit()

            logger.info("Supplier deleted successfully: id={}", entity_id)

        except NotFoundError:
            raise
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(
                "Database error deleting supplier",
                exc_info=True,
            )
            raise RepositoryInternalError(
                f"Database error: {e!s}",
            ) from e

    def get_by_id(
        self,
        session: Session,
        entity_id: int | str | UUID,
        shop_id: int | None = None,
    ) -> Supplier | None:
        """Get supplier by ID.

        Args:
            session: Database session
            entity_id: Supplier ID
            shop_id: Optional shop ID filter (unused)

        Returns:
            Supplier if found, None otherwise
        """
        return session.query(Supplier).filter(Supplier.id == entity_id).first()
