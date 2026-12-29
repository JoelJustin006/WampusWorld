"""Pytest suite for SQLite-backed /api/analytics/overview endpoint."""


def test_analytics_overview_empty_db(client):
    """Empty database returns zeroed analytics without hardcoded values."""
    res = client.get("/api/analytics/overview")
    assert res.status_code == 200
    data = res.get_json()
    assert data["summary"]["total_games"] == 0
    assert data["summary"]["success_rate"] == 0.0
    assert data["algorithm_comparison"] == []
    assert data["heatmap"]["grid_size"] == 4


def test_analytics_overview_reflects_real_experiments_and_filters(client):
    """Analytics reflects persisted experiment runs and respects algorithm/experiment filters."""
    exp_res = client.post(
        "/api/experiments",
        json={
            "name": "Analytics Verification",
            "algorithms": ["bfs", "kb_agent"],
            "grid_size": 4,
            "difficulty": "normal",
            "num_trials": 2,
            "base_seed": 42,
        },
    )
    assert exp_res.status_code == 201
    exp_id = exp_res.get_json()["experiment_id"]

    # Unfiltered: 2 algorithms * 2 trials = 4 games
    all_res = client.get("/api/analytics/overview")
    assert all_res.status_code == 200
    all_data = all_res.get_json()
    assert all_data["summary"]["total_games"] == 4
    assert (
        all_data["summary"]["successful_games"] + all_data["summary"]["failed_games"]
        == 4
    )
    assert len(all_data["algorithm_comparison"]) == 2
    assert len(all_data["trends"]) == 4
    assert all_data["heatmap"]["max_visits"] > 0

    # Filtered by algorithm=kb_agent and experiment_id
    filtered_res = client.get(
        f"/api/analytics/overview?algorithm=kb_agent&experiment_id={exp_id}&grid_size=4"
    )
    assert filtered_res.status_code == 200
    filtered = filtered_res.get_json()
    assert filtered["summary"]["total_games"] == 2
    assert len(filtered["algorithm_comparison"]) == 1
    assert filtered["algorithm_comparison"][0]["algorithm"] == "kb_agent"
