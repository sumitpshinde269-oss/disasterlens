import random

class Simulator:
    def __init__(self):
        self.usernames = ["user123", "citizen_k", "news_bot", "random_guy", "city_watch", "emergency_reporter", "local_resident"]
        self.platforms = ["Twitter", "Facebook", "Instagram", "Reddit", "CitizenApp"]
        self.texts = [
            "Just saw something terrible happen here!",
            "I think there is a problem near the mall, emergency services needed.",
            "Please send help to my location.",
            "Wow, what a beautiful day today.",
            "Having lunch at the new cafe.",
            "Did anyone else hear that loud bang?",
            "The water levels are rising rapidly in our street.",
            "Stuck in massive traffic.",
            "Smoke coming out from the building opposite to mine."
        ]
        self.locations = [
            "Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata", 
            "Hyderabad", "Pune", "Ahmedabad"
        ]
        self.location_coords = {
            "Delhi": [28.6139, 77.2090],
            "Mumbai": [19.0760, 72.8777],
            "Bangalore": [12.9716, 77.5946],
            "Chennai": [13.0827, 80.2707],
            "Kolkata": [22.5726, 88.3639],
            "Hyderabad": [17.3850, 78.4867],
            "Pune": [18.5204, 73.8567],
            "Ahmedabad": [23.0225, 72.5714]
        }

    def generate_post_data(self):
        location = random.choice(self.locations)
        return {
            "username": random.choice(self.usernames),
            "platform": random.choice(self.platforms),
            "text": random.choice(self.texts),
            "location": location,
            "coords": self.location_coords[location]
        }
