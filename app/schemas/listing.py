from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, model_validator


class CategoryEnum(str, Enum):
    REAL_ESTATE = "real_estate"
    CARS = "cars"
    JOBS = "jobs"
    ELECTRONICS = "electronics"


class SortFieldEnum(str, Enum):
    CREATED_AT = "created_at"
    PRICE = "price"
    RELEVANCE = "relevance"


class SortOrderEnum(str, Enum):
    ASC = "asc"
    DESC = "desc"


class SearchListingsRequest(BaseModel):
    category: CategoryEnum
    price_min: Optional[float] = Field(None, ge=0)
    price_max: Optional[float] = Field(None, ge=0)
    is_negotiable: Optional[bool] = None
    created_from: Optional[datetime] = None
    created_to: Optional[datetime] = None
    property_type: Optional[Literal["apartment", "house", "land"]] = None
    rooms_min: Optional[int] = Field(None, ge=0, le=20)
    area_m2_min: Optional[float] = None
    brand: Optional[str] = None
    year_from: Optional[int] = Field(None, ge=1900, le=2026)
    mileage_km_max: Optional[int] = Field(None, ge=0)
    experience_years_min: Optional[int] = Field(None, ge=0)
    remote: Optional[bool] = None
    salary_type: Optional[Literal["hourly", "monthly"]] = None
    condition: Optional[Literal["new", "used", "refurbished"]] = None
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lng: Optional[float] = Field(None, ge=-180, le=180)
    radius_km: Optional[float] = Field(None, ge=0, le=500)
    sort_by: SortFieldEnum = SortFieldEnum.CREATED_AT
    sort_order: SortOrderEnum = SortOrderEnum.DESC
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)

    @model_validator(mode="after")
    def validate_geo(self) -> "SearchListingsRequest":
        lat_provided = self.lat is not None
        lng_provided = self.lng is not None
        radius_provided = self.radius_km is not None
        if (lat_provided or lng_provided or radius_provided) and not (
            lat_provided and lng_provided and radius_provided
        ):
            raise ValueError("lat, lng, and radius_km must be provided together for geo filtering")
        return self

    @model_validator(mode="after")
    def validate_price_range(self) -> "SearchListingsRequest":
        if self.price_min is not None and self.price_max is not None:
            if self.price_min > self.price_max:
                raise ValueError("price_min cannot be greater than price_max")
        return self

    @model_validator(mode="after")
    def validate_date_range(self) -> "SearchListingsRequest":
        if self.created_from is not None and self.created_to is not None:
            if self.created_from > self.created_to:
                raise ValueError("created_from cannot be greater than created_to")
        return self


class ListingResponse(BaseModel):
    id: str
    category: CategoryEnum
    title: str
    description: str
    price: float
    currency: str
    is_negotiable: bool
    location: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    extra_fields: Dict[str, Any]


class PaginationMeta(BaseModel):
    page: int
    per_page: int
    total_items: int
    total_pages: int
    has_next: bool
    has_prev: bool


class SearchListingsResponse(BaseModel):
    success: bool = True
    data: List[ListingResponse]
    pagination: PaginationMeta
    applied_filters: Dict[str, Any]
