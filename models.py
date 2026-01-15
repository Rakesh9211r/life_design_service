from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class ActivityType(str, Enum):
    LEARNING = "Learning"
    HEALTH = "Health"
    CAREER = "Career"
    PERSONAL = "Personal"


class ActivityCreate(BaseModel):
    goal_id: str = Field(..., description="Unique identifier for the goal")
    activity_type: ActivityType = Field(..., description="Type of activity")
    value: float = Field(..., ge=0, description="Value (minutes, reps, etc.)")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now, description="When the activity occurred")


class Activity(ActivityCreate):
    id: str = Field(..., description="Unique identifier for the activity")
    created_at: datetime = Field(default_factory=datetime.now)


class DashboardResponse(BaseModel):
    goal_id: str
    total_activities: int
    total_value: float
    activities: List[Activity]
    consistency_score: float
    wellness_warning: bool = False
    recommendation: Optional[str] = None


class InsightResponse(BaseModel):
    productivity_recommendation: str
    weekly_health_total: float
    weekly_learning_total: float
    consistency_score: float
    wellness_warning: bool = False