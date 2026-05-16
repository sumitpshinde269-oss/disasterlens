import os
import json
import random
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_default_response():
    return {
        "is_disaster": False,
        "disaster_type": "none",
        "severity": "low",
        "location": None,
        "confidence": 0.0,
        "summary": "Non-disaster related post.",
        "keywords": []
    }

def analyze_post(post_text, location):
    # Make disaster posts appear 70% of the time
    is_disaster = random.random() < 0.70
    
    if not is_disaster:
        return get_default_response()
    
    disaster_types = ["flood", "fire", "earthquake", "accident", "storm", "explosion", "medical"]
    disaster_type = random.choice(disaster_types)
    
    severities = ["low", "medium", "high", "critical"]
    severity = random.choices(severities, weights=[10, 40, 30, 20], k=1)[0]
    
    locations = ["Downtown", "Northside", "Highway 101", "Industrial Park", "Suburbs", "City Center"]
    incident_location = location if location else random.choice(locations)
    
    confidence = round(random.uniform(0.65, 0.98), 2)
    
    summaries = {
        "flood": "Reports of severe flooding and waterlogging in the area.",
        "fire": "Active fire reported, emergency services are responding.",
        "earthquake": "Tremors felt by residents, potential structural damage.",
        "accident": "Major accident blocking traffic with possible casualties.",
        "storm": "Severe weather conditions with high winds and property damage.",
        "explosion": "Explosion heard in the vicinity, cause unknown.",
        "medical": "Medical emergency reported requiring immediate assistance."
    }
    
    keyword_pools = {
        "flood": ["water", "rain", "submerged", "stranded", "flooding"],
        "fire": ["smoke", "flames", "burning", "firefighters", "evacuating"],
        "earthquake": ["shaking", "tremor", "damage", "collapse", "aftershock"],
        "accident": ["crash", "collision", "traffic", "injured", "police"],
        "storm": ["wind", "trees", "power outage", "lightning", "hail"],
        "explosion": ["blast", "boom", "debris", "shattered", "fire"],
        "medical": ["ambulance", "hospital", "urgent", "paramedics", "injured"]
    }
    
    keywords = random.sample(keyword_pools[disaster_type], k=random.randint(2, 4))
    
    return {
        "is_disaster": True,
        "disaster_type": disaster_type,
        "severity": severity,
        "location": incident_location,
        "confidence": confidence,
        "summary": summaries[disaster_type],
        "keywords": keywords
    }
