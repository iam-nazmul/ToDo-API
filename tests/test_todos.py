from httpx import AsyncClient


async def test_create_todo(client: AsyncClient) -> None:
    response = await client.post("/todos", json={"title": "Buy milk"})

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Buy milk"
    assert body["description"] is None
    assert body["completed"] is False
    assert "id" in body
    assert "created_at" in body
    assert "updated_at" in body


async def test_create_todo_requires_title(client: AsyncClient) -> None:
    response = await client.post("/todos", json={})

    assert response.status_code == 422


async def test_get_todo(client: AsyncClient) -> None:
    create_response = await client.post("/todos", json={"title": "Buy milk"})
    todo_id = create_response.json()["id"]

    response = await client.get(f"/todos/{todo_id}")

    assert response.status_code == 200
    assert response.json()["id"] == todo_id


async def test_get_todo_missing_id_returns_404(client: AsyncClient) -> None:
    response = await client.get("/todos/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}


async def test_list_todos_filters_by_completed(client: AsyncClient) -> None:
    await client.post("/todos", json={"title": "First"})
    await client.post("/todos", json={"title": "Second", "completed": True})

    response = await client.get("/todos")
    assert response.status_code == 200
    assert len(response.json()) == 2

    response = await client.get("/todos", params={"completed": True})
    assert response.status_code == 200
    todos = response.json()
    assert len(todos) == 1
    assert todos[0]["title"] == "Second"


async def test_put_replaces_todo_fields(client: AsyncClient) -> None:
    create_response = await client.post("/todos", json={"title": "Buy milk"})
    todo_id = create_response.json()["id"]

    response = await client.put(
        f"/todos/{todo_id}",
        json={"title": "Buy oat milk", "description": "2L", "completed": True},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Buy oat milk"
    assert body["description"] == "2L"
    assert body["completed"] is True


async def test_put_missing_id_returns_404(client: AsyncClient) -> None:
    response = await client.put("/todos/999", json={"title": "Anything"})

    assert response.status_code == 404


async def test_patch_updates_only_given_fields(client: AsyncClient) -> None:
    create_response = await client.post(
        "/todos", json={"title": "Buy milk", "description": "1L"}
    )
    todo_id = create_response.json()["id"]

    response = await client.patch(f"/todos/{todo_id}", json={"completed": True})

    assert response.status_code == 200
    body = response.json()
    assert body["completed"] is True
    assert body["title"] == "Buy milk"
    assert body["description"] == "1L"


async def test_patch_missing_id_returns_404(client: AsyncClient) -> None:
    response = await client.patch("/todos/999", json={"completed": True})

    assert response.status_code == 404


async def test_delete_todo(client: AsyncClient) -> None:
    create_response = await client.post("/todos", json={"title": "Buy milk"})
    todo_id = create_response.json()["id"]

    delete_response = await client.delete(f"/todos/{todo_id}")
    assert delete_response.status_code == 204

    get_response = await client.get(f"/todos/{todo_id}")
    assert get_response.status_code == 404


async def test_delete_missing_id_returns_404(client: AsyncClient) -> None:
    response = await client.delete("/todos/999")

    assert response.status_code == 404
