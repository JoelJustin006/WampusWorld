"""Pytest suite for /api/history and step-by-step replay endpoints."""


def test_history_list_replay_and_delete(client):
    """Sessions appear in /api/history, replay returns actual_map + steps, and DELETE removes them."""
    ai_res = client.post("/api/ai/new", json={"grid_size": 4, "seed": 42})
    session_id = ai_res.get_json()["session_id"]
    client.post(f"/api/ai/{session_id}/step")
    client.post(f"/api/ai/{session_id}/step")

    list_res = client.get("/api/history")
    assert list_res.status_code == 200
    sessions = list_res.get_json()["sessions"]
    assert len(sessions) == 1
    assert sessions[0]["id"] == session_id

    replay_res = client.get(f"/api/history/{session_id}/replay")
    assert replay_res.status_code == 200
    replay = replay_res.get_json()
    assert replay["actual_map"]["grid_size"] == 4
    assert len(replay["steps"]) == 2

    del_res = client.delete(f"/api/history/{session_id}")
    assert del_res.status_code == 200
    assert client.get(f"/api/history/{session_id}/replay").status_code == 404
