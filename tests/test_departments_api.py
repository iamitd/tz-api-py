from httpx import AsyncClient


async def test_create_department_trims_name(client: AsyncClient) -> None:
    response = await client.post(
        "/departments/",
        json={"name": "  Engineering  ", "parent_id": None},
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Engineering"


async def test_create_duplicate_root_department_returns_409(client: AsyncClient) -> None:
    payload = {"name": "Engineering", "parent_id": None}

    first_response = await client.post("/departments/", json=payload)
    second_response = await client.post("/departments/", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


async def test_patch_department_into_own_subtree_returns_409(client: AsyncClient) -> None:
    root = await client.post("/departments/", json={"name": "Root", "parent_id": None})
    child = await client.post(
        "/departments/",
        json={"name": "Child", "parent_id": root.json()["id"]},
    )

    response = await client.patch(
        f"/departments/{root.json()['id']}",
        json={"parent_id": child.json()["id"]},
    )

    assert response.status_code == 409
