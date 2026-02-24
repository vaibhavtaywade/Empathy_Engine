# The Empathy Engine - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application

**Option A: Web Interface (Recommended)**
```bash
python main.py
```
Then open: **http://localhost:5000**

**Option B: Interactive CLI**
```bash
python main.py --cli
```

### Step 3: Test It Out

1. Enter some text (try something emotional!)
2. Click "Synthesize & Play"
3. Listen to the emotionally-aware audio
4. Download or share the audio file

---

## 📝 Example Texts to Try

### Happy/Positive Emotions
- "I just got promoted! This is the best day of my life!"
- "That's wonderful news! I'm so thrilled!"
- "I love this! Thank you so much!"

### Sad/Negative Emotions  
- "I'm devastated about what happened."
- "This situation is breaking my heart."
- "I can't believe this terrible thing occurred."

### Neutral/Factual
- "The meeting is scheduled for next Tuesday."
- "The project deadline is December 31st."
- "Please review the documentation."

### Mixed Emotions
- "I'm nervous but excited about the opportunity!"
- "I appreciate your concern, but I'll be fine."

---

## 🔍 What's Happening Behind the Scenes

1. **Text Analysis** → Your text is sent to emotion detection
2. **Emotion Detection** → AI model identifies emotions (joy, sadness, anger, etc.)
3. **Intensity Calculation** → Determines how strong the emotion is
4. **Voice Modulation** → Adjusts speech rate, pitch, and volume
5. **Audio Synthesis** → Generates emotional, expressive audio

---

## 🎯 Key Features

✅ **Real-time emotion detection** with 6+ emotion categories  
✅ **Dynamic voice modulation** based on detected emotion  
✅ **Web interface** with instant audio playback  
✅ **REST API** for programmatic access  
✅ **CLI mode** for batch processing  
✅ **Audio download** support  

---

## 📚 Learn More

- **Full Documentation:** See [README.md](README.md)
- **Design Details:** See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Source Code Comments:** Check the Python files for implementation details

---

## ⚡ Common Issues

**Q: "Module not found" error?**  
A: Run `pip install -r requirements.txt` again

**Q: Slow first run?**  
A: The emotion detection model downloads ~1GB on first run (2-5 minutes)

**Q: No audio playing?**  
A: Ensure your system volume is up and browser audio is enabled

---

## 🎤 Ready to Explore?

Start the web server and let The Empathy Engine give AI a human voice!

```bash
python main.py
```

Open: http://localhost:5000

**Enjoy! 🎉**
