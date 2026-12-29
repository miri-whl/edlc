"""Category repository for a made-up shop.

Group G2: ``delete`` is the same method in three repositories, renamed per entity.
"""

from uuid import UUID

from loguru import logger
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from shop.db.errors import NotFoundError, RepositoryInternalError
from shop.db.models import Category, CategoryInput, EntityType
from shop.db.repository import StandardRepository, apply_partial_update
from shop.db.update_rules import CATEGORY_UPDATE_RULES as _CATEGORY_UPDATE_RULES

class CategoryRepository(StandardRepository[Category, CategoryInput]): 
    """Repository for category operations.

    Provides standard CRUD plus lookup methods:
    - find_by_code: lookup by the category's string code
    - find_or_create: idempotent create that tolerates a concurrent insert
    """

    def __init__(self) -> None:
        """Initialize the repository."""
        super().__init__(Category)
        self._duplicate_error_msg = "Category with this code already exists"
        self._duplicate_log_msg = "Duplicate category code"


    def update(
        self,
        session: Session,
        entity_id: int | str | UUID,
        data: BaseModel,
        commit: bool = True,
    ) -> Category:
        """Update an existing category.

        Args:
            session: Database session.
            entity_id: Synthetic ID of the category to update.
            data: Category update data as Pydantic model.
            commit: Whether to commit the transaction.

        Returns:
            The updated category.

        Raises:
            NotFoundError: If category not found.
            RepositoryInternalError: For database errors.
        """
        try:
            category = self.get_by_id(session, entity_id)
            if not category:
                raise NotFoundError(
                    f"Category with id {entity_id} not found",
                    entity_type=EntityType.CATEGORY,
                    entity_id=entity_id,
                )

            apply_partial_update(
                category, data, _CATEGORY_UPDATE_RULES, entity_id=entity_id
            )

            if commit:
                session.commit()
                session.refresh(category)

            logger.info("Category updated: id={}", entity_id)
            return category

        except NotFoundError:
            raise
        except SQLAlchemyError as e:
            session.rollback()
            logger.error("Database error updating category", exc_info=True)
            raise RepositoryInternalError(f"Database error: {e!s}") from e

    def delete(
        self,
        session: Session,
        entity_id: int | str | UUID,
        commit: bool = True,
    ) -> None:
        """Delete a category.

        Args:
            session: Database session.
            entity_id: Synthetic ID of the category to delete.
            commit: Whether to commit the transaction.

        Raises:
            NotFoundError: If category not found.
            RepositoryInternalError: For database errors.

        Returns:
            None: None.

        """
        try:
            category = self.get_by_id(session, entity_id)
            if not category:
                raise NotFoundError(
                    f"Category with id {entity_id} not found",
                    entity_type=EntityType.CATEGORY,
                    entity_id=entity_id,
                )

            session.delete(category)
            if commit:
                session.commit()

            logger.info("Category deleted: id={}", entity_id)

        except NotFoundError:
            raise
        except SQLAlchemyError as e:
            session.rollback()
            logger.error("Database error deleting category", exc_info=True)
            raise RepositoryInternalError(f"Database error: {e!s}") from e

    def get_by_id(
        self,
        session: Session,
        entity_id: int | str | UUID,
        shop_id: int | None = None,
    ) -> Category | None:
        """Get category by synthetic ID.

        Args:
            session: Database session.
            entity_id: Category synthetic ID.
            shop_id: Unused (kept for interface compatibility).

        Returns:
            Category if found, None otherwise.
        """
        return session.query(Category).filter(Category.id == entity_id).first()
