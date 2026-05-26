from collections.abc import Sequence

from sqlalchemy import delete, func, or_, select, and_
from sqlalchemy.orm import Session

from phases.p2_storage.etl import cuisines_from_storage, cuisines_to_storage
from phases.p2_storage.models.restaurant import RestaurantORM
from phases.p2_storage.models.schemas import RestaurantOut, RestaurantRecord


class RestaurantRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def count(self) -> int:
        count_stmt = select(func.count()).select_from(RestaurantORM)
        return self._session.scalar(count_stmt) or 0

    def replace_all(self, records: Sequence[RestaurantRecord]) -> int:
        self._session.execute(delete(RestaurantORM))
        for record in records:
            self._session.add(self._to_orm(record))
        self._session.commit()
        return len(records)

    def list_locations(self) -> list[str]:
        rows = self._session.scalars(
            select(RestaurantORM.location)
            .distinct()
            .where(RestaurantORM.location.is_not(None))
            .order_by(RestaurantORM.location)
        ).all()
        return list(rows)

    def list_localities(self) -> list[str]:
        rows = self._session.scalars(
            select(RestaurantORM.locality)
            .distinct()
            .where(RestaurantORM.locality.is_not(None))
            .order_by(RestaurantORM.locality)
        ).all()
        return list(rows)

    def list_cuisines(self) -> list[str]:
        rows = self._session.scalars(select(RestaurantORM.cuisines)).all()
        cuisines: set[str] = set()
        for row in rows:
            for cuisine in cuisines_from_storage(row):
                cuisines.add(cuisine)
        return sorted(cuisines, key=str.lower)

    def filter_restaurants(
        self,
        *,
        localities: list[str],
        min_cost: int,
        max_cost: int,
        cuisines: list[str],
        min_rating: float,
        limit: int = 25,
    ) -> list[RestaurantOut]:
        cost_filter = or_(
            RestaurantORM.cost_for_two.is_(None),
            and_(
                RestaurantORM.cost_for_two >= min_cost,
                RestaurantORM.cost_for_two <= max_cost,
            ),
        )
        query = select(RestaurantORM).where(
            RestaurantORM.locality.in_(localities),
            RestaurantORM.rating >= min_rating,
            cost_filter,
        )

        if cuisines:
            cuisine_filters = [RestaurantORM.cuisines.ilike(f"%{c}%") for c in cuisines]
            query = query.where(or_(*cuisine_filters))

        query = query.order_by(RestaurantORM.rating.desc()).limit(limit)
        rows = self._session.scalars(query).all()
        return [self._to_out(row) for row in rows]

    @staticmethod
    def _to_orm(record: RestaurantRecord) -> RestaurantORM:
        return RestaurantORM(
            name=record.name,
            location=record.location,
            locality=record.locality,
            cuisines=cuisines_to_storage(record.cuisines),
            rating=record.rating,
            cost_for_two=record.cost_for_two,
            budget_tier=record.budget_tier,
            address=record.address,
            url=record.url,
            source=record.source,
        )

    @staticmethod
    def _to_out(row: RestaurantORM) -> RestaurantOut:
        return RestaurantOut(
            id=row.id,
            name=row.name,
            location=row.location,
            locality=row.locality,
            cuisines=cuisines_from_storage(row.cuisines),
            rating=row.rating,
            cost_for_two=row.cost_for_two,
            budget_tier=row.budget_tier,
            address=row.address,
            url=row.url,
            source=row.source,
            created_at=row.created_at,
        )
