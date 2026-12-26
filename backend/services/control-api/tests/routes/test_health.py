"""Tests of the health route, which the platform's probe calls."""

import httpx2


async def test_health_route_answers_ok_without_a_token(api_client: httpx2.AsyncClient) -> None:
    response = await api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
    }
