from datetime import datetime
from math import ceil

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants import (
    DEFAULT_PAGE_SIZE,
    MAX_LAT,
    MAX_LON,
    MAX_PAGE_SIZE,
    MAX_RADIUS,
    MAX_YEAR,
    MIN_LAT,
    MIN_LON,
    MIN_YEAR,
)
from app.core.exceptions import ValidationError
from app.db.session import get_db
from app.schemas.listing import ListingResponse, SearchListingsRequest, SearchListingsResponse
from app.services.cache import cache_service
from app.services.search import SearchService

router = APIRouter()


@router.get("/search", response_model=SearchListingsResponse)
async def search_listings(
    request: Request,
    category: str = Query(..., description="Category: real_estate, cars, jobs, electronics"),
    price_min: float = Query(None, ge=0),
    price_max: float = Query(None, ge=0),
    is_negotiable: bool = None,
    created_from: str = None,
    created_to: str = None,
    property_type: str = None,
    rooms_min: int = Query(None, ge=0, le=20),
    area_m2_min: float = None,
    brand: str = None,
    year_from: int = Query(None, ge=MIN_YEAR, le=MAX_YEAR),
    mileage_km_max: int = Query(None, ge=0),
    experience_years_min: int = Query(None, ge=0),
    remote: bool = None,
    salary_type: str = None,
    condition: str = None,
    lat: float = Query(None, ge=MIN_LAT, le=MAX_LAT),
    lng: float = Query(None, ge=MIN_LON, le=MAX_LON),
    radius_km: float = Query(None, ge=0, le=MAX_RADIUS),
    sort_by: str = "created_at",
    sort_order: str = "desc",
    page: int = Query(1, ge=1),
    per_page: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: AsyncSession = Depends(get_db),
):
    created_from_dt = None
    created_to_dt = None
    if created_from:
        try:
            created_from_dt = datetime.fromisoformat(created_from.replace("Z", "+00:00"))
        except:
            raise ValidationError(
                "Invalid created_from format. Use ISO format (e.g., 2024-01-01T00:00:00Z)"
            )
    if created_to:
        try:
            created_to_dt = datetime.fromisoformat(created_to.replace("Z", "+00:00"))
        except:
            raise ValidationError("Invalid created_to format. Use ISO format")

    try:
        search_request = SearchListingsRequest(
            category=category,
            price_min=price_min,
            price_max=price_max,
            is_negotiable=is_negotiable,
            created_from=created_from_dt,
            created_to=created_to_dt,
            property_type=property_type,
            rooms_min=rooms_min,
            area_m2_min=area_m2_min,
            brand=brand,
            year_from=year_from,
            mileage_km_max=mileage_km_max,
            experience_years_min=experience_years_min,
            remote=remote,
            salary_type=salary_type,
            condition=condition,
            lat=lat,
            lng=lng,
            radius_km=radius_km,
            sort_by=sort_by,
            sort_order=sort_order,
            page=page,
            per_page=per_page,
        )
    except ValueError as e:
        raise ValidationError(str(e))

    accept_language = request.headers.get("Accept-Language", "en")
    cache_params = search_request.model_dump(exclude_none=True)
    cached_result = await cache_service.get(cache_params, accept_language)

    if cached_result:
        return SearchListingsResponse(**cached_result)

    search_service = SearchService(db)
    listings, total = await search_service.search(search_request, accept_language)
    total_pages = ceil(total / per_page) if total > 0 else 0
    applied_filters = search_request.model_dump(exclude_none=True)

    response_data = {
        "success": True,
        "data": [
            {
                "id": listing["id"],
                "category": listing["category"],
                "title": listing["title"],
                "description": listing["description"],
                "price": listing["price"],
                "currency": listing["currency"],
                "is_negotiable": listing["is_negotiable"],
                "location": None,
                "created_at": (
                    listing["created_at"].isoformat()
                    if hasattr(listing["created_at"], "isoformat")
                    else listing["created_at"]
                ),
                "updated_at": (
                    listing["updated_at"].isoformat()
                    if hasattr(listing["updated_at"], "isoformat")
                    else listing["updated_at"]
                ),
                "extra_fields": listing["extra_fields"],
            }
            for listing in listings
        ],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total_items": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
        "applied_filters": applied_filters,
    }

    await cache_service.set(cache_params, accept_language, response_data, ttl=300)

    return SearchListingsResponse(**response_data)
