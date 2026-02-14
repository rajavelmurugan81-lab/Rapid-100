import threading
import uuid
import time
import logging
from concurrent.futures import ThreadPoolExecutor

from speech import SpeechProcessor
from classifier import Classifier
from risk_engine import RiskEngine
from fake_detector import FakeDetector
from llm_service import LLMService

logger = logging.getLogger(__name__)

class CallManager:
    def __init__(self):
        self.active_calls = {} # Dictionary to store call data by ID
        self.executor = ThreadPoolExecutor(max_workers=5) # Process up to 5 calls in parallel
        
        # Initialize modules once (except speech model which might be heavy, but for now we load it here)
        self.speech_processor = SpeechProcessor()
        self.classifier = Classifier()
        self.risk_engine = RiskEngine()
        self.fake_detector = FakeDetector()
        self.llm_service = LLMService()

    def process_call(self, audio_path):
        """
        Starts processing a call in a separate thread.
        Returns the call_id immediately.
        """
        call_id = str(uuid.uuid4())
        self.active_calls[call_id] = {
            "status": "Processing",
            "audio_path": audio_path,
            "transcript": "",
            "language": "",
            "emergency_type": "",
            "confidence": 0,
            "threat_level": 0,
            "risk_score": 0,
            "urgency": "",
            "fake_probability": 0,
            "fake_reasons": [],
            "llm_analysis": {},
            "human_verification_required": False,
            "timestamp": time.time()
        }

        # Submit the processing task to the thread pool
        self.executor.submit(self._process_call_task, call_id, audio_path)
        return call_id

    def _process_call_task(self, call_id, audio_path):
        try:
            logger.info(f"Starting processing for call {call_id}")
            self.active_calls[call_id]["status"] = "Transcribing..."
            
            # 1. Speech to Text
            transcript, language = self.speech_processor.transcribe(audio_path)
            
            # Stricter check: If transcript is None, empty, or just whitespace/too short
            if not transcript or len(transcript.strip()) < 2:
                self.active_calls[call_id]["status"] = "Failed (No Speech Detected)"
                logger.warning(f"Call {call_id}: No speech detected.")
                return

            self.active_calls[call_id]["transcript"] = transcript
            self.active_calls[call_id]["language"] = language
            self.active_calls[call_id]["status"] = "Analyzing (Rules)..."

            # 2. Rule-Based Classification (Instant)
            emergency_type, confidence = self.classifier.classify_emergency(transcript)
            high_risk_keywords = self.classifier.detect_high_risk_keywords(transcript)
            sentiment = self.classifier.analyze_sentiment(transcript)

            self.active_calls[call_id]["emergency_type"] = emergency_type
            self.active_calls[call_id]["confidence"] = confidence

            # 3. Risk Assessment
            risk_data = self.risk_engine.evaluate_risk(transcript, emergency_type, sentiment, high_risk_keywords)
            self.active_calls[call_id].update(risk_data)

            # 4. Fake Detection
            fake_prob, fake_reasons = self.fake_detector.calculate_fake_probability(transcript, sentiment, risk_data["risk_score"])
            self.active_calls[call_id]["fake_probability"] = fake_prob
            self.active_calls[call_id]["fake_reasons"] = fake_reasons

            # 5. Fail-Safe Check
            if fake_prob > 70 or confidence < 0.4:
                 self.active_calls[call_id]["human_verification_required"] = True
            
            # Update status before LLM
            self.active_calls[call_id]["status"] = "Analyzing (AI)..."

            # 6. LLM Analysis (Blocking/Slow)
            llm_result = self.llm_service.generate_analysis(transcript)
            self.active_calls[call_id]["llm_analysis"] = llm_result

            self.active_calls[call_id]["status"] = "Completed"
            logger.info(f"Finished processing call {call_id}")

        except Exception as e:
            logger.error(f"Error processing call {call_id}: {e}")
            self.active_calls[call_id]["status"] = f"Error: {str(e)}"

    def get_call_data(self, call_id):
        return self.active_calls.get(call_id)

    def get_all_calls(self):
        return self.active_calls
