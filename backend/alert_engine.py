import uuid
from datetime import datetime
from backend.database import get_alert_by_location_and_type, save_or_update_alert
from backend.models import AnalyzedPost

def evaluate_severity(post_count: int, current_severity: str) -> str:
    """Escalate severity based on post count."""
    severities = ["low", "medium", "high", "critical"]
    current_index = severities.index(current_severity) if current_severity in severities else 0
    
    new_index = current_index
    if post_count >= 20:
        new_index = max(current_index, 3) # critical
    elif post_count >= 10:
        new_index = max(current_index, 2) # high
    elif post_count >= 5:
        new_index = max(current_index, 1) # medium

    return severities[new_index]

def process_analyzed_post(db, analyzed_post: AnalyzedPost):
    """
    Process an analyzed post to either create a new alert or escalate an existing one.
    """
    if not analyzed_post.is_disaster or analyzed_post.disaster_type == "none":
        return None

    # Use the extracted location or fallback to the original post's location
    location = analyzed_post.location or analyzed_post.post.location
    if not location:
        return None

    disaster_type = analyzed_post.disaster_type

    # Check for an active alert in the same location for the same disaster type
    existing_alert = get_alert_by_location_and_type(db, location, disaster_type)

    if existing_alert:
        # Escalate severity based on post count
        new_post_count = existing_alert.post_count + 1
        new_severity = evaluate_severity(new_post_count, existing_alert.severity)
        
        # If the incoming post is already assessed at a higher severity, bump the alert severity
        severities = ["low", "medium", "high", "critical"]
        incoming_sev_idx = severities.index(analyzed_post.severity) if analyzed_post.severity in severities else 0
        current_sev_idx = severities.index(new_severity) if new_severity in severities else 0
        
        if incoming_sev_idx > current_sev_idx:
            new_severity = analyzed_post.severity

        alert_data = {
            "id": existing_alert.id,
            "post_count": new_post_count,
            "severity": new_severity,
            "timestamp": datetime.utcnow()
        }
        updated_alert = save_or_update_alert(db, alert_data)
        return updated_alert
    else:
        # Create a new alert
        alert_id = str(uuid.uuid4())
        alert_data = {
            "id": alert_id,
            "title": f"{disaster_type.capitalize()} reported in {location}",
            "message": analyzed_post.summary,
            "severity": analyzed_post.severity,
            "location": location,
            "disaster_type": disaster_type,
            "timestamp": datetime.utcnow(),
            "post_count": 1,
            "status": "active"
        }
        new_alert = save_or_update_alert(db, alert_data)
        return new_alert
