"""Brand repository for a made-up shop.

Group G2: ``delete`` is the same method in three repositories, renamed per entity.
"""

from uuid import UUID

from loguru import logger
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from shop.db.errors import NotFoundError, RepositoryInternalError
from shop.db.models import Brand, BrandInput, BrandState, EntityType
from shop.db.repository import StandardRepository, apply_partial_update
from shop.db.update_rules import BRAND_UPDATE_RULES as _BRAND_UPDATE_RULES

class BrandRepository(StandardRepository[Brand, BrandInput]): 
    """Repository for brand operations.

    Provides standard CRUD plus lookup methods:
    - find_by_code: lookup by the brand's string code
    - find_or_create: idempotent create that tolerates a concurrent insert
    """

    def __init__(self) -> None:
        """Initialize the repository."""
        super().__init__(Brand)
        self._duplicate_error_msg = "Brand with this code already exists"
        self._duplicate_log_msg = "Duplicate brand code"


    def update(
        self,
        session: Session,
        entity_id: int | str | UUID,
        data: BaseModel,
        commit: bool = True,
        *,
        state: BrandState | None = None,
    ) -> Brand:
        """Update an existing brand's admin fields, and move its state when one is asked for.

        The fields and the state are saved together. A ``state`` inside ``data`` has no effect, so
        a caller who wants to move the brand passes ``state`` itself.

        Args:
            session: Database session.
            entity_id: Synthetic ID of the brand to update.
            data: Brand update data as Pydantic model.
            commit: Whether to commit the transaction.
            state: The brand's new state. ``None`` keeps the old one.

        Returns:
            The updated brand.

        Raises:
            NotFoundError: If brand not found.
            InvalidTransitionError: If the brand can't move to ``state`` (answered 409).
            RepositoryInternalError: For database errors.
        """
        try:
            brand = self.get_by_id(session, entity_id)
            if not brand:
                raise NotFoundError(
                    f"Brand with id {entity_id} not found",
                    entity_type=EntityType.BRAND,
                    entity_id=entity_id,
                )

            if state is not None:
                brand.move_to(state)
            apply_partial_update(brand, data, _BRAND_UPDATE_RULES, entity_id=entity_id)

            if commit:
                session.commit()
                session.refresh(brand)

            logger.info("Brand updated: id={}", entity_id)
            return brand

        except NotFoundError:
            raise
        except SQLAlchemyError as e:
            session.rollback()
            logger.error("Database error updating brand", exc_info=True)
            raise RepositoryInternalError(f"Database error: {e!s}") from e

    def delete(
        self,
        session: Session,
        entity_id: int | str | UUID,
        commit: bool = True,
    ) -> None:
        """Delete a brand.

        Args:
            session: Database session.
            entity_id: Synthetic ID of the brand to delete.
            commit: Whether to commit the transaction.

        Returns:
            None.

        Raises:
            NotFoundError: If brand not found.
            RepositoryInternalError: For database errors.
        """
        try:
            brand = self.get_by_id(session, entity_id)
            if not brand:
                raise NotFoundError(
                    f"Brand with id {entity_id} not found",
                    entity_type=EntityType.BRAND,
                    entity_id=entity_id,
                )

            session.delete(brand)
            if commit:
                session.commit()

            logger.info("Brand deleted: id={}", entity_id)

        except NotFoundError:
            raise
        except SQLAlchemyError as e:
            session.rollback()
            logger.error("Database error deleting brand", exc_info=True)
            raise RepositoryInternalError(f"Database error: {e!s}") from e

    def get_by_id(
        self,
        session: Session,
        entity_id: int | str | UUID,
        shop_id: int | None = None,
    ) -> Brand | None:
        """Get brand by synthetic ID.

        Args:
            session: Database session.
            entity_id: Brand synthetic ID.
            shop_id: Optional shop filter.

        Returns:
            Brand if found, None otherwise.
        """
        query = session.query(Brand).filter(Brand.id == entity_id)
        if shop_id is not None:
            query = query.filter(Brand.shop_id == shop_id)
        return query.first()
