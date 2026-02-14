import requests
import json
import logging
from config import Config

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.api_key = Config.OPENROUTER_API_KEY
        self.url = Config.OPENROUTER_URL
        self.model = Config.OPENROUTER_MODEL

    def generate_analysis(self, transcript, specific_prompt=None):
        if not self.api_key:
            logger.warning("OpenRouter API Key not found. Returning mock data.")
            return self._mock_response()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        system_prompt = """
        You are an AI assistant for Emergency Call Triage. 
        Analyze the following call transcript.
        Provide a JSON response with the following keys:
        - summary: A concise summary of the emergency.
        - threat_explanation: Why this is considered a threat (or not).
        - follow_up_questions: A list of 3 critical questions to ask the caller.
        - fake_call_reasoning: Analysis of whether this could be a fake call.
        """

        if specific_prompt:
            system_prompt = specific_prompt

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": transcript}
            ]
        }

        try:
            response = requests.post(self.url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # Try to parse JSON from the content
            try:
                # Sometimes LLMs wrap JSON in backticks
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].strip()
                
                return json.loads(content)
            except json.JSONDecodeError:
                logger.error("Failed to parse LLM response as JSON. Returning raw content in wrapper.")
                return {
                    "summary": content,
                    "threat_explanation": "Could not parse structured data.",
                    "follow_up_questions": [],
                    "fake_call_reasoning": "N/A"
                }

        except Exception as e:
            logger.error(f"LLM API call failed: {e}")
            return self._fallback_response()

    def _mock_response(self):
        return {
            "summary": "[MOCK] Emergency reported. User is asking for help.",
            "threat_explanation": "[MOCK] High intensity keywords detected.",
            "follow_up_questions": ["Where are you located?", "Is anyone else injured?", "Are you safe right now?"],
            "fake_call_reasoning": "[MOCK] Caller sounds distressed, likely genuine."
        }

    def _fallback_response(self):
        return {
            "summary": "[FALLBACK] Automatic summary generation failed.",
            "threat_explanation": "system error.",
            "follow_up_questions": ["What is your emergency?", "What is your location?"],
            "fake_call_reasoning": "Analysis unavailable."
        }
