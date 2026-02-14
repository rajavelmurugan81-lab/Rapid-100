from textblob import TextBlob
import re

class Classifier:
    def __init__(self):
        self.keywords = {
            "Medical": ["heart attack", "stroke", "bleeding", "unconscious", "breathing", "pain", "ambulance", "doctor", "hospital", "injury", "blood"],
            "Fire": ["fire", "smoke", "burning", "flames", "explosion", "smell", "alarm"],
            "Police": ["gun", "shoot", "robbery", "theft", "fight", "assault", "police", "intruder", "stalker", "threat"],
            "Accident": ["crash", "collision", "hit", "run over", "car", "vehicle", "traffic"],
            "Other": []
        }
        self.high_risk_keywords = ["kill", "die", "bomb", "suicide", "hostage", "shooting", "weapon", "trapped"]

    def classify_emergency(self, text):
        text_lower = text.lower()
        
        # 0. Prank/Negation Check (Override)
        prank_indicators = ["just kidding", "just a joke", "prank", "not real", "false alarm", "fake"]
        if any(phrase in text_lower for phrase in prank_indicators):
            return "Prank / False Alarm", 0.9

        scores = {k: 0 for k in self.keywords}
        
        for category, words in self.keywords.items():
            for word in words:
                if word in text_lower:
                    scores[category] += 1
        
        # Default to Other if no keywords found
        if sum(scores.values()) == 0:
            return "Other", 0.0

        best_category = max(scores, key=scores.get)
        total_hits = sum(scores.values())
        confidence = scores[best_category] / total_hits if total_hits > 0 else 0.0
        
        return best_category, confidence

    def extract_entities(self, text):
        # Basic regex for entities - in a real system, use spaCy or NER
        # This is a placeholder for the prototype
        entities = []
        # Look for numbers (maybe addresses or counts)
        numbers = re.findall(r'\d+', text)
        if numbers:
            entities.append(f"Numbers: {', '.join(numbers)}")
        return entities

    def detect_high_risk_keywords(self, text):
        text = text.lower()
        found = [word for word in self.high_risk_keywords if word in text]
        return found
    
    def analyze_sentiment(self, text):
        blob = TextBlob(text)
        return blob.sentiment.polarity  # -1 to 1
