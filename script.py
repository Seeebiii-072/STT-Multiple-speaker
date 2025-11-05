# import sounddevice as sd
# import queue
# import json
# from vosk import Model, KaldiRecognizer
#
# # -----------------------------
# # 🔹 Load English VOSK Model
# # -----------------------------
# VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"
# model = Model(VOSK_MODEL_PATH)
#
# # -----------------------------
# # 🔹 Audio Setup
# # -----------------------------
# sample_rate = 16000
# q = queue.Queue()
#
# def callback(indata, frames, time, status):
#     """Audio callback: push microphone data into queue"""
#     if status:
#         print(status)
#     q.put(bytes(indata))
#
# # -----------------------------
# # 🔹 Recognizer
# # -----------------------------
# rec = KaldiRecognizer(model, sample_rate)
#
# print("🎙️ Speak something... (Ctrl+C to stop)")
# print("------------------------------------")
#
# # -----------------------------
# # 🔹 Stream & Transcription Loop
# # -----------------------------
# with sd.RawInputStream(samplerate=sample_rate, blocksize=8000, dtype='int16',
#                        channels=1, callback=callback):
#     try:
#         while True:
#             data = q.get()
#             if rec.AcceptWaveform(data):
#                 result = json.loads(rec.Result())
#                 text = result.get("text", "")
#                 if text.strip():
#                     print("🗣️", text.capitalize())
#             else:
#                 partial = json.loads(rec.PartialResult()).get("partial", "")
#                 if partial.strip():
#                     print(f"\r⌛ {partial}", end="", flush=True)
#     except KeyboardInterrupt:
#         print("\n✅ Transcription stopped.")



import sounddevice as sd
import queue
import json
from vosk import Model, KaldiRecognizer

# -----------------------------
# Model path
# -----------------------------
VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"  # replace with your Urdu model

# -----------------------------
# Load model
# -----------------------------
print("🔄 Loading model...")
model = Model(VOSK_MODEL_PATH)
print("✅ Model loaded successfully!\n")

# -----------------------------
# Audio setup
# -----------------------------
sample_rate = 16000
q = queue.Queue()
rec = KaldiRecognizer(model, sample_rate)  # No spk_model

def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

# -----------------------------
# Real-time recognition
# -----------------------------
print("🎙️ Speak something... (Ctrl+C to stop)")
print("------------------------------------")

with sd.RawInputStream(samplerate=sample_rate, blocksize=8000,
                       dtype='int16', channels=1, callback=callback):
    try:
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                text = result.get("text", "").strip()
                if text:
                    print(f"🗣️ {text.capitalize()}")
            else:
                partial = json.loads(rec.PartialResult()).get("partial", "")
                if partial.strip():
                    print(f"\r⌛ {partial}", end="", flush=True)

    except KeyboardInterrupt:
        print("\n✅ Transcription stopped.")


# microphone_calibration.py
# import sounddevice as sd
# import numpy as np
# import time


# def calibrate_microphone():
#     print("🎤 Microphone Calibration")
#     print("Speak at normal volume for 5 seconds...")
#
#     # Record audio
#     audio = sd.rec(int(5 * 16000), samplerate=16000, channels=1)
#     sd.wait()
#
#     audio = audio.flatten()
#
#     # Calculate statistics
#     max_vol = np.max(np.abs(audio))
#     rms = np.sqrt(np.mean(audio ** 2))
#
#     print(f"📊 Calibration Results:")
#     print(f"   Maximum Volume: {max_vol:.4f}")
#     print(f"   Average Volume: {rms:.4f}")
#
#     # Recommended threshold
#     recommended_threshold = max(rms * 2, 0.02)
#     print(f"💡 Recommended SILENCE_THRESHOLD: {recommended_threshold:.4f}")
#
#     return recommended_threshold
#
#
# # Run calibration
# calibrate_microphone()
#cahlta
# import torch
# import numpy as np
# import sounddevice as sd
# import queue
# import time
# from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
#
# # ------------------------------------------------
# # 🚀 Ultra-Fast Configuration
# # ------------------------------------------------
# URDU_MODEL_NAME = "models/kingabzpro-wav2vec2-urdu"
#
# print("⚡ Loading model for real-time...")
# processor = Wav2Vec2Processor.from_pretrained(URDU_MODEL_NAME)
# model = Wav2Vec2ForCTC.from_pretrained(URDU_MODEL_NAME)
# model.eval()
#
# if torch.cuda.is_available():
#     model = model.to('cuda')
#
# # ------------------------------------------------
# # ⚡ Minimal Audio Setup
# # ------------------------------------------------
# sample_rate = 16000
# block_size = 2048  # Very small blocks for minimum latency
# q = queue.Queue()
#
#
# def audio_callback(indata, frames, time_, status):
#     q.put(indata.copy())
#
#
# # ------------------------------------------------
# # 🔥 Real-Time Loop (Simplified)
# # ------------------------------------------------
# print("\n🎙️ REAL-TIME URDU - SPEAK NOW!")
# print("Transcription: ", end='', flush=True)
#
# try:
#     with sd.InputStream(samplerate=sample_rate, blocksize=block_size,
#                         channels=1, dtype='float32', callback=audio_callback):
#
#         audio_buffer = []
#         buffer_size = 0
#         target_size = sample_rate * 1  # 1 second chunks
#
#         while True:
#             # Collect audio quickly
#             while not q.empty():
#                 audio_chunk = q.get().flatten()
#                 audio_buffer.append(audio_chunk)
#                 buffer_size += len(audio_chunk)
#
#                 # Process when we have enough data
#                 if buffer_size >= target_size:
#                     # Combine and process
#                     full_audio = np.concatenate(audio_buffer)
#
#                     # Fast transcription
#                     inputs = processor(full_audio, sampling_rate=sample_rate,
#                                        return_tensors="pt", padding=True)
#
#                     if torch.cuda.is_available():
#                         inputs.input_values = inputs.input_values.to('cuda')
#
#                     with torch.no_grad():
#                         logits = model(inputs.input_values).logits
#                         predicted_ids = torch.argmax(logits, dim=-1)
#                         text = processor.batch_decode(predicted_ids,
#                                                       skip_special_tokens=True)[0].strip()
#
#                     if text:
#                         print(f"\rTranscription: {text}", end='', flush=True)
#
#                     # Reset buffer but keep last 0.2s for context
#                     keep_samples = int(0.2 * sample_rate)
#                     if len(full_audio) > keep_samples:
#                         audio_buffer = [full_audio[-keep_samples:]]
#                         buffer_size = keep_samples
#                     else:
#                         audio_buffer = []
#                         buffer_size = 0
#
#             time.sleep(0.005)  # Very short sleep for maximum responsiveness
#
# except KeyboardInterrupt:
#     print("\n\n✅ Stopped")
#
# except Exception as e:
#     print(f"\n❌ Error: {e}")

# import torch
# import numpy as np
# import sounddevice as sd
# import queue
# # import threading
# import time
# import noisereduce as nr
# # from scipy import signal
# from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
#
# # ------------------------------------------------
# # ✅ Model Configuration - Lightweight for Speed
# # ------------------------------------------------
# URDU_MODEL_NAME = "models/kingabzpro-wav2vec2-urdu"
#
#
# def load_model():
#     print("⏳ Loading Urdu model...")
#     try:
#         processor = Wav2Vec2Processor.from_pretrained(URDU_MODEL_NAME)
#         model = Wav2Vec2ForCTC.from_pretrained(URDU_MODEL_NAME)
#         model.eval()
#
#         # GPU acceleration for speed
#         if torch.cuda.is_available():
#             model = model.to('cuda')
#             print("✅ Model loaded on GPU - Fast Mode!")
#         else:
#             print("✅ Model loaded on CPU")
#
#         return processor, model
#     except Exception as e:
#         print(f"❌ Error loading model: {e}")
#         return None, None
#
#
# # ------------------------------------------------
# # ⚡ Ultra-Fast Audio Settings
# # ------------------------------------------------
# sample_rate = 16000
# block_size = 4096  # Smaller blocks for lower latency
# q = queue.Queue()
#
#
# def audio_callback(indata, frames, time_, status):
#     """High-speed audio collection"""
#     q.put(indata.copy())
#
#
# # ------------------------------------------------
# # 🧹 Fast Preprocessing
# # ------------------------------------------------
# def preprocess_audio_fast(audio_input, sr):
#     """Minimal preprocessing for speed"""
#     try:
#         # Quick noise reduction
#         audio_input = nr.reduce_noise(y=audio_input, sr=sr, prop_decrease=0.6, stationary=True)
#
#         # Fast normalization
#         max_amp = np.max(np.abs(audio_input))
#         if max_amp > 0.01:
#             audio_input = audio_input / max_amp
#
#         return audio_input
#     except:
#         return audio_input
#
#
# # ------------------------------------------------
# # 🔄 Real-Time Processing Class
# # ------------------------------------------------
# class RealTimeTranscriber:
#     def __init__(self, model, processor):
#         self.model = model
#         self.processor = processor
#         self.audio_buffer = []
#         self.buffer_duration = 0
#         self.target_chunk_duration = 1.5  # Smaller chunks for faster response
#         self.last_transcription = ""
#         self.silence_threshold = 0.02
#         self.consecutive_silence = 0
#
#     def process_audio_chunk(self, audio_data):
#         """Process single audio chunk quickly"""
#         # Skip silent chunks
#         if np.max(np.abs(audio_data)) < self.silence_threshold:
#             self.consecutive_silence += 1
#             if self.consecutive_silence > 10:
#                 self.last_transcription = ""
#             return None
#
#         self.consecutive_silence = 0
#         self.audio_buffer.append(audio_data)
#         self.buffer_duration += len(audio_data) / sample_rate
#
#         # Process when we have enough audio
#         if self.buffer_duration >= self.target_chunk_duration:
#             audio_chunk = np.concatenate(self.audio_buffer)
#
#             # Fast preprocessing
#             processed_audio = preprocess_audio_fast(audio_chunk, sample_rate)
#
#             # Quick transcription
#             transcription = self.transcribe_fast(processed_audio)
#
#             # Reset buffer but keep some context
#             keep_samples = int(0.3 * sample_rate)  # Keep 300ms for context
#             if len(audio_chunk) > keep_samples:
#                 self.audio_buffer = [audio_chunk[-keep_samples:]]
#                 self.buffer_duration = keep_samples / sample_rate
#             else:
#                 self.audio_buffer = []
#                 self.buffer_duration = 0
#
#             return transcription
#
#         return None
#
#     def transcribe_fast(self, audio_input):
#         """Ultra-fast transcription"""
#         try:
#             inputs = self.processor(
#                 audio_input,
#                 sampling_rate=sample_rate,
#                 return_tensors="pt",
#                 padding=True
#             )
#
#             if torch.cuda.is_available():
#                 inputs.input_values = inputs.input_values.to('cuda')
#
#             with torch.no_grad():
#                 logits = self.model(inputs.input_values).logits
#                 predicted_ids = torch.argmax(logits, dim=-1)
#                 transcription = self.processor.batch_decode(
#                     predicted_ids,
#                     skip_special_tokens=True
#                 )[0].strip()
#
#             return transcription
#
#         except Exception as e:
#             print(f"Transcription error: {e}")
#             return ""
#
#
# # ------------------------------------------------
# # 🎯 Real-Time Display Manager
# # ------------------------------------------------
# class DisplayManager:
#     def __init__(self):
#         self.current_text = ""
#         self.line_length = 0
#         self.max_line_length = 80
#
#     def update_display(self, new_text):
#         """Update display with smooth scrolling effect"""
#         if not new_text:
#             return
#
#         # If same as last text, skip
#         if new_text == self.current_text:
#             return
#
#         self.current_text = new_text
#
#         # Clear line and print new text
#         print('\r' + ' ' * self.max_line_length, end='')  # Clear line
#         print(f'\r🗣️ {new_text}', end='', flush=True)
#
#
# # ------------------------------------------------
# # ⚡ Main Real-Time Loop
# # ------------------------------------------------
# def real_time_transcription():
#     urdu_processor, urdu_model = load_model()
#     if urdu_processor is None or urdu_model is None:
#         return
#
#     transcriber = RealTimeTranscriber(urdu_model, urdu_processor)
#     display = DisplayManager()
#
#     print(f"\n🎙️ Real-Time Urdu Transcription - SPEAK NOW!")
#     print("📊 Fast Mode: 1.5s chunks, Low latency")
#     print("💡 Tip: Speak clearly and at normal pace")
#     print("=" * 60)
#     print("\nListening...", end='', flush=True)
#
#     try:
#         with sd.InputStream(
#                 samplerate=sample_rate,
#                 blocksize=block_size,
#                 channels=1,
#                 dtype='float32',
#                 callback=audio_callback
#         ):
#             last_processing_time = time.time()
#             processing_interval = 0.3  # Process every 300ms
#
#             while True:
#                 current_time = time.time()
#
#                 # Process audio at fixed intervals for consistent speed
#                 if current_time - last_processing_time >= processing_interval:
#                     # Process all available audio chunks quickly
#                     chunks_processed = 0
#                     while not q.empty() and chunks_processed < 3:  # Limit chunks per cycle
#                         data = q.get()
#                         audio_data = data.flatten()
#
#                         transcription = transcriber.process_audio_chunk(audio_data)
#                         if transcription:
#                             display.update_display(transcription)
#
#                         chunks_processed += 1
#
#                     last_processing_time = current_time
#
#                 # Small sleep to prevent CPU overload
#                 time.sleep(0.01)
#
#     except KeyboardInterrupt:
#         print("\n\n✅ Real-time transcription stopped.")
#     except Exception as e:
#         print(f"\n❌ Error: {e}")
#
#
# # ------------------------------------------------
# # 🚀 Ultra-Fast Startup
# # ------------------------------------------------
# if __name__ == "__main__":
#     print("⚡ Urdu Real-Time Speech Recognition")
#     print("Loading...", end='', flush=True)
#
#     # Quick audio check
#     try:
#         sd.check_input_settings()
#         print("\r✅ Audio system ready!")
#     except:
#         print("\r⚠️  Audio warning: Using default settings")
#
#     real_time_transcription()

# import sounddevice as sd
# import numpy as np
# import queue
# import threading
# import time
# from faster_whisper import WhisperModel
#
# # -----------------------------
# # 🔹 Load model
# # -----------------------------
# MODEL_PATH = "models/Systranfaster-whisper-small"
# model = WhisperModel(MODEL_PATH, device="cpu", compute_type="int8")  # change to cuda+float16 if GPU
#
# # -----------------------------
# # 🔹 Audio settings
# # -----------------------------
# SAMPLE_RATE = 16000
# CHUNK_DURATION = 0.5  # seconds
# OVERLAP = 0.25        # overlap for smoother streaming
# BUFFER_DURATION = 2.0  # rolling window
#
# audio_q = queue.Queue()
# stop_flag = False
#
# print("🎙️ Faster-Whisper streaming started... (Ctrl+C to stop)")
# print("--------------------------------------------------------")
#
# # -----------------------------
# # 🔹 Audio callback
# # -----------------------------
# def audio_callback(indata, frames, time_, status):
#     if status:
#         print(status)
#     audio_q.put(indata.copy())
#
# # -----------------------------
# # 🔹 Streaming transcriber
# # -----------------------------
# def transcribe_stream():
#     buffer = np.zeros(int(SAMPLE_RATE * BUFFER_DURATION), dtype=np.int16)
#     last_text = ""
#     last_time = 0
#
#     while not stop_flag:
#         try:
#             chunk = audio_q.get(timeout=0.5)
#             chunk_len = len(chunk)
#
#             # shift buffer (rolling window)
#             buffer = np.roll(buffer, -chunk_len)
#             buffer[-chunk_len:] = chunk.reshape(-1)
#
#             # every 0.5s, transcribe ~2s buffer
#             if time.time() - last_time > CHUNK_DURATION:
#                 last_time = time.time()
#
#                 # convert to float32 for Whisper
#                 float_audio = buffer.astype(np.float32) / 32768.0
#
#                 # 🔥 transcribe directly from numpy (no temp files)
#                 segments, _ = model.transcribe(float_audio, beam_size=1, language="en")
#
#                 text = " ".join([s.text for s in segments]).strip()
#
#                 # only print new text (to look continuous)
#                 if text and text != last_text:
#                     new_part = text.replace(last_text, "").strip()
#                     if new_part:
#                         print("🗣️", new_part)
#                     last_text = text
#         except queue.Empty:
#             continue
#
# # -----------------------------
# # 🔹 Start stream
# # -----------------------------
# threading.Thread(target=transcribe_stream, daemon=True).start()
#
# try:
#     with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='int16', callback=audio_callback):
#         while True:
#             sd.sleep(100)
# except KeyboardInterrupt:
#     stop_flag = True
#     print("\n✅ Real-time transcription stopped.")


