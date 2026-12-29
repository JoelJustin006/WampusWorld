"""Pytest suite for /api/ai Autonomous KB Agent endpoints."""


def test_ai_session_lifecycle_and_knowledge_updates(client):
    """POST /api/ai/new and /step advance the KB agent and record full decision data."""
    create_res = client.post(
        "/api/ai/new",
        json={"grid_size": 4, "difficulty": "normal", "seed": 42},
    )
    assert create_res.status_code == 201
    created = create_res.get_json()
    session_id = created["session_id"]
    assert created["actual_map"] is None
    assert created["decision_history"] == []

    # Step until completion (up to 60 steps)
    final_data = created
    for _ in range(60):
        if final_data["state"]["status"] != "in_progress":
            break
        step_res = client.post(f"/api/ai/{session_id}/step")
        assert step_res.status_code == 200
        final_data = step_res.get_json()
        assert "latest_decision" in final_data
        assert "knowledge_map" in final_data
        assert final_data["latest_decision"]["explanation"]

    assert final_data["state"]["status"] in ("won", "lost")
    assert final_data["actual_map"] is not None
    assert len(final_data["decision_history"]) >= 1

    get_res = client.get(f"/api/ai/{session_id}")
    assert get_res.status_code == 200
    assert len(get_res.get_json()["decision_history"]) == len(
        final_data["decision_history"]
    )
