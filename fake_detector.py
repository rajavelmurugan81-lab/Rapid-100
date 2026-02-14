class FakeDetector:
    def calculate_fake_probability(self, text, sentiment, risk_score):
        fake_prob = 10 # Base probability of 10%
        reasons = []

        text_lower = text.lower()
        words = text_lower.split()
        word_count = len(words)
        
        # 1. Short text check (Stricter)
        if word_count < 4:
            fake_prob += 50
            reasons.append("Call extremely short")
        elif word_count < 8:
            fake_prob += 20
            reasons.append("Call very short")

        # 2. Laughter and Non-serious markers (Expanded)
        suspicious_phrases = [
            "joke", "prank", "funny", "haha", "lol", "lmao", "rofl", "kidding", 
            "fake", "bored", "whatever", "nothing", "hello hello", "wrong number",
            "pizza", "order", "delivery", "just kidding", "ha ha", "he he"
        ]
        
        laughter_markers = ["(laughs)", "[laughter]", "hehe", "hihi"]
        
        if any(phrase in text_lower for phrase in suspicious_phrases):
            fake_prob += 60
            reasons.append("Suspicious vocabulary/phrases detected")
            
        if any(m in text_lower for m in laughter_markers):
            fake_prob += 70
            reasons.append("Laughter detected")

        # 3. Sentiment Mismatch
        # If it's a "Critical" situation but sentiment is Positive (happy)
        if risk_score > 70 and sentiment > 0.3:
            fake_prob += 40
            reasons.append("Emotional mismatch (Happy tone in crisis)")

        # 4. Repetition Check (Pranks often repeat words like "hello? hello?")
        if word_count > 6:
            unique_ratio = len(set(words)) / word_count
            if unique_ratio < 0.4:
                fake_prob += 30
                reasons.append("Highly repetitive speech")

        # 5. Low Risk + Casual Tone
        if risk_score < 20 and sentiment > 0.1:
             fake_prob += 10

        # Caps
        fake_prob = min(100, max(0, fake_prob))
        
        return fake_prob, reasons
