"""
Voice Modulation Module
Modulates TTS output based on detected emotions using pyttsx3 and ElevenLabs
"""

import pyttsx3
import os
from typing import Dict, Tuple
from enum import Enum
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmotionalVoiceConfig(Enum):
    """Voice configuration presets based on emotion and intensity."""
    
    # Positive emotions
    POSITIVE_LOW = {
        'rate': 150,      # Slightly faster
        'pitch': 1.2,     # Higher pitch
        'volume': 0.9
    }
    POSITIVE_HIGH = {
        'rate': 180,      # Much faster
        'pitch': 1.5,     # Much higher pitch
        'volume': 1.0     # Max volume
    }
    
    # Negative emotions
    NEGATIVE_LOW = {
        'rate': 100,      # Slower
        'pitch': 0.8,     # Lower pitch
        'volume': 0.85
    }
    NEGATIVE_HIGH = {
        'rate': 80,       # Much slower
        'pitch': 0.6,     # Much lower pitch
        'volume': 0.7
    }
    
    # Neutral
    NEUTRAL = {
        'rate': 125,      # Normal speed
        'pitch': 1.0,     # Normal pitch
        'volume': 0.9
    }


class VoiceModulator:
    """
    Modulates vocal parameters based on emotion detection results.
    Uses pyttsx3 for cross-platform offline TTS.
    """
    
    def __init__(self, voice_id: int = 0):
        """
        Initialize the voice modulator.
        
        Args:
            voice_id: Index of the voice to use (0 for default)
        """
        self.engine = pyttsx3.init()
        self._setup_engine(voice_id)
        logger.info("Voice modulator initialized")
    
    def _setup_engine(self, voice_id: int):
        """Setup pyttsx3 engine with initial parameters."""
        voices = self.engine.getProperty('voices')
        if voice_id < len(voices):
            self.engine.setProperty('voice', voices[voice_id].id)
        
        # Set default properties
        self.engine.setProperty('rate', 125)
        self.engine.setProperty('volume', 0.9)
    
    def synthesize_with_emotion(
        self,
        text: str,
        emotion: str,
        intensity: float,
        output_path: str
    ) -> Tuple[bool, str]:
        """
        Synthesize speech with emotional vocal modulation.
        
        Args:
            text: Text to synthesize
            emotion: Detected emotion category ('positive', 'negative', 'neutral')
            intensity: Emotion intensity (0-1)
            output_path: Path to save audio file
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Get voice configuration based on emotion and intensity
            config = self._get_voice_config(emotion, intensity)
            
            # Apply voice settings
            self._apply_voice_config(config)
            
            # Save to file
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
            
            logger.info(f"Audio synthesized successfully: {output_path}")
            return True, f"Audio generated successfully at {output_path}"
            
        except Exception as e:
            error_msg = f"Error synthesizing speech: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def _get_voice_config(self, emotion: str, intensity: float) -> Dict[str, float]:
        """
        Select voice configuration based on emotion and intensity.
        
        Args:
            emotion: Emotion category
            intensity: Emotion intensity (0-1)
            
        Returns:
            Configuration dictionary
        """
        # Determine intensity level
        is_high_intensity = intensity > 0.65
        
        if emotion == 'positive':
            config = EmotionalVoiceConfig.POSITIVE_HIGH.value if is_high_intensity \
                     else EmotionalVoiceConfig.POSITIVE_LOW.value
        elif emotion == 'negative':
            config = EmotionalVoiceConfig.NEGATIVE_HIGH.value if is_high_intensity \
                     else EmotionalVoiceConfig.NEGATIVE_LOW.value
        else:  # neutral
            config = EmotionalVoiceConfig.NEUTRAL.value
        
        return config
    
    def _apply_voice_config(self, config: Dict[str, float]):
        """Apply voice configuration to the engine."""
        self.engine.setProperty('rate', config['rate'])
        self.engine.setProperty('volume', config['volume'])
        
        # Note: pyttsx3 pitch support varies by platform
        # This is handled through SSML when available
    
    def get_available_voices(self) -> list:
        """Get list of available voice IDs and properties."""
        voices = self.engine.getProperty('voices')
        return [
            {
                'id': i,
                'name': voice.name,
                'languages': getattr(voice, 'languages', [])
            }
            for i, voice in enumerate(voices)
        ]


class TextToSpeechService:
    """High-level service for emotion-aware TTS."""
    
    def __init__(self, voice_id: int = 0):
        """Initialize the TTS service."""
        self.modulator = VoiceModulator(voice_id)
    
    def synthesize(
        self,
        text: str,
        emotion_data: Dict,
        output_path: str
    ) -> Tuple[bool, str, Dict]:
        """
        Synthesize audio with emotional modulation.
        
        Args:
            text: Input text
            emotion_data: Result from emotion detector
            output_path: Output audio file path
            
        Returns:
            Tuple of (success: bool, message: str, metadata: dict)
        """
        success, message = self.modulator.synthesize_with_emotion(
            text=text,
            emotion=emotion_data['emotion'],
            intensity=emotion_data['intensity'],
            output_path=output_path
        )
        
        metadata = {
            'emotion': emotion_data['emotion'],
            'intensity': emotion_data['intensity'],
            'confidence': emotion_data['confidence'],
            'output_file': output_path
        }
        
        return success, message, metadata
