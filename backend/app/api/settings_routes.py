"""REST API routes for persisted user settings."""

from flask import Blueprint, jsonify, request
from app.db.repositories import SettingsRepository

settings_bp = Blueprint("settings", __name__, url_prefix="/api/settings")


@settings_bp.get("")
def get_settings():
    """Return current user settings from SQLite."""
    return jsonify(SettingsRepository.get_settings()), 200


@settings_bp.put("")
def update_settings():
    """Validate and persist updated user settings."""
    payload = request.get_json(silent=True) or {}
    try:
        updated = SettingsRepository.update_settings(payload)
        return jsonify(updated), 200
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
