"""
Flask Server - The Empathy Engine
Web application and API server
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
from datetime import datetime
import logging
from pathlib import Path
from app.emotion_detector import EmotionDetector
from app.voice_modulator import TextToSpeechService

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get the app directory
APP_DIR = os.path.dirname(__file__)

# Initialize Flask app
app = Flask(__name__, 
            template_folder=os.path.join(APP_DIR, 'app', 'templates'),
            static_folder=os.path.join(APP_DIR, 'app', 'static'))

# Configuration
OUTPUT_DIR = os.path.join(APP_DIR, 'outputs')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Initialize services
try:
    emotion_detector = EmotionDetector()
    tts_service = TextToSpeechService(voice_id=0)
except Exception as e:
    logger.error(f"Failed to initialize services: {e}")


# ============= Web Routes =============

@app.route('/')
def index():
    """Render the main web interface."""
    return render_template('index.html')


@app.route('/about')
def about():
    """Render the about page."""
    return render_template('about.html')


# ============= API Endpoints =============

@app.route('/api/synthesize', methods=['POST'])
def api_synthesize():
    """
    API endpoint to synthesize speech with emotion modulation.
    
    Request JSON:
    {
        "text": "The text to synthesize",
        "voice_id": 0 (optional)
    }
    
    Response JSON:
    {
        "success": bool,
        "message": str,
        "emotion": str,
        "intensity": float,
        "confidence": float,
        "audio_url": str (if successful)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'success': False, 'message': 'Missing required field: text'}), 400
        
        text = data['text'].strip()
        
        if not text:
            return jsonify({'success': False, 'message': 'Text cannot be empty'}), 400
        
        if len(text) > 1000:
            return jsonify({'success': False, 'message': 'Text too long (max 1000 characters)'}), 400
        
        # Detect emotion
        logger.info(f"Detecting emotion for text: {text[:50]}...")
        emotion_data = emotion_detector.detect_emotion(text)
        
        # Generate output filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]
        output_filename = f"empathy_engine_{timestamp}.wav"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        
        # Synthesize with modulation
        logger.info(f"Synthesizing with emotion: {emotion_data['emotion']}")
        success, message, metadata = tts_service.synthesize(
            text=text,
            emotion_data=emotion_data,
            output_path=output_path
        )
        
        if not success:
            return jsonify({
                'success': False,
                'message': message
            }), 500
        
        # Return success response
        return jsonify({
            'success': True,
            'message': message,
            'emotion': emotion_data['emotion'],
            'primary_emotion': emotion_data['primary_emotion'],
            'intensity': emotion_data['intensity'],
            'confidence': float(emotion_data['confidence']),
            'audio_filename': output_filename,
            'audio_url': f'/api/audio/{output_filename}'
        }), 200
    
    except Exception as e:
        logger.error(f"Error in synthesize endpoint: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/audio/<filename>')
def get_audio(filename):
    """
    Get generated audio file.
    
    Args:
        filename: Audio filename
    """
    try:
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        # Security check - ensure file is in output directory
        if not os.path.abspath(filepath).startswith(os.path.abspath(OUTPUT_DIR)):
            return jsonify({'error': 'Invalid filename'}), 403
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(filepath, mimetype='audio/wav')
    
    except Exception as e:
        logger.error(f"Error serving audio file: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/voices', methods=['GET'])
def get_voices():
    """Get list of available voices."""
    try:
        voices = tts_service.modulator.get_available_voices()
        return jsonify({'success': True, 'voices': voices}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/emotion/analyze', methods=['POST'])
def analyze_emotion():
    """
    Analyze emotion without generating audio.
    
    Request JSON:
    {
        "text": "Text to analyze"
    }
    
    Response JSON:
    {
        "success": bool,
        "emotion": str,
        "primary_emotion": str,
        "intensity": float,
        "confidence": float,
        "all_scores": dict
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'success': False, 'message': 'Missing required field: text'}), 400
        
        text = data['text'].strip()
        
        if not text:
            return jsonify({'success': False, 'message': 'Text cannot be empty'}), 400
        
        emotion_data = emotion_detector.detect_emotion(text)
        
        return jsonify({
            'success': True,
            'emotion': emotion_data['emotion'],
            'primary_emotion': emotion_data['primary_emotion'],
            'intensity': emotion_data['intensity'],
            'confidence': float(emotion_data['confidence']),
            'all_scores': {k: float(v) for k, v in emotion_data['all_scores'].items()}
        }), 200
    
    except Exception as e:
        logger.error(f"Error analyzing emotion: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'Empathy Engine',
        'version': '1.0.0'
    }), 200


# ============= Error Handlers =============

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
