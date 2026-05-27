from typing import Any, Dict, List, Tuple

from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_SetSRID
from sqlalchemy import Boolean, Integer, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.listing import Listing
from app.schemas.listing import CategoryEnum, SearchListingsRequest, SortFieldEnum, SortOrderEnum


class SearchService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def search(
        self, params: SearchListingsRequest, accept_language: str
    ) -> Tuple[List[Dict[str, Any]], int]:
        query = select(
            Listing.id,
            Listing.category,
            Listing.title,
            Listing.description,
            Listing.price,
            Listing.currency,
            Listing.is_negotiable,
            Listing.address,
            Listing.created_at,
            Listing.updated_at,
            Listing.extra_fields,
        ).where(Listing.category == params.category.value)
        if params.price_min is not None:
            query = query.where(Listing.price >= params.price_min)
        if params.price_max is not None:
            query = query.where(Listing.price <= params.price_max)
        if params.is_negotiable is not None:
            query = query.where(Listing.is_negotiable == params.is_negotiable)
        if params.category == CategoryEnum.REAL_ESTATE:
            if params.property_type:
                query = query.where(
                    Listing.extra_fields["property_type"].astext == params.property_type
                )
            if params.rooms_min:
                query = query.where(
                    Listing.extra_fields["rooms_min"].astext.cast(Integer) >= params.rooms_min
                )
        elif params.category == CategoryEnum.CARS:
            if params.brand:
                query = query.where(Listing.extra_fields["brand"].astext == params.brand)
            if params.year_from:
                query = query.where(
                    Listing.extra_fields["year"].astext.cast(Integer) >= params.year_from
                )
        elif params.category == CategoryEnum.JOBS:
            if params.remote is not None:
                query = query.where(
                    Listing.extra_fields["remote"].astext.cast(Boolean) == params.remote
                )
        if params.lat is not None and params.lng is not None and params.radius_km is not None:
            point = ST_SetSRID(ST_MakePoint(params.lng, params.lat), 4326)
            query = query.where(ST_DWithin(Listing.location, point, params.radius_km * 1000))
        sort_column = {
            SortFieldEnum.CREATED_AT: Listing.created_at,
            SortFieldEnum.PRICE: Listing.price,
            SortFieldEnum.RELEVANCE: Listing.created_at,
        }[params.sort_by]
        if params.sort_order == SortOrderEnum.ASC:
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query)
        offset = (params.page - 1) * params.per_page
        query = query.offset(offset).limit(params.per_page)
        result = await self.db.execute(query)
        rows = result.all()
        lang = accept_language.split(",")[0].split(";")[0].split("-")[0]
        if lang not in ["ru", "en", "pl"]:
            lang = "en"
        listings = []
        for row in rows:
            listing_dict = {
                "id": row.id,
                "category": row.category,
                "title": row.title.get(lang, row.title.get("en", "")),
                "description": row.description.get(lang, row.description.get("en", "")),
                "price": row.price,
                "currency": row.currency,
                "is_negotiable": row.is_negotiable,
                "address": row.address,
                "created_at": row.created_at,
                "updated_at": row.updated_at,
                "extra_fields": row.extra_fields,
            }
            listings.append(listing_dict)
        return listings, total
