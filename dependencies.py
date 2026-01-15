"""
Dependency injection setup for the application
"""
from app.repositories.activity_repository import InMemoryActivityRepository, ActivityRepositoryInterface
from app.services.analytics_service import AnalyticsService


class Dependencies:
    """Container for application dependencies"""
    
    def __init__(self):
        self._repository = None
        self._analytics_service = None
    
    @property
    def repository(self) -> ActivityRepositoryInterface:
        """Get the activity repository instance"""
        if self._repository is None:
            self._repository = InMemoryActivityRepository()
        return self._repository
    
    @property
    def analytics_service(self) -> AnalyticsService:
        """Get the analytics service instance"""
        if self._analytics_service is None:
            self._analytics_service = AnalyticsService(self.repository)
        return self._analytics_service


# Global dependencies instance
dependencies = Dependencies()


def get_repository() -> ActivityRepositoryInterface:
    """Dependency for getting repository"""
    return dependencies.repository


def get_analytics_service() -> AnalyticsService:
    """Dependency for getting analytics service"""
    return dependencies.analytics_service