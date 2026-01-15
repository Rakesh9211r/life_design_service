from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from app.models.models import ActivityCreate, DashboardResponse, InsightResponse, ActivityType
from app.dependencies import get_repository, get_analytics_service
from app.repositories.activity_repository import ActivityRepositoryInterface
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.post("/activities", response_model=dict, status_code=201)
async def create_activity(
    activity: ActivityCreate,
    repository: ActivityRepositoryInterface = Depends(get_repository)
):
    """
    Create a new activity log
    
    Request body:
    - goal_id: Unique identifier for the goal
    - activity_type: Type of activity (Learning, Health, Career, Personal)
    - value: Numeric value (minutes, reps, etc.)
    - timestamp: When the activity occurred (optional, defaults to now)
    """
    try:
        created_activity = repository.create_activity(activity)
        return {
            "message": "Activity logged successfully",
            "activity_id": created_activity.id,
            "activity": created_activity.model_dump()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create activity: {str(e)}")


@router.get("/dashboard/{goal_id}", response_model=DashboardResponse)
async def get_dashboard(
    goal_id: str,
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get dashboard data for a specific goal
    
    Returns:
    - goal_id: The goal identifier
    - total_activities: Number of activities for this goal
    - total_value: Sum of all activity values
    - activities: List of activities
    - consistency_score: Consistency index (0.0-1.0)
    - wellness_warning: True if health activities below threshold
    - recommendation: Personalized growth recommendation
    """
    try:
        dashboard_data = analytics_service.get_goal_dashboard(goal_id)
        return DashboardResponse(**dashboard_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard: {str(e)}")


@router.get("/insights/optimization", response_model=InsightResponse)
async def get_optimization_insights(
    analytics_service: AnalyticsService = Depends(get_analytics_service),
    repository: ActivityRepositoryInterface = Depends(get_repository)
):
    """
    Get productivity recommendations and insights
    
    Returns:
    - productivity_recommendation: Personalized recommendation
    - weekly_health_total: Total health activities in last 7 days
    - weekly_learning_total: Total learning activities in last 7 days
    - consistency_score: Overall consistency index
    - wellness_warning: Wellness warning flag
    """
    try:
        # Calculate weekly totals
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        all_activities = repository.get_activities_by_date_range(start_date, end_date)
        
        weekly_health = sum(
            a.value for a in all_activities 
            if a.activity_type == ActivityType.HEALTH
        )
        
        weekly_learning = sum(
            a.value for a in all_activities 
            if a.activity_type == ActivityType.LEARNING
        )
        
        # Calculate overall consistency
        consistency_score = analytics_service.calculate_consistency_score(all_activities)
        
        # Check wellness warning
        wellness_warning, _ = analytics_service.check_wellness_warning()
        
        # Generate recommendation
        recommendation = analytics_service.generate_recommendation()
        
        return InsightResponse(
            productivity_recommendation=recommendation,
            weekly_health_total=round(weekly_health, 2),
            weekly_learning_total=round(weekly_learning, 2),
            consistency_score=round(consistency_score, 2),
            wellness_warning=wellness_warning
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get insights: {str(e)}")


@router.get("/activities", response_model=List[dict])
async def get_all_activities(
    goal_id: Optional[str] = Query(None, description="Filter by goal ID"),
    activity_type: Optional[ActivityType] = Query(None, description="Filter by activity type"),
    repository: ActivityRepositoryInterface = Depends(get_repository)
):
    """
    Get all activities with optional filtering
    
    Query parameters:
    - goal_id: Filter activities by goal ID
    - activity_type: Filter activities by type
    """
    try:
        activities = repository.get_all_activities()
        
        # Apply filters if provided
        if goal_id:
            activities = [a for a in activities if a.goal_id == goal_id]
        
        if activity_type:
            activities = [a for a in activities if a.activity_type == activity_type]
        
        return [activity.model_dump() for activity in activities]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get activities: {str(e)}")


@router.get("/health-check")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Life Design Dashboard API"
    }