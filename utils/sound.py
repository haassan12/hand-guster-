"""
Sound feedback manager.
Generates synthetic sound effects and plays them on gesture triggers.
"""

import os
import wave
import struct
import math
import threading


class SoundManager:
    """
    Manages sound effects for gesture feedback.
    Generates WAV files programmatically and plays them using winsound.
    Falls back to silent mode if audio is unavailable.
    """

    def __init__(self, sounds_dir, enabled=True, volume=0.5):
        self.sounds_dir = sounds_dir
        self.enabled = enabled
        self.volume = volume
        self._available = True

        try:
            import winsound
            self._winsound = winsound
        except ImportError:
            self._available = False

        # Generate sound files if they don't exist
        if self._available and enabled:
            os.makedirs(sounds_dir, exist_ok=True)
            self._generate_sounds()

    def _generate_sounds(self):
        """Generate synthetic sci-fi sound effects as WAV files."""
        sounds = {
            "activate": self._gen_activate_tone,
            "click": self._gen_click_tone,
            "switch": self._gen_switch_tone,
            "pause": self._gen_pause_tone,
            "resume": self._gen_resume_tone,
            "error": self._gen_error_tone,
        }

        for name, generator in sounds.items():
            path = os.path.join(self.sounds_dir, f"{name}.wav")
            if not os.path.exists(path):
                try:
                    generator(path)
                except Exception:
                    pass

    def play(self, sound_name):
        """
        Play a sound effect (non-blocking).
        
        Args:
            sound_name: one of 'activate', 'click', 'switch', 'pause', 'resume'
        """
        if not self.enabled or not self._available:
            return

        path = os.path.join(self.sounds_dir, f"{sound_name}.wav")
        if os.path.exists(path):
            thread = threading.Thread(
                target=self._play_async, args=(path,), daemon=True
            )
            thread.start()

    def _play_async(self, path):
        """Play sound file asynchronously."""
        try:
            self._winsound.PlaySound(
                path, self._winsound.SND_FILENAME | self._winsound.SND_ASYNC
            )
        except Exception:
            pass

    def _write_wav(self, path, samples, sample_rate=44100):
        """Write samples to a WAV file."""
        with wave.open(path, "w") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            for sample in samples:
                clamped = max(-1.0, min(1.0, sample * self.volume))
                packed = struct.pack("h", int(clamped * 32767))
                wav.writeframes(packed)

    def _gen_activate_tone(self, path):
        """Rising sci-fi activation tone."""
        rate = 44100
        duration = 0.25
        samples = []
        for i in range(int(rate * duration)):
            t = i / rate
            freq = 600 + (1200 * t / duration)  # Rising frequency
            envelope = min(1.0, t * 20) * max(0.0, 1.0 - t / duration)
            sample = math.sin(2 * math.pi * freq * t) * envelope * 0.6
            # Add harmonic
            sample += math.sin(2 * math.pi * freq * 2 * t) * envelope * 0.15
            samples.append(sample)
        self._write_wav(path, samples, rate)

    def _gen_click_tone(self, path):
        """Short click/tap sound."""
        rate = 44100
        duration = 0.08
        samples = []
        for i in range(int(rate * duration)):
            t = i / rate
            freq = 1200
            envelope = max(0.0, 1.0 - t / duration) ** 3
            sample = math.sin(2 * math.pi * freq * t) * envelope * 0.5
            samples.append(sample)
        self._write_wav(path, samples, rate)

    def _gen_switch_tone(self, path):
        """Tab switching whoosh sound."""
        rate = 44100
        duration = 0.2
        samples = []
        for i in range(int(rate * duration)):
            t = i / rate
            freq = 800 + 400 * math.sin(math.pi * t / duration)
            envelope = math.sin(math.pi * t / duration) ** 0.5
            sample = math.sin(2 * math.pi * freq * t) * envelope * 0.4
            # Add noise component for whoosh effect
            import random
            noise = (random.random() - 0.5) * 0.1 * envelope
            samples.append(sample + noise)
        self._write_wav(path, samples, rate)

    def _gen_pause_tone(self, path):
        """Descending pause tone."""
        rate = 44100
        duration = 0.3
        samples = []
        for i in range(int(rate * duration)):
            t = i / rate
            freq = 1000 - (600 * t / duration)  # Falling frequency
            envelope = max(0.0, 1.0 - t / duration)
            sample = math.sin(2 * math.pi * freq * t) * envelope * 0.5
            samples.append(sample)
        self._write_wav(path, samples, rate)

    def _gen_resume_tone(self, path):
        """Ascending resume tone."""
        rate = 44100
        duration = 0.3
        samples = []
        for i in range(int(rate * duration)):
            t = i / rate
            freq = 400 + (800 * t / duration)  # Rising frequency
            envelope = min(1.0, t * 10) * max(0.0, 1.0 - (t / duration) ** 2)
            sample = math.sin(2 * math.pi * freq * t) * envelope * 0.5
            samples.append(sample)
        self._write_wav(path, samples, rate)

    def _gen_error_tone(self, path):
        """Error/rejection buzz."""
        rate = 44100
        duration = 0.2
        samples = []
        for i in range(int(rate * duration)):
            t = i / rate
            freq = 200
            envelope = max(0.0, 1.0 - t / duration)
            # Square-ish wave for buzz
            sample = (1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0)
            sample *= envelope * 0.3
            samples.append(sample)
        self._write_wav(path, samples, rate)
