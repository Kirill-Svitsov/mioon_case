import asyncio
import random
from datetime import datetime, timedelta

from geoalchemy2 import WKTElement
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models.listing import Base, Listing

TEST_LISTINGS = [
    {
        "category": "real_estate",
        "title": {
            "ru": "Квартира в центре",
            "en": "Apartment in center",
            "pl": "Mieszkanie w centrum",
        },
        "description": {
            "ru": "Просторная квартира с видом на парк",
            "en": "Spacious apartment with park view",
            "pl": "Przestronne mieszkanie z widokiem na park",
        },
        "price": 150000,
        "currency": "USD",
        "is_negotiable": True,
        "lat": 55.751244,
        "lng": 37.618423,
        "address": "Moscow, Tverskaya str.",
        "extra_fields": {
            "property_type": "apartment",
            "rooms_min": 3,
            "area_m2_min": 85,
        },
    },
    {
        "category": "cars",
        "title": {"ru": "BMW X5 2022", "en": "BMW X5 2022", "pl": "BMW X5 2022"},
        "description": {
            "ru": "Отличное состояние, полный привод",
            "en": "Excellent condition, 4x4",
            "pl": "Doskonały stan, napęd na 4 koła",
        },
        "price": 55000,
        "currency": "USD",
        "is_negotiable": True,
        "lat": 55.752345,
        "lng": 37.621078,
        "address": "Moscow, Tverskaya str.",
        "extra_fields": {"brand": "BMW", "year": 2022, "mileage_km": 15000},
    },
    {
        "category": "jobs",
        "title": {
            "ru": "Python разработчик",
            "en": "Python Developer",
            "pl": "Programista Python",
        },
        "description": {
            "ru": "Удаленная работа в продуктовой компании",
            "en": "Remote work in product company",
            "pl": "Praca zdalna w firmie produktowej",
        },
        "price": 4500,
        "currency": "USD",
        "is_negotiable": False,
        "lat": 55.761234,
        "lng": 37.601234,
        "address": "Moscow, Novy Arbat",
        "extra_fields": {
            "experience_years": 3,
            "remote": True,
            "salary_type": "monthly",
        },
    },
    {
        "category": "electronics",
        "title": {"ru": "iPhone 14 Pro", "en": "iPhone 14 Pro", "pl": "iPhone 14 Pro"},
        "description": {
            "ru": "В отличном состоянии",
            "en": "Excellent condition",
            "pl": "W doskonałym stanie",
        },
        "price": 900,
        "currency": "USD",
        "is_negotiable": True,
        "lat": 55.769876,
        "lng": 37.643211,
        "address": "Moscow, Leningradsky prospect",
        "extra_fields": {"brand": "Apple", "condition": "used"},
    },
]


def generate_point(lat: float, lng: float) -> WKTElement:
    return WKTElement(f"POINT({lng} {lat})", srid=4326)


async def main():
    print("Starting database seeding")
    engine = create_async_engine(settings.database_url, echo=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(text("TRUNCATE TABLE listings RESTART IDENTITY CASCADE"))

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        listings = []
        for i in range(50):
            base = TEST_LISTINGS[i % len(TEST_LISTINGS)]
            lat = base["lat"] + random.uniform(-0.05, 0.05)
            lng = base["lng"] + random.uniform(-0.05, 0.05)
            price_multiplier = random.uniform(0.8, 1.2)
            days_ago = random.randint(0, 30)

            extra_fields = base["extra_fields"].copy()
            if base["category"] == "real_estate":
                extra_fields["rooms_min"] = max(
                    1, extra_fields.get("rooms_min", 1) + random.randint(-1, 2)
                )
                extra_fields["area_m2_min"] = extra_fields.get("area_m2_min", 50) + random.uniform(
                    -20, 30
                )
            elif base["category"] == "cars":
                extra_fields["year"] = extra_fields.get("year", 2020) - random.randint(0, 3)
                extra_fields["mileage_km"] = extra_fields.get("mileage_km", 30000) + random.randint(
                    0, 50000
                )
            elif base["category"] == "jobs":
                extra_fields["experience_years"] = max(
                    0, extra_fields.get("experience_years", 2) + random.randint(-1, 2)
                )

            listing = Listing(
                id=f"{i + 1:06d}",
                category=base["category"],
                title=base["title"],
                description=base["description"],
                price=round(base["price"] * price_multiplier, 2),
                currency=base["currency"],
                is_negotiable=(
                    base["is_negotiable"] if random.random() > 0.3 else not base["is_negotiable"]
                ),
                location=generate_point(lat, lng),
                address=base["address"],
                created_at=datetime.utcnow() - timedelta(days=days_ago),
                updated_at=datetime.utcnow() - timedelta(days=random.randint(0, days_ago)),
                extra_fields=extra_fields,
            )
            listings.append(listing)

            if (i + 1) % 10 == 0:
                print(f"Created {i + 1} listings")

        session.add_all(listings)
        await session.commit()
        print(f"Created {len(listings)} listings")

    await engine.dispose()
    print("Seeding completed")


if __name__ == "__main__":
    asyncio.run(main())
