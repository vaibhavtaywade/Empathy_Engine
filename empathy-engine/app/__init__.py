"""
The Empathy Engine - App Package
Core modules for emotion detection and voice modulation
"""

from .emotion_detector import EmotionDetector, detect_text_emotion
from .voice_modulator import VoiceModulator, TextToSpeechService

__version__ = '1.0.0'
__author__ = 'Empathy Engine Team'

__all__ = [
    'EmotionDetector',
    'detect_text_emotion',
    'VoiceModulator',
    'TextToSpeechService'
]
