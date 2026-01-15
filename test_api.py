import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api/v1"

def test_api():
    """Test all API endpoints"""
    
    print("Testing Life Design Dashboard API\n" + "="*50)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health-check")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Test 2: Create activities
    print("\n2. Creating sample activities...")
    
    activities = [
        {
            "goal_id": "fitness_2024",
            "activity_type": "Health",
            "value": 45,
            "timestamp": (datetime.now() - timedelta(days=1)).isoformat()
        },
        {
            "goal_id": "fitness_2024",
            "activity_type": "Health",
            "value": 60,
            "timestamp": (datetime.now() - timedelta(days=2)).isoformat()
        },
        {
            "goal_id": "learning_2024",
            "activity_type": "Learning",
            "value": 120,
            "timestamp": (datetime.now() - timedelta(days=1)).isoformat()
        },
        {
            "goal_id": "learning_2024",
            "activity_type": "Learning",
            "value": 90,
            "timestamp": datetime.now().isoformat()
        }
    ]
    
    for i, activity in enumerate(activities, 1):
        response = requests.post(
            f"{BASE_URL}/activities",
            json=activity,
            headers={"Content-Type": "application/json"}
        )
        print(f"   Activity {i}: {response.status_code} - {response.json().get('message')}")
    
    # Test 3: Get dashboard
    print("\n3. Getting dashboard for fitness_2024...")
    response = requests.get(f"{BASE_URL}/dashboard/fitness_2024")
    if response.status_code == 200:
        data = response.json()
        print(f"   Goal: {data['goal_id']}")
        print(f"   Total Activities: {data['total_activities']}")
        print(f"   Total Value: {data['total_value']}")
        print(f"   Consistency Score: {data['consistency_score']}")
        print(f"   Wellness Warning: {data['wellness_warning']}")
        print(f"   Recommendation: {data['recommendation'][:100]}...")
    
    # Test 4: Get insights
    print("\n4. Getting optimization insights...")
    response = requests.get(f"{BASE_URL}/insights/optimization")
    if response.status_code == 200:
        data = response.json()
        print(f"   Weekly Health Total: {data['weekly_health_total']} min")
        print(f"   Weekly Learning Total: {data['weekly_learning_total']} min")
        print(f"   Consistency Score: {data['consistency_score']}")
        print(f"   Wellness Warning: {data['wellness_warning']}")
        print(f"   Recommendation: {data['productivity_recommendation'][:150]}...")
    
    # Test 5: Get filtered activities
    print("\n5. Getting all Health activities...")
    response = requests.get(f"{BASE_URL}/activities?activity_type=Health")
    if response.status_code == 200:
        data = response.json()
        print(f"   Found {len(data)} Health activities")
        for activity in data[:2]:  # Show first 2
            print(f"   - {activity['goal_id']}: {activity['value']} min at {activity['timestamp']}")
    
    print("\n" + "="*50)
    print("API testing complete!")

if __name__ == "__main__":
    test_api()
    