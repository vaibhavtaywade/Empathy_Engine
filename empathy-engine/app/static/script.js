// The Empathy Engine - Frontend Script

class EmpathyEngine {
    constructor() {
        this.initializeElements();
        this.attachEventListeners();
        this.audioUrl = null;
        this.currentAudioFilename = null;
    }

    initializeElements() {
        this.inputText = document.getElementById('inputText');
        this.charCount = document.getElementById('charCount');
        this.synthesizeBtn = document.getElementById('synthesizeBtn');
        this.emotionResult = document.getElementById('emotionResult');
        this.emotionEmpty = document.getElementById('emotionEmpty');
        this.statusMsg = document.getElementById('statusMsg');
        this.loadingIndicator = document.getElementById('loadingIndicator');
        this.playerSection = document.getElementById('playerSection');
        this.audioPlayer = document.getElementById('audioPlayer');
        this.downloadBtn = document.getElementById('downloadBtn');
        this.copyLinkBtn = document.getElementById('copyLinkBtn');
    }

    attachEventListeners() {
        this.inputText.addEventListener('input', () => this.updateCharCount());
        this.synthesizeBtn.addEventListener('click', () => this.handleSynthesize());
        this.downloadBtn.addEventListener('click', () => this.downloadAudio());
        this.copyLinkBtn.addEventListener('click', () => this.copyAudioLink());
    }

    updateCharCount() {
        this.charCount.textContent = this.inputText.value.length;
    }

    async handleSynthesize() {
        const text = this.inputText.value.trim();

        // Validation
        if (!text) {
            this.showStatus('Please enter some text', 'error');
            return;
        }

        if (text.length > 1000) {
            this.showStatus('Text is too long (max 1000 characters)', 'error');
            return;
        }

        // Disable button and show loading
        this.synthesizeBtn.disabled = true;
        this.showLoading(true);
        this.hideStatus();

        try {
            const response = await fetch('/api/synthesize', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            });

            const data = await response.json();

            if (data.success) {
                // Update emotion display
                this.displayEmotionData(data);

                // Setup audio player
                this.audioUrl = data.audio_url;
                this.currentAudioFilename = data.audio_filename;
                this.audioPlayer.src = this.audioUrl;
                this.playerSection.classList.remove('hidden');

                // Show success message
                this.showStatus(
                    `Successfully synthesized audio with ${data.emotion} emotion!`,
                    'success'
                );
            } else {
                this.showStatus(data.message || 'Error synthesizing audio', 'error');
            }
        } catch (error) {
            console.error('Error:', error);
            this.showStatus('Error communicating with server: ' + error.message, 'error');
        } finally {
            this.synthesizeBtn.disabled = false;
            this.showLoading(false);
        }
    }

    displayEmotionData(data) {
        // Show emotion result and hide empty state
        this.emotionResult.classList.remove('hidden');
        this.emotionEmpty.classList.add('hidden');

        // Update emotion displays
        document.getElementById('primaryEmotion').textContent = 
            this.formatEmotion(data.primary_emotion);
        document.getElementById('emotionCategory').textContent = 
            data.emotion.toUpperCase();
        document.getElementById('emotionIntensity').textContent = 
            (data.intensity * 100).toFixed(0) + '%';
        document.getElementById('emotionConfidence').textContent = 
            (data.confidence * 100).toFixed(1) + '%';

        // Fetch and display detailed emotion scores
        this.fetchEmotionScores(data.text);
    }

    async fetchEmotionScores(text) {
        try {
            const response = await fetch('/api/emotion/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            });

            const data = await response.json();

            if (data.success) {
                this.displayEmotionScores(data.all_scores);
            }
        } catch (error) {
            console.error('Error fetching emotion scores:', error);
        }
    }

    displayEmotionScores(scores) {
        const scoresContainer = document.getElementById('emotionScores');
        scoresContainer.innerHTML = '';

        // Sort scores by value (descending)
        const sortedScores = Object.entries(scores)
            .sort(([, a], [, b]) => b - a);

        sortedScores.forEach(([emotion, score]) => {
            const scoreElement = document.createElement('div');
            scoreElement.className = 'score-bar';

            scoreElement.innerHTML = `
                <span class="score-label">${this.formatEmotion(emotion)}</span>
                <div class="score-bar-bg">
                    <div class="score-bar-fill" style="width: ${score * 100}%"></div>
                </div>
                <span class="score-value">${(score * 100).toFixed(1)}%</span>
            `;

            scoresContainer.appendChild(scoreElement);
        });
    }

    formatEmotion(emotion) {
        // Convert emotion string to display format
        return emotion
            .split('_')
            .map(word => word.charAt(0).toUpperCase() + word.slice(1))
            .join(' ');
    }

    downloadAudio() {
        if (!this.audioUrl || !this.currentAudioFilename) {
            this.showStatus('No audio available to download', 'error');
            return;
        }

        // Create download link
        const link = document.createElement('a');
        link.href = this.audioUrl;
        link.download = this.currentAudioFilename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        this.showStatus('Audio downloaded successfully!', 'success');
    }

    copyAudioLink() {
        if (!this.audioUrl) {
            this.showStatus('No audio URL available', 'error');
            return;
        }

        const fullUrl = window.location.origin + this.audioUrl;
        navigator.clipboard.writeText(fullUrl).then(() => {
            this.showStatus('Audio link copied to clipboard!', 'success');
        }).catch(error => {
            console.error('Error copying to clipboard:', error);
            this.showStatus('Failed to copy link to clipboard', 'error');
        });
    }

    showStatus(message, type = 'info') {
        this.statusMsg.textContent = message;
        this.statusMsg.className = `status-message ${type}`;
        this.statusMsg.classList.remove('hidden');

        // Auto-hide after 5 seconds
        setTimeout(() => {
            this.hideStatus();
        }, 5000);
    }

    hideStatus() {
        this.statusMsg.classList.add('hidden');
    }

    showLoading(show) {
        if (show) {
            this.loadingIndicator.classList.remove('hidden');
        } else {
            this.loadingIndicator.classList.add('hidden');
        }
    }
}

// Initialize the application when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.empathyEngine = new EmpathyEngine();
    
    console.log('🎤 The Empathy Engine initialized successfully!');
});
