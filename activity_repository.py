from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.models.models import Activity, ActivityCreate, ActivityType
import uuid


class ActivityRepositoryInterface(ABC):
    @abstractmethod
    def create_activity(self, activity: ActivityCreate) -> Activity:
        pass
    
    @abstractmethod
    def get_activities_by_goal(self, goal_id: str) -> List[Activity]:
        pass
    
    @abstractmethod
    def get_all_activities(self) -> List[Activity]:
        pass
    
    @abstractmethod
    def get_activities_by_type(self, activity_type: ActivityType) -> List[Activity]:
        pass
    
    @abstractmethod
    def get_activities_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Activity]:
        pass


class InMemoryActivityRepository(ActivityRepositoryInterface):
    def __init__(self):
        self.activities: Dict[str, Activity] = {}
    
    def create_activity(self, activity: ActivityCreate) -> Activity:
        activity_id = str(uuid.uuid4())
        new_activity = Activity(
            id=activity_id,
            **activity.dict()
        )
        self.activities[activity_id] = new_activity
        return new_activity
    
    def get_activities_by_goal(self, goal_id: str) -> List[Activity]:
        return [
            activity for activity in self.activities.values()
            if activity.goal_id == goal_id
        ]
    
    def get_all_activities(self) -> List[Activity]:
        return list(self.activities.values())
    
    def get_activities_by_type(self, activity_type: ActivityType) -> List[Activity]:
        return [
            activity for activity in self.activities.values()
            if activity.activity_type == activity_type
        ]
    
    def get_activities_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Activity]:
        return [
            activity for activity in self.activities.values()
            if start_date <= activity.timestamp <= end_date
        ]
    
    def clear(self):
        """For testing purposes"""
        self.activities.clear()