"""Pytest suite for /api/game and /api/settings endpoints."""


def test_new_game_active_game_and_action_flow(client):
    """POST /api/game/new creates session; /active finds it; /action updates state."""
    create_res = client.post(
        "/api/game/new",
        json={"mode": "manual", "grid_size": 4, "difficulty": "normal", "seed": 42},
    )
    assert create_res.status_code == 201
    created = create_res.get_json()
    session_id = created["session_id"]
    assert created["actual_map"] is None
    assert created["state"]["position"] == [0, 0]
    assert created["state"]["facing"] == "EAST"

    active_res = client.get("/api/game/active")
    assert active_res.status_code == 200
    assert active_res.get_json()["active_session"]["session_id"] == session_id

    act_res = client.post(
        f"/api/game/{session_id}/action",
        json={"action": "TURN_LEFT", "elapsed_ms": 1200},
    )
    assert act_res.status_code == 200
    act_data = act_res.get_json()
    assert act_data["state"]["facing"] == "NORTH"
    assert act_data["state"]["moves_count"] == 1
    assert act_data["elapsed_ms"] == 1200


def test_invalid_action_and_invalid_grid_return_400(client):
    """Invalid grid_size or invalid action returns 400 with error message."""
    bad_grid = client.post("/api/game/new", json={"grid_size": 5})
    assert bad_grid.status_code == 400

    res = client.post("/api/game/new", json={"grid_size": 4, "seed": 10})
    session_id = res.get_json()["session_id"]

    bad_action = client.post(
        f"/api/game/{session_id}/action",
        json={"action": "TELEPORT"},
    )
    assert bad_action.status_code == 400


def test_climb_ends_game_and_reveals_actual_map(client):
    """Ending a game reveals actual_map for victory/defeat inspection."""
    res = client.post("/api/game/new", json={"grid_size": 4, "seed": 11})
    session_id = res.get_json()["session_id"]

    end_res = client.post(
        f"/api/game/{session_id}/action",
        json={"action": "CLIMB", "elapsed_ms": 500},
    )
    assert end_res.status_code == 200
    data = end_res.get_json()
    assert data["state"]["status"] == "lost"
    assert data["actual_map"] is not None
    assert "pits" in data["actual_map"]


def test_settings_get_and_put(client):
    """GET and PUT /api/settings persist user preferences."""
    get_res = client.get("/api/settings")
    assert get_res.status_code == 200
    assert get_res.get_json()["default_grid_size"] == 4

    put_res = client.put(
        "/api/settings",
        json={"default_grid_size": 6, "default_difficulty": "hard", "sound_enabled": False},
    )
    assert put_res.status_code == 200
    updated = put_res.get_json()
    assert updated["default_grid_size"] == 6
    assert updated["default_difficulty"] == "hard"
    assert updated["sound_enabled"] is False
