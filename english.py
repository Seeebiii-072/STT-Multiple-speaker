# singlle speaker wala
# import sounddevice as sd
# import numpy as np
# import queue
# import sys
# from transformers import WhisperProcessor, WhisperForConditionalGeneration
#
# # Model load kar rahe hain
# print("🔄 Loading model Abdul145/whisper-medium-urdu-custom ...")
# processor = WhisperProcessor.from_pretrained("Abdul145/whisper-medium-urdu-custom")
# model = WhisperForConditionalGeneration.from_pretrained("Abdul145/whisper-medium-urdu-custom")
# model.to("cpu")
# print("✅ Model loaded successfully!\n")
#
# # Audio config
# SAMPLE_RATE = 16000
# BLOCK_DURATION = 5  # seconds
# q = queue.Queue()
#
# def callback(indata, frames, time, status):
#     if status:
#         print(status, file=sys.stderr)
#     q.put(indata.copy())
#
# # Start mic stream
# with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, callback=callback):
#     print("🎙️ Start speaking... (Press Ctrl+C to stop)\n")
#     try:
#         while True:
#             audio_block = q.get()
#             audio_block = np.squeeze(audio_block)
#
#             # Convert to torch tensor
#             input_features = processor(audio_block, sampling_rate=SAMPLE_RATE, return_tensors="pt").input_features
#
#             # Generate transcription
#             predicted_ids = model.generate(input_features)
#             transcription = processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
#
#             # Print real-time text
#             print("🗣️", transcription)
#
#     except KeyboardInterrupt:
#         print("\n🛑 Stopped by user.")

# manual selesct option
# import queue
# import sounddevice as sd
# import json
# from vosk import Model, KaldiRecognizer
# import threading
#
# VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"
#
# print("🔄 Loading Vosk model...")
# vosk_model = Model(VOSK_MODEL_PATH)
# print("✅ Vosk model loaded!")
#
# sample_rate = 16000
# q = queue.Queue()
#
#
# class ConversationManager:
#     def __init__(self):
#         self.speaker1_text = []
#         self.speaker2_text = []
#         self.current_speaker = 1
#
#     def switch_speaker(self):
#         """Switch to the other speaker"""
#         self.current_speaker = 3 - self.current_speaker
#         print(f"\n🔄 Now speaking: Speaker {self.current_speaker}")
#         return self.current_speaker
#
#     def add_text(self, text):
#         """Add text to current speaker"""
#         if text.strip():
#             if self.current_speaker == 1:
#                 self.speaker1_text.append(text)
#             else:
#                 self.speaker2_text.append(text)
#             return True
#         return False
#
#     def display_conversation(self):
#         """Display the entire conversation"""
#         print("\n" + "=" * 50)
#         print("💬 CONVERSATION SUMMARY:")
#         print("=" * 50)
#
#         # Combine and interleave messages
#         max_len = max(len(self.speaker1_text), len(self.speaker2_text))
#
#         for i in range(max_len):
#             if i < len(self.speaker1_text):
#                 print(f"🗣️ Speaker 1: {self.speaker1_text[i].capitalize()}")
#             if i < len(self.speaker2_text):
#                 print(f"🗣️ Speaker 2: {self.speaker2_text[i].capitalize()}")
#         print("=" * 50)
#
#
# def callback(indata, frames, time, status):
#     if status:
#         print(status)
#     q.put(bytes(indata))
#
#
# def keyboard_controller(conversation_manager):
#     """Handle keyboard input for speaker switching"""
#     print("\n💡 Controls:")
#     print("   - Press '1' for Speaker 1")
#     print("   - Press '2' for Speaker 2")
#     print("   - Press 'p' to print conversation")
#     print("   - Press 'q' to quit")
#
#     while True:
#         try:
#             key = input("\nSelect speaker (1/2/p/q): ").strip().lower()
#
#             if key == '1':
#                 conversation_manager.current_speaker = 1
#                 print("🗣️ Now: Speaker 1")
#             elif key == '2':
#                 conversation_manager.current_speaker = 2
#                 print("🗣️ Now: Speaker 2")
#             elif key == 'p':
#                 conversation_manager.display_conversation()
#             elif key == 'q':
#                 break
#
#         except KeyboardInterrupt:
#             break
#
#
# print("🎙️ Start speaking...")
#
# # Initialize conversation manager
# conv_manager = ConversationManager()
#
# # Start keyboard controller in separate thread
# keyboard_thread = threading.Thread(target=keyboard_controller, args=(conv_manager,), daemon=True)
# keyboard_thread.start()
#
# with sd.RawInputStream(samplerate=sample_rate, blocksize=8000, dtype='int16',
#                        channels=1, callback=callback):
#     rec = KaldiRecognizer(vosk_model, sample_rate)
#
#     try:
#         while True:
#             data = q.get()
#
#             if rec.AcceptWaveform(data):
#                 result = json.loads(rec.Result())
#                 text = result.get("text", "").strip()
#                 if text:
#                     if conv_manager.add_text(text):
#                         print(f"🗣️ Speaker {conv_manager.current_speaker}: {text.capitalize()}")
#             else:
#                 partial = json.loads(rec.PartialResult())
#                 partial_text = partial.get("partial", "").strip()
#                 if partial_text:
#                     print(f"⏳ Speaker {conv_manager.current_speaker}: {partial_text}", end='\r')
#
#     except KeyboardInterrupt:
#         print("\n\n✅ Transcription stopped.")
#         conv_manager.display_conversation()

# 2 speaker wala
# import queue
# import sounddevice as sd
# import json
# from vosk import Model, KaldiRecognizer
# import time
# import numpy as np
#
# VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"
#
# print("🔄 Loading Vosk model...")
# vosk_model = Model(VOSK_MODEL_PATH)
# print("✅ Vosk model loaded!")
#
# sample_rate = 16000
# q = queue.Queue()
#
#
# class FinalSpeakerDetector:
#     def __init__(self):
#         self.current_speaker = 1
#         self.conversation = []
#         self.last_speech_time = None
#         self.current_speaker_active = False
#         self.silence_threshold = 3.0  # 3 seconds silence before considering switch
#
#     def process_speech(self, audio_data, text):
#         """Process speech and manage speaker changes"""
#         if not text.strip():
#             return
#
#         current_time = time.time()
#
#         # If no speech was happening, this is new speech
#         if not self.current_speaker_active:
#             self.current_speaker_active = True
#             self.last_speech_time = current_time
#             print(f"\n🎤 Speaker {self.current_speaker} started speaking...")
#
#         # Add to conversation
#         self.conversation.append({
#             'speaker': f"Speaker {self.current_speaker}",
#             'text': text,
#             'time': current_time
#         })
#
#         print(f"🗣️ Speaker {self.current_speaker}: {text.capitalize()}")
#
#         # Check if this seems like the end of a turn
#         if self._is_turn_ending(text):
#             self._end_speaker_turn()
#
#     def _is_turn_ending(self, text):
#         """Check if the text indicates the speaker is finishing their turn"""
#         text_lower = text.lower().strip()
#
#         # Questions usually indicate turn end
#         if any(text_lower.endswith(marker) for marker in ['?', '...', 'right', 'okay', 'ok']):
#             return True
#
#         # Question words
#         question_words = ['what', 'how', 'when', 'where', 'why', 'who', 'which']
#         if any(text_lower.startswith(word) for word in question_words):
#             return True
#
#         # Short responses might be complete turns
#         words = text_lower.split()
#         if len(words) <= 4:
#             short_responses = ['yes', 'no', 'sure', 'fine', 'good', 'thanks', 'thank you']
#             if any(response in text_lower for response in short_responses):
#                 return True
#
#         return False
#
#     def _end_speaker_turn(self):
#         """Mark the end of current speaker's turn"""
#         self.current_speaker_active = False
#         self.last_speech_time = time.time()
#
#         # Switch speaker for next speech
#         self.current_speaker = 3 - self.current_speaker
#         print(f"🔄 Next speaker will be: Speaker {self.current_speaker}")
#
#     def check_silence(self):
#         """Check if silence should end current speaker's turn"""
#         if self.current_speaker_active and self.last_speech_time:
#             current_time = time.time()
#             silence_duration = current_time - self.last_speech_time
#
#             if silence_duration > self.silence_threshold:
#                 print(f"⏸️  Speaker {self.current_speaker} finished speaking (silence)")
#                 self._end_speaker_turn()
#                 return True
#         return False
#
#     def show_conversation(self):
#         """Display final conversation"""
#         print("\n" + "=" * 60)
#         print("💬 FINAL CONVERSATION")
#         print("=" * 60)
#
#         for entry in self.conversation:
#             print(f"{entry['speaker']}: {entry['text'].capitalize()}")
#         print("=" * 60)
#
#
# def callback(indata, frames, time, status):
#     if status:
#         print(status)
#     q.put(bytes(indata))
#
#
# print("🎙️ Start conversation... (Ctrl+C to stop)")
# print("💡 SMART DETECTION: Speaker change only when someone actually speaks!")
# print("   - No automatic switching during silence")
# print("   - Natural conversation flow")
#
# detector = FinalSpeakerDetector()
#
# with sd.RawInputStream(samplerate=sample_rate, blocksize=8000, dtype='int16',
#                        channels=1, callback=callback):
#     rec = KaldiRecognizer(vosk_model, sample_rate)
#
#     # Audio analysis variables
#     audio_buffer = b""
#     last_energy = 0
#     speech_active = False
#
#     try:
#         while True:
#             data = q.get()
#             audio_buffer += data
#
#             # Check silence periodically (but don't switch during speech)
#             detector.check_silence()
#
#             # Simple energy calculation for speech detection
#             audio_array = np.frombuffer(data, dtype=np.int16)
#             current_energy = np.sqrt(np.mean(audio_array ** 2)) if len(audio_array) > 0 else 0
#
#             if rec.AcceptWaveform(data):
#                 result = json.loads(rec.Result())
#                 text = result.get("text", "").strip()
#
#                 if text:
#                     # Only process if there's actual speech content
#                     detector.process_speech(audio_buffer, text)
#                     audio_buffer = b""  # Reset buffer
#
#             else:
#                 partial = json.loads(rec.PartialResult())
#                 partial_text = partial.get("partial", "").strip()
#                 if partial_text:
#                     print(f"💭 Speaker {detector.current_speaker}: {partial_text}", end='\r')
#
#             # Limit buffer size
#             if len(audio_buffer) > sample_rate * 2 * 5:  # 5 seconds max
#                 audio_buffer = audio_buffer[-sample_rate * 2 * 2:]  # Keep last 2 seconds
#
#     except KeyboardInterrupt:
#         print("\n\n✅ Conversation ended!")
#         detector.show_conversation()


# testing
# import queue
# import sounddevice as sd
# import json
# from vosk import Model, KaldiRecognizer
# import time
# import numpy as np
# from collections import deque
#
# VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"
#
# print("🔄 Loading Vosk model...")
# vosk_model = Model(VOSK_MODEL_PATH)
# print("✅ Vosk model loaded!")
#
# sample_rate = 16000
# q = queue.Queue()
#
#
# class VoiceFeatureDetector:
#     def __init__(self):
#         self.speaker_profiles = {}
#         self.current_speaker = 1
#         self.last_switch_time = time.time()
#         self.min_switch_interval = 2.0
#         self.speech_history = deque(maxlen=10)
#
#     def extract_voice_features(self, audio_data):
#         """Extract basic voice features from audio"""
#         audio_array = np.frombuffer(audio_data, dtype=np.int16)
#         if len(audio_array) == 0:
#             return None
#
#         # Basic features
#         features = {
#             'energy': np.sqrt(np.mean(audio_array ** 2)),
#             'pitch_variance': np.var(audio_array),
#             'zero_crossing_rate': np.mean(np.abs(np.diff(np.signbit(audio_array)))),
#             'duration': len(audio_array) / sample_rate
#         }
#         return features
#
#     def detect_speaker_change(self, audio_data, current_text):
#         """Detect if speaker has changed based on voice patterns and context"""
#         current_time = time.time()
#
#         # Don't switch too frequently
#         if current_time - self.last_switch_time < self.min_switch_interval:
#             return False
#
#         features = self.extract_voice_features(audio_data)
#         if not features or features['energy'] < 50:
#             return False
#
#         # Check for natural conversation patterns
#         if self.is_conversation_turn(current_text):
#             self.last_switch_time = current_time
#             return True
#
#         return False
#
#     def is_conversation_turn(self, text):
#         """Detect natural conversation turn-taking patterns"""
#         if not text.strip():
#             return False
#
#         text_lower = text.lower()
#
#         # Questions usually indicate speaker change
#         question_indicators = ['what', 'how', 'when', 'where', 'why', 'who', '?',
#                                'tell me', 'can you', 'could you', 'would you']
#
#         # Greetings and responses
#         greetings = ['hello', 'hi', 'hey']
#         responses = ['okay', 'yes', 'no', 'good', 'fine', 'thank you', 'thanks']
#
#         # If current text is a question, likely next speaker will answer
#         if any(indicator in text_lower for indicator in question_indicators):
#             return True
#
#         # If text is short response, might be conversation turn
#         words = text_lower.split()
#         if len(words) <= 4 and any(word in text_lower for word in responses):
#             return True
#
#         # Check for greeting patterns
#         if any(greet in text_lower for greet in greetings):
#             return True
#
#         return False
#
#     def switch_speaker(self):
#         """Switch to the other speaker"""
#         self.current_speaker = 3 - self.current_speaker
#         return self.current_speaker
#
#
# def callback(indata, frames, time, status):
#     if status:
#         print(status)
#     q.put(bytes(indata))
#
#
# print("🎙️ Start speaking... (Ctrl+C to stop)")
# print("💡 Smart conversation detection enabled!")
# print("   - Automatic speaker change based on conversation patterns")
#
# # Initialize detector
# voice_detector = VoiceFeatureDetector()
# conversation_history = []
#
# with sd.RawInputStream(samplerate=sample_rate, blocksize=8000, dtype='int16',
#                        channels=1, callback=callback):
#     rec = KaldiRecognizer(vosk_model, sample_rate)
#
#     # Buffer for audio analysis
#     audio_buffer = b""
#     last_text = ""
#
#     try:
#         while True:
#             data = q.get()
#             audio_buffer += data
#
#             if rec.AcceptWaveform(data):
#                 result = json.loads(rec.Result())
#                 text = result.get("text", "").strip()
#
#                 if text and text != last_text:
#                     # Check for speaker change before processing new text
#                     if voice_detector.detect_speaker_change(audio_buffer, text):
#                         new_speaker = voice_detector.switch_speaker()
#                         print(f"\n🔄 Speaker changed to: Speaker {new_speaker}")
#
#                     # Display the text
#                     print(f"🗣️ Speaker {voice_detector.current_speaker}: {text.capitalize()}")
#
#                     # Store in history
#                     conversation_history.append({
#                         'speaker': f"Speaker {voice_detector.current_speaker}",
#                         'text': text,
#                         'timestamp': time.strftime("%H:%M:%S")
#                     })
#
#                     last_text = text
#                     audio_buffer = b""  # Reset buffer after processing
#
#             else:
#                 partial = json.loads(rec.PartialResult())
#                 partial_text = partial.get("partial", "").strip()
#                 if partial_text:
#                     print(f"⏳ Speaker {voice_detector.current_speaker}: {partial_text}", end='\r')
#
#             # Limit buffer size
#             if len(audio_buffer) > sample_rate * 2 * 10:  # 10 seconds max
#                 audio_buffer = audio_buffer[-sample_rate * 2 * 5:]  # Keep last 5 seconds
#
#     except KeyboardInterrupt:
#         print("\n\n✅ Transcription stopped.")
#         print("\n📝 Conversation History:")
#         print("=" * 60)
#         for i, entry in enumerate(conversation_history, 1):
#             print(f"{i}. {entry['speaker']}: {entry['text'].capitalize()}")
#         print("=" * 60)


import queue
import sounddevice as sd
import json
from vosk import Model, KaldiRecognizer
import time
import numpy as np
from collections import defaultdict, deque

VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"

print("🔄 Loading Vosk model...")
vosk_model = Model(VOSK_MODEL_PATH)
print("✅ Vosk model loaded!")

sample_rate = 16000
q = queue.Queue()


class SmartSpeakerDetector:
    def __init__(self, max_speakers=5):
        self.max_speakers = max_speakers
        self.speakers = {}
        self.current_speaker_id = None
        self.conversation = []
        self.last_speech_time = None
        self.silence_threshold = 3.0
        self.speaker_counter = 0

        # Smart tracking
        self.recent_speakers = deque(maxlen=10)
        self.speaker_patterns = defaultdict(list)
        self.conversation_context = []

        # Voice activity detection
        self.audio_energy_threshold = 100
        self.last_energy = 0

    def extract_simple_features(self, audio_data):
        """Simple audio features for basic voice comparison"""
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        if len(audio_array) == 0:
            return None

        return {
            'mean_amplitude': np.mean(np.abs(audio_array)),
            'max_amplitude': np.max(audio_array),
            'duration': len(audio_array) / sample_rate
        }

    def should_switch_speaker(self, current_text, audio_features=None):
        """Determine if speaker should switch based on context"""
        current_time = time.time()

        # Case 1: First speaker ever
        if not self.conversation:
            return True, 1

        # Case 2: Very recent speech - likely same speaker continuing
        if (self.last_speech_time and
                (current_time - self.last_speech_time) < 2.0):
            return False, self.current_speaker_id

        # Case 3: Moderate silence (2-8 seconds) - check context
        if (self.last_speech_time and
                2.0 <= (current_time - self.last_speech_time) <= 8.0):

            # If last utterance was a question, likely different speaker
            last_entry = self.conversation[-1]
            last_text = last_entry['text'].lower()

            question_indicators = ['?', 'what', 'how', 'when', 'where', 'why', 'who']
            if any(indicator in last_text for indicator in question_indicators):
                return True, self._get_next_speaker_id()

            # If current text seems like response to last, different speaker
            current_lower = current_text.lower()
            response_indicators = ['yes', 'no', 'okay', 'sure', 'maybe', 'probably', 'i think']
            if any(response in current_lower for response in response_indicators):
                return True, self._get_next_speaker_id()

            # Otherwise, likely same speaker after pause
            return False, self.current_speaker_id

        # Case 4: Long silence (>8 seconds) - likely new speaker or same after long break
        if self.last_speech_time and (current_time - self.last_speech_time) > 8.0:
            # If we have multiple speakers, alternate
            if len(set(self.recent_speakers)) >= 2:
                return True, self._get_next_speaker_id()
            # If only one speaker so far, continue with same
            return False, self.current_speaker_id

        return True, self._get_next_speaker_id()

    def _get_next_speaker_id(self):
        """Get the next appropriate speaker ID"""
        # If we have recent speakers, alternate
        if self.recent_speakers:
            recent_unique = list(set(self.recent_speakers))
            if len(recent_unique) >= 2:
                # Alternate between last two speakers
                return recent_unique[0] if self.current_speaker_id == recent_unique[1] else recent_unique[1]

        # Create new speaker if under limit
        if len(self.speakers) < self.max_speakers:
            self.speaker_counter += 1
            return self.speaker_counter
        else:
            # Reuse least recent speaker
            return min(self.speakers.keys())

    def process_speech(self, audio_data, text):
        """Process speech with intelligent speaker management"""
        if not text.strip() or len(text.strip().split()) < 1:
            return

        current_time = time.time()

        # Determine if we should switch speaker
        should_switch, speaker_id = self.should_switch_speaker(text, audio_data)

        if should_switch and speaker_id != self.current_speaker_id:
            print(f"🔄 Switching to Speaker {speaker_id}")

        # Update speaker information
        if speaker_id not in self.speakers:
            self.speakers[speaker_id] = {
                'text': [],
                'last_active': current_time,
                'first_seen': current_time,
                'utterance_count': 0
            }
            print(f"🎤 NEW Speaker {speaker_id} identified!")

        self.speakers[speaker_id]['text'].append(text)
        self.speakers[speaker_id]['last_active'] = current_time
        self.speakers[speaker_id]['utterance_count'] += 1

        # Add to conversation
        self.conversation.append({
            'speaker_id': speaker_id,
            'speaker': f"Speaker {speaker_id}",
            'text': text,
            'time': current_time,
            'silence_gap': current_time - self.last_speech_time if self.last_speech_time else 0
        })

        print(f"🗣️ Speaker {speaker_id}: {text.capitalize()}")
        if self.last_speech_time:
            gap = current_time - self.last_speech_time
            print(f"   ⏱️  Silence gap: {gap:.1f}s")

        # Update tracking
        self.current_speaker_id = speaker_id
        self.last_speech_time = current_time
        self.recent_speakers.append(speaker_id)

        # Analyze turn pattern
        self._analyze_conversation_flow(text, speaker_id)

    def _analyze_conversation_flow(self, current_text, current_speaker):
        """Analyze conversation flow for better speaker prediction"""
        if len(self.conversation) < 2:
            return

        last_entry = self.conversation[-2]  # Previous entry
        last_speaker = last_entry['speaker_id']
        last_text = last_entry['text'].lower()

        # Store patterns
        self.speaker_patterns[(last_speaker, current_speaker)].append({
            'last_text': last_text,
            'current_text': current_text.lower(),
            'gap': self.conversation[-1]['silence_gap']
        })

    def check_silence(self):
        """Monitor silence but don't automatically switch speakers"""
        if self.last_speech_time:
            current_time = time.time()
            silence_duration = current_time - self.last_speech_time

            if silence_duration > self.silence_threshold:
                # Only show message, don't switch speaker
                if silence_duration % 5 < 0.1:  # Show every 5 seconds
                    print(f"🔇 {silence_duration:.1f}s silence - waiting for speech...")
                return True
        return False

    def show_conversation(self):
        """Display conversation with detailed analysis"""
        print("\n" + "=" * 70)
        print("💬 INTELLIGENT CONVERSATION ANALYSIS")
        print("=" + "=" * 69)

        speaker_stats = {}
        total_utterances = len(self.conversation)

        print("\n📝 CONVERSATION FLOW:")
        print("-" * 70)

        for i, entry in enumerate(self.conversation):
            speaker_id = entry['speaker_id']
            if speaker_id not in speaker_stats:
                speaker_stats[speaker_id] = 0
            speaker_stats[speaker_id] += 1

            gap_info = f" [Gap: {entry['silence_gap']:.1f}s]" if entry['silence_gap'] > 0 else ""
            timestamp = time.strftime("%H:%M:%S", time.localtime(entry['time']))

            print(f"[{timestamp}] {entry['speaker']}: {entry['text'].capitalize()}{gap_info}")

            # Show speaker change info
            if i > 0 and self.conversation[i - 1]['speaker_id'] != speaker_id:
                print(f"       🔄 Speaker change detected")

        print("-" * 70)
        print("\n📊 SPEAKER ANALYSIS:")
        print("-" * 70)
        for speaker_id, stats in sorted(self.speakers.items()):
            count = stats['utterance_count']
            percentage = (count / total_utterances) * 100
            duration = (stats['last_active'] - stats['first_seen']) / 60
            print(f"👤 Speaker {speaker_id}: {count} utterances ({percentage:.1f}%) - Active for {duration:.1f}min")

        print(f"\n🎯 Total Speakers: {len(speaker_stats)}")
        print(f"🎯 Total Utterances: {total_utterances}")
        print("=" * 70)


def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))


print("🎙️ Starting SMART Speaker Detection... (Ctrl+C to stop)")
print("💡 INTELLIGENT FEATURES:")
print("   ✅ Same speaker after silence recognition")
print("   ✅ Context-aware speaker switching")
print("   ✅ Conversation flow analysis")
print("   ✅ Natural dialogue patterns")

detector = SmartSpeakerDetector(max_speakers=5)

with sd.RawInputStream(samplerate=sample_rate, blocksize=8000, dtype='int16',
                       channels=1, callback=callback):
    rec = KaldiRecognizer(vosk_model, sample_rate)

    try:
        while True:
            data = q.get()

            # Monitor silence
            detector.check_silence()

            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                text = result.get("text", "").strip()

                if text:
                    detector.process_speech(b"", text)

            else:
                partial = json.loads(rec.PartialResult())
                partial_text = partial.get("partial", "").strip()
                if partial_text and detector.current_speaker_id:
                    print(f"💭 Speaker {detector.current_speaker_id}: {partial_text}", end='\r')

    except KeyboardInterrupt:
        print("\n\n✅ Conversation ended!")
        detector.show_conversation()