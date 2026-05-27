import httpx
import pytest

BASE_URL = "http://localhost:9191"


@pytest.mark.asyncio
async def test_health():
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_search_real_estate():
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/search", params={"category": "real_estate"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]) > 0


@pytest.mark.asyncio
async def test_search_with_price_filter():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={
                "category": "real_estate",
                "price_min": 100000,
                "price_max": 150000,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


@pytest.mark.asyncio
async def test_search_with_geo():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={
                "category": "real_estate",
                "lat": 55.751244,
                "lng": 37.618423,
                "radius_km": 10,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


@pytest.mark.asyncio
async def test_pagination():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={"category": "real_estate", "page": 1, "per_page": 5},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["per_page"] == 5
        assert len(data["data"]) <= 5


@pytest.mark.asyncio
async def test_multilanguage():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={"category": "real_estate"},
            headers={"Accept-Language": "ru-RU"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


@pytest.mark.asyncio
async def test_invalid_category():
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/search", params={"category": "invalid"})
        assert response.status_code == 400
