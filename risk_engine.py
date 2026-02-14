class RiskEngine:
    def evaluate_risk(self, text, emergency_type, sentiment, high_risk_keywords):
        # 0. Immediate Prank Suppression
        if emergency_type == "Prank / False Alarm":
            return {
                "threat_level": 0,
                "risk_score": 0,
                "urgency": "Non-Emergency (Prank)"
            }

        threat_level = 1
        risk_score = 10
        urgency = "Low"

        # 1. Base Logic
        if emergency_type in ["Fire", "Police", "Accident"]:
            risk_score += 30
        if emergency_type == "Medical":
            risk_score += 40 # Medical is usually high urgency

        # 2. Keyword Logic
        if high_risk_keywords:
            risk_score += 40
            threat_level = 3
            if "bomb" in high_risk_keywords or "hostage" in high_risk_keywords or "shooting" in high_risk_keywords:
                threat_level = 4
                risk_score = 100

        # 3. Sentiment Logic (Negative sentiment increases risk logic)
        if sentiment < -0.5:
            risk_score += 20
        elif sentiment < -0.2:
            risk_score += 10
            
        # 4. Cap Risk Score
        risk_score = min(100, max(0, risk_score))

        # 5. Determine Urgency
        if risk_score >= 80:
            urgency = "Critical"
        elif risk_score >= 60:
            urgency = "High"
        elif risk_score >= 30:
            urgency = "Medium"
        else:
            urgency = "Low"

        # Update Threat Level based on score if it wasn't already set high
        if risk_score >= 80 and threat_level < 3:
            threat_level = 3
        if risk_score >= 90:
            threat_level = 4

        return {
            "threat_level": threat_level,
            "risk_score": risk_score,
            "urgency": urgency
        }
