"""
The Empathy Engine - Main Application
Entry point for both CLI and Flask server
"""

import argparse
import sys
import os
from pathlib import Path

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app.emotion_detector import EmotionDetector
from app.voice_modulator import TextToSpeechService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_cli():
    """Run the application in CLI mode."""
    print("\n" + "=" * 60)
    print("         THE EMPATHY ENGINE - CLI MODE")
    print("=" * 60)
    print("\nYour AI-powered emotional text-to-speech system.")
    print("Type 'quit' to exit.\n")
    
    # Initialize services
    try:
        emotion_detector = EmotionDetector()
        tts_service = TextToSpeechService(voice_id=0)
    except Exception as e:
        print(f"Error initializing services: {e}")
        return
    
    # Create output directory
    output_dir = os.path.join(os.path.dirname(__file__), 'outputs')
    os.makedirs(output_dir, exist_ok=True)
    
    iteration = 0
    while True:
        try:
            # Get user input
            print("-" * 60)
            text = input("\nEnter text to synthesize (or 'quit' to exit): ").strip()
            
            if text.lower() in ['quit', 'exit', 'q']:
                print("\nThank you for using The Empathy Engine!")
                break
            
            if not text:
                print("Please enter some text.")
                continue
            
            if len(text) > 1000:
                print("Text is too long (max 1000 characters).")
                continue
            
            iteration += 1
            
            # Detect emotion
            print(f"\n🔍 Analyzing emotion...")
            emotion_data = emotion_detector.detect_emotion(text)
            
            print(f"   Emotion: {emotion_data['emotion'].upper()}")
            print(f"   Primary: {emotion_data['primary_emotion']}")
            print(f"   Intensity: {emotion_data['intensity']:.2%}")
            print(f"   Confidence: {emotion_data['confidence']:.2%}")
            
            # Generate audio
            output_filename = f"empathy_engine_cli_{iteration}.wav"
            output_path = os.path.join(output_dir, output_filename)
            
            print(f"\n🎤 Generating audio...")
            success, message, metadata = tts_service.synthesize(
                text=text,
                emotion_data=emotion_data,
                output_path=output_path
            )
            
            if success:
                print(f"   ✓ {message}")
                print(f"   📁 File: {output_path}")
            else:
                print(f"   ✗ {message}")
        
        except KeyboardInterrupt:
            print("\n\nInterrupted by user.")
            break
        except Exception as e:
            print(f"Error: {e}")
            logger.error(f"CLI error: {e}", exc_info=True)


def run_server():
    """Run the Flask server."""
    print("\n" + "=" * 60)
    print("    THE EMPATHY ENGINE - FLASK SERVER")
    print("=" * 60)
    print("\nStarting web interface...")
    print("Open your browser and go to: http://localhost:5000\n")
    
    # Import Flask app
    from run_server import app
    
    try:
        app.run(debug=False, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Error running server: {e}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='The Empathy Engine - Emotion-Aware Text-to-Speech',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --cli          # Run interactive CLI
  python main.py --server       # Run Flask web server
  python main.py                # Default: Flask server
        """
    )
    
    parser.add_argument(
        '--cli',
        action='store_true',
        help='Run in CLI mode (interactive)'
    )
    parser.add_argument(
        '--server',
        action='store_true',
        help='Run Flask server'
    )
    
    args = parser.parse_args()
    
    # Default to server mode if no args specified
    if not args.cli and not args.server:
        args.server = True
    
    if args.cli:
        run_cli()
    elif args.server:
        run_server()


if __name__ == '__main__':
    main()
