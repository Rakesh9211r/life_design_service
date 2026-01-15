"""
Life Design Dashboard Microservice
A Python-based service for tracking personal growth activities and providing insights.
"""

__version__ = "1.0.0"
__author__ = "Life Design Engineering Team"
__description__ = "Microservice for personal growth tracking and analytics"

# Export main components for easy imports
from app.main import app
from app.models.models import Activity, ActivityCreate, ActivityType, DashboardResponse, InsightResponse
from app.services.analytics_service import AnalyticsService
from app.repositories.activity_repository import ActivityRepositoryInterface, InMemoryActivityRepository

__all__ = [
    "app",
    "Activity",
    "ActivityCreate", 
    "ActivityType",
    "DashboardResponse",
    "InsightResponse",
    "AnalyticsService",
    "ActivityRepositoryInterface",
    "InMemoryActivityRepository",
]