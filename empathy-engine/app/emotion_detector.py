"""
Emotion Detection Module
Detects fine-grained emotions from text using Hugging Face transformers
"""

from typing import Dict, Tuple
from transformers import pipeline
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmotionDetector:
    """
    Detects emotions in text using a pre-trained Hugging Face model.
    Maps emotions to categories and computes intensity scores.
    """
    
    def __init__(self):
        """Initialize the emotion classification pipeline."""
        try:
            self.classifier = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                device=-1  # Use CPU; change to 0 for GPU
            )
            logger.info("Emotion classifier loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load emotion classifier: {e}")
            raise
    
    def detect_emotion(self, text: str) -> Dict[str, any]:
        """
        Detect emotions in the given text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary containing:
            - emotion: Primary emotion category
            - confidence: Confidence score (0-1)
            - intensity: Computed intensity (0-1)
            - all_scores: Raw scores from classifier
        """
        if not text or len(text.strip()) == 0:
            return self._get_neutral_emotion()
        
        try:
            # Get predictions from the model
            results = self.classifier(text[:512])  # Truncate to 512 chars for model
            
            # Build emotion scores dictionary
            emotion_scores = {result['label']: result['score'] for result in results}
            
            # Determine primary emotion and map to category
            primary_emotion = max(emotion_scores, key=emotion_scores.get)
            confidence = emotion_scores[primary_emotion]
            
            # Map to broader categories and compute intensity
            category, intensity = self._map_emotion_category(primary_emotion, confidence)
            
            return {
                'emotion': category,
                'primary_emotion': primary_emotion,
                'confidence': confidence,
                'intensity': intensity,
                'all_scores': emotion_scores
            }
        except Exception as e:
            logger.error(f"Error detecting emotion: {e}")
            return self._get_neutral_emotion()
    
    @staticmethod
    def _map_emotion_category(emotion: str, confidence: float) -> Tuple[str, float]:
        """
        Map fine-grained emotions to broader categories with intensity.
        
        Args:
            emotion: Fine-grained emotion from model
            confidence: Confidence score from model
            
        Returns:
            Tuple of (category, intensity)
        """
        # Emotion category mapping
        positive_emotions = ['joy', 'surprise']
        negative_emotions = ['anger', 'fear', 'sadness', 'disgust']
        neutral_emotions = ['neutral']
        
        if emotion.lower() in positive_emotions:
            return 'positive', confidence
        elif emotion.lower() in negative_emotions:
            return 'negative', confidence
        else:
            return 'neutral', confidence
    
    @staticmethod
    def _get_neutral_emotion() -> Dict:
        """Return a neutral emotion response."""
        return {
            'emotion': 'neutral',
            'primary_emotion': 'neutral',
            'confidence': 1.0,
            'intensity': 0.5,
            'all_scores': {'neutral': 1.0}
        }


def detect_text_emotion(text: str) -> Dict[str, any]:
    """
    Convenience function to detect emotion in text.
    
    Args:
        text: Input text
        
    Returns:
        Emotion detection result
    """
    detector = EmotionDetector()
    return detector.detect_emotion(text)
