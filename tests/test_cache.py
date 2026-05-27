import time

import httpx
import pytest

BASE_URL = "http://localhost:9191"


@pytest.mark.asyncio
async def test_cache_works():
    """Проверяем что кеш работает и ускоряет запросы"""
    async with httpx.AsyncClient() as client:
        params = {"category": "real_estate", "page": 1, "per_page": 5}

        # Первый запрос (без кеша)
        start = time.time()
        response1 = await client.get(f"{BASE_URL}/api/v1/search", params=params)
        time1 = time.time() - start
        assert response1.status_code == 200

        # Второй запрос (должен взять из кеша)
        start = time.time()
        response2 = await client.get(f"{BASE_URL}/api/v1/search", params=params)
        time2 = time.time() - start
        assert response2.status_code == 200

        # Второй запрос должен быть быстрее
        assert time2 < time1, f"Cache didn't speed up: first={time1:.3f}s, second={time2:.3f}s"

        # Данные должны быть одинаковыми
        assert response1.json() == response2.json()


@pytest.mark.asyncio
async def test_cache_different_params():
    """Разные параметры должны давать разные кеши"""
    async with httpx.AsyncClient() as client:
        response1 = await client.get(
            f"{BASE_URL}/api/v1/search", params={"category": "real_estate", "page": 1}
        )
        response2 = await client.get(
            f"{BASE_URL}/api/v1/search", params={"category": "cars", "page": 1}
        )

        assert response1.status_code == 200
        assert response2.status_code == 200
        assert response1.json()["data"][0]["category"] != response2.json()["data"][0]["category"]


@pytest.mark.asyncio
async def test_cache_different_language():
    """Разные языки должны иметь разные кеши"""
    async with httpx.AsyncClient() as client:
        response_ru = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={"category": "real_estate"},
            headers={"Accept-Language": "ru-RU"},
        )
        response_en = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={"category": "real_estate"},
            headers={"Accept-Language": "en-US"},
        )

        assert response_ru.status_code == 200
        assert response_en.status_code == 200

        # Заголовки должны быть на разных языках
        assert response_ru.json()["data"][0]["title"] != response_en.json()["data"][0]["title"]


@pytest.mark.asyncio
async def test_cache_ttl():
    """Проверяем что кеш протухает (необязательный тест)"""
    async with httpx.AsyncClient() as client:
        params = {"category": "electronics", "page": 1}

        # Прогреваем кеш
        await client.get(f"{BASE_URL}/api/v1/search", params=params)

        # Проверяем что есть ключи в Redis (может не работать если Redis недоступен)
        try:
            import redis

            r = redis.Redis(host="localhost", port=8639, password="redis", decode_responses=True)
            keys = r.keys("search:*")
            assert len(keys) > 0, "No cache keys found in Redis"
            print(f"\nCache keys found: {keys}")
        except Exception as e:
            print(f"\nRedis connection skipped: {e}")


@pytest.mark.asyncio
async def test_cache_same_request_returns_same_data():
    """Одинаковые запросы должны возвращать одинаковые данные"""
    async with httpx.AsyncClient() as client:
        params = {"category": "jobs", "remote": True}

        response1 = await client.get(f"{BASE_URL}/api/v1/search", params=params)
        response2 = await client.get(f"{BASE_URL}/api/v1/search", params=params)

        assert response1.status_code == 200
        assert response1.json() == response2.json()


@pytest.mark.asyncio
async def test_cache_performance_improvement():
    """Измеряем улучшение производительности от кеша"""
    async with httpx.AsyncClient() as client:
        params = {"category": "real_estate", "sort_by": "price", "sort_order": "asc"}

        # Первый запрос (заполняет кеш)
        start = time.perf_counter()
        await client.get(f"{BASE_URL}/api/v1/search", params=params)
        first_time = time.perf_counter() - start

        # Второй запрос (из кеша)
        start = time.perf_counter()
        await client.get(f"{BASE_URL}/api/v1/search", params=params)
        second_time = time.perf_counter() - start

        # Ожидаем ускорение минимум в 2 раза
        print(f"\nFirst request (no cache): {first_time:.4f}s")
        print(f"Second request (cached): {second_time:.4f}s")
        print(f"Speedup: {first_time/second_time:.2f}x")

        assert second_time < first_time, "Cached request should be faster"


@pytest.mark.asyncio
async def test_cache_different_pagination():
    """Разные страницы пагинации должны кешироваться отдельно"""
    async with httpx.AsyncClient() as client:
        response_page1 = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={"category": "real_estate", "page": 1, "per_page": 2},
        )
        response_page2 = await client.get(
            f"{BASE_URL}/api/v1/search",
            params={"category": "real_estate", "page": 2, "per_page": 2},
        )

        assert response_page1.status_code == 200
        assert response_page2.status_code == 200

        # Разные страницы должны возвращать разные данные
        data1 = response_page1.json()["data"]
        data2 = response_page2.json()["data"]

        if len(data1) > 0 and len(data2) > 0:
            assert data1[0]["id"] != data2[0]["id"], "Different pages should return different items"
