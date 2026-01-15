from datetime import datetime, timedelta
from typing import List, Tuple, Dict, Any
from collections import defaultdict
from app.models.models import Activity, ActivityType
from app.repositories.activity_repository import ActivityRepositoryInterface


class AnalyticsService:
    """Service for analyzing activity data and generating insights"""
    
    def __init__(self, repository: ActivityRepositoryInterface):
        self.repository = repository
        self.HEALTH_THRESHOLD = 150.0  # minutes per week
    
    def calculate_consistency_score(self, activities: List[Activity]) -> float:
        """
        Calculate consistency score (0.0 - 1.0)
        Higher score for consecutive day logging
        
        Algorithm:
        1. Extract unique dates from activities
        2. Sort dates chronologically
        3. Find longest streak of consecutive days
        4. Normalize score based on streak length vs total time period
        """
        if not activities:
            return 0.0
        
        # Extract unique dates from activities
        unique_dates = sorted({
            activity.timestamp.date() 
            for activity in activities
        })
        
        if len(unique_dates) < 2:
            return 0.1  # Small score for having at least one activity
        
        # Find longest consecutive streak
        longest_streak = 1
        current_streak = 1
        
        for i in range(1, len(unique_dates)):
            date_diff = (unique_dates[i] - unique_dates[i-1]).days
            
            if date_diff == 1:
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            elif date_diff > 1:
                current_streak = 1
        
        # Calculate time span
        total_days = (unique_dates[-1] - unique_dates[0]).days + 1
        
        # Normalize score: longer streaks relative to time span get higher scores
        if total_days > 0:
            streak_ratio = longest_streak / total_days
            # Boost score for longer streaks
            consistency = min(1.0, streak_ratio * (1 + (longest_streak / 10)))
            return round(consistency, 3)
        
        return 0.0
    
    def check_wellness_warning(self, goal_id: str = None) -> Tuple[bool, float]:
        """
        Check if weekly health activities fall below threshold
        
        Args:
            goal_id: Optional specific goal to check
        
        Returns:
            Tuple of (warning_flag, weekly_total)
        """
        # Get activities from last 7 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        all_activities = self.repository.get_activities_by_date_range(start_date, end_date)
        
        if goal_id:
            health_activities = [
                a for a in all_activities 
                if a.goal_id == goal_id and a.activity_type == ActivityType.HEALTH
            ]
        else:
            health_activities = [
                a for a in all_activities 
                if a.activity_type == ActivityType.HEALTH
            ]
        
        weekly_total = sum(activity.value for activity in health_activities)
        
        # Check threshold
        wellness_warning = weekly_total < self.HEALTH_THRESHOLD
        
        return wellness_warning, round(weekly_total, 2)
    
    def generate_recommendation(self, goal_id: str = None) -> str:
        """
        Generate personalized recommendation based on activity patterns
        
        Business Rules:
        1. High learning + Low health → Suggest rebalancing
        2. High health + Low learning → Suggest adding learning
        3. Low consistency → Suggest more regular tracking
        4. Good balance → Encourage continuation
        """
        # Get activities from last 30 days for better insights
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        all_activities = self.repository.get_activities_by_date_range(start_date, end_date)
        
        if goal_id:
            relevant_activities = [a for a in all_activities if a.goal_id == goal_id]
        else:
            relevant_activities = all_activities
        
        # Calculate totals by type
        totals = defaultdict(float)
        for activity in relevant_activities:
            totals[activity.activity_type] += activity.value
        
        # Generate recommendations based on patterns
        learning_total = totals.get(ActivityType.LEARNING, 0)
        health_total = totals.get(ActivityType.HEALTH, 0)
        
        recommendations = []
        
        # Rule 1: High learning, low health
        if learning_total > 1000 and health_total < 300:
            recommendations.append(
                "Consider rebalancing your growth plan. High learning activity is great, "
                "but don't forget physical wellness! Try adding 30 minutes of exercise daily."
            )
        
        # Rule 2: High health, low learning
        elif health_total > 1000 and learning_total < 100:
            recommendations.append(
                "Great focus on health! Consider adding some learning activities for "
                "holistic growth. Try dedicating 20 minutes daily to skill development."
            )
        
        # Rule 3: Both low
        elif learning_total < 100 and health_total < 150:
            recommendations.append(
                "Start building momentum! Try setting small daily goals: "
                "15 minutes of learning and 20 minutes of physical activity."
            )
        
        # Default balanced recommendation
        if not recommendations:
            recommendations.append(
                "Good progress! Maintain your current balance and consider "
                "setting specific weekly targets for each area."
            )
        
        # Add consistency-related recommendation
        consistency = self.calculate_consistency_score(relevant_activities)
        if consistency < 0.3:
            recommendations.append(
                "Tip: Try to log activities more consistently. "
                "Daily tracking builds better habits and provides clearer insights!"
            )
        elif consistency > 0.8:
            recommendations.append(
                "Excellent consistency! Your regular tracking is building powerful habits. "
                "Keep up the great work!"
            )
        
        # Check wellness warning
        wellness_warning, weekly_health = self.check_wellness_warning(goal_id)
        if wellness_warning:
            recommendations.append(
                f"Note: Your weekly health activity ({weekly_health} min) is below the "
                f"recommended {self.HEALTH_THRESHOLD} minutes. Consider increasing physical activity."
            )
        
        return " ".join(recommendations)
    
    def get_goal_dashboard(self, goal_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive dashboard data for a specific goal
        
        Returns structured data including:
        - Basic activity statistics
        - Calculated metrics (consistency, warnings)
        - Personalized recommendations
        """
        activities = self.repository.get_activities_by_goal(goal_id)
        
        if not activities:
            return {
                "goal_id": goal_id,
                "total_activities": 0,
                "total_value": 0.0,
                "activities": [],
                "consistency_score": 0.0,
                "wellness_warning": False,
                "recommendation": "No activities logged yet. Start tracking your progress to see insights!"
            }
        
        # Calculate basic statistics
        total_value = sum(activity.value for activity in activities)
        
        # Group by activity type for detailed breakdown
        by_type = defaultdict(float)
        for activity in activities:
            by_type[activity.activity_type] += activity.value
        
        # Calculate analytics
        consistency_score = self.calculate_consistency_score(activities)
        wellness_warning, weekly_health = self.check_wellness_warning(goal_id)
        recommendation = self.generate_recommendation(goal_id)
        
        return {
            "goal_id": goal_id,
            "total_activities": len(activities),
            "total_value": round(total_value, 2),
            "activity_breakdown": dict(by_type),
            "activities": activities[:10],  # Limit for response size
            "consistency_score": consistency_score,
            "wellness_warning": wellness_warning,
            "weekly_health_total": weekly_health,
            "health_threshold": self.HEALTH_THRESHOLD,
            "recommendation": recommendation
        }