"""REST API routes for real SQLite-backed AI Analytics Dashboard."""

from flask import Blueprint, jsonify, request
from app.db.analytics_repository import AnalyticsRepository
from app.db.repositories import ExperimentRepository

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.get("/overview")
def get_analytics_overview():
    """Return all dashboard KPIs, charts, heatmap, and experiment list from SQLite."""
    filters = {
        "algorithm": request.args.get("algorithm", "all"),
        "grid_size": request.args.get("grid_size", "all"),
        "difficulty": request.args.get("difficulty", "all"),
        "experiment_id": request.args.get("experiment_id", "all"),
        "date_from": request.args.get("date_from", ""),
        "date_to": request.args.get("date_to", ""),
    }

    return jsonify(
        {
            "filters": filters,
            "summary": AnalyticsRepository.get_summary(filters),
            "outcome_distribution": AnalyticsRepository.get_outcome_distribution(filters),
            "algorithm_comparison": AnalyticsRepository.get_algorithm_comparison(filters),
            "trends": AnalyticsRepository.get_trends(filters),
            "heatmap": AnalyticsRepository.get_exploration_heatmap(filters),
            "experiments": ExperimentRepository.list_experiments(limit=25),
        }
    ), 200
