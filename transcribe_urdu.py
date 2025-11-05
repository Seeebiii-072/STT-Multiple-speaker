#!/usr/bin/env python3
"""
transcribe_urdu.py
- Automatically downloads Abdul145/whisper-medium-urdu-custom from Hugging Face
- Batch transcribes WAV files in a folder
- Provides a simple real-time mic mode (records short chunks and transcribes)
- Optional WER computation if reference .txt files exist (same basename)

Usage:
  python transcribe_urdu.py --mode batch --audio_dir ./audio
  python transcribe_urdu.py --mode mic --chunk_seconds 5
  python transcribe_urdu.py --mode batch --audio_dir ./audio --compute_wer
"""

import os
import argparse
import torch
import soundfile as sf
import librosa
import numpy as np
from transformers import AutoProcessor, AutoModelForSpeechSeq2Seq
from tqdm import tqdm
import sounddevice as sd
import queue
import threading
from jiwer import wer

MODEL_ID = "Abdul145/whisper-medium-urdu-custom"

# Utility: load model & processor (auto-downloads)
def load_model(model_id=MODEL_ID, device=None):
    print(f"Loading model {model_id} ... this may take a while the first time (will download weights).")
    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(model_id)
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)
    print(f"Model loaded on {device}.")
    return processor, model, device

# Resample helper
def ensure_16k(audio, sr):
    if sr == 16000:
        return audio
    return librosa.resample(audio, orig_sr=sr, target_sr=16000)

# Transcribe single wav
def transcribe_file(processor, model, device, wav_path):
    audio, sr = sf.read(wav_path, dtype="float32")
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)  # to mono
    audio = ensure_16k(audio, sr)
    inputs = processor(audio, sampling_rate=16000, return_tensors="pt")
    input_values = inputs.input_values.to(device)

    with torch.no_grad():
        generated = model.generate(input_values)
    text = processor.batch_decode(generated, skip_special_tokens=True)[0]
    return text.strip()

# Batch mode: process all wav files in directory
def batch_mode(processor, model, device, audio_dir, compute_wer_flag=False, out_dir=None):
    if out_dir is None:
        out_dir = os.path.join(audio_dir, "transcriptions")
    os.makedirs(out_dir, exist_ok=True)

    wavs = [f for f in os.listdir(audio_dir) if f.lower().endswith(".wav")]
    if not wavs:
        print("No .wav files found in", audio_dir)
        return

    results = {}
    for w in tqdm(wavs, desc="Transcribing"):
        path = os.path.join(audio_dir, w)
        text = transcribe_file(processor, model, device, path)
        results[w] = text
        out_path = os.path.join(out_dir, w.rsplit(".",1)[0] + ".txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    print(f"Saved transcriptions to {out_dir}")

    if compute_wer_flag:
        # expects reference transcripts with same base name and .txt extension inside audio_dir/refs or same dir
        total_wer = []
        for w, hyp in results.items():
            base = w.rsplit(".",1)[0]
            # check for ref in same directory or ./refs
            cand_refs = [
                os.path.join(audio_dir, base + ".ref.txt"),
                os.path.join(audio_dir, base + ".txt"),  # avoid conflict; if this file is ref, skip
                os.path.join(audio_dir, "refs", base + ".txt"),
                os.path.join(audio_dir, base + ".reftrans.txt"),
            ]
            ref = None
            for c in cand_refs:
                if os.path.exists(c):
                    # avoid using the hyp file we just wrote
                    if os.path.abspath(c) == os.path.abspath(os.path.join(out_dir, base + ".txt")):
                        continue
                    with open(c, "r", encoding="utf-8") as rf:
                        ref = rf.read().strip()
                    break
            if ref:
                try:
                    w_score = wer(ref, hyp)
                    total_wer.append(w_score)
                    print(f"WER for {w}: {w_score:.3f}")
                except Exception as e:
                    print("WER error for", w, e)
        if total_wer:
            print(f"Average WER: {np.mean(total_wer):.3f}")

# Mic real-time mode (simple chunking approach)
def mic_mode(processor, model, device, chunk_seconds=5, samplerate=16000, device_id=None):
    q = queue.Queue()

    def callback(indata, frames, time, status):
        if status:
            print("Status:", status)
        q.put(indata.copy())

    def consumer():
        buffer = np.empty((0,), dtype=np.float32)
        while not stop_event.is_set():
            try:
                data = q.get(timeout=1.0)
                data = data.flatten()
                buffer = np.concatenate((buffer, data))
                if len(buffer) >= chunk_seconds * samplerate:
                    chunk = buffer[:chunk_seconds * samplerate]
                    buffer = buffer[chunk_seconds * samplerate:]
                    # ensure mono float32
                    try:
                        chunk16k = librosa.resample(chunk, orig_sr=samplerate, target_sr=16000) if samplerate != 16000 else chunk
                    except Exception:
                        chunk16k = chunk
                    # Transcribe
                    try:
                        inputs = processor(chunk16k, sampling_rate=16000, return_tensors="pt")
                        input_values = inputs.input_values.to(device)
                        with torch.no_grad():
                            generated = model.generate(input_values)
                        text = processor.batch_decode(generated, skip_special_tokens=True)[0].strip()
                        if text:
                            print("[LIVE] ", text)
                    except Exception as e:
                        print("Transcription error:", e)
            except queue.Empty:
                continue

    stop_event = threading.Event()

    try:
        print("Starting microphone stream. Speak into the mic...")
        with sd.InputStream(channels=1, samplerate=samplerate, callback=callback, device=device_id):
            consumer_thread = threading.Thread(target=consumer, daemon=True)
            consumer_thread.start()
            print("Press Ctrl+C to stop.")
            while True:
                pass
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        stop_event.set()

# CLI
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["batch", "mic"], default="batch", help="batch or mic")
    parser.add_argument("--audio_dir", type=str, default="./audio", help="directory with .wav files for batch mode")
    parser.add_argument("--compute_wer", action="store_true", help="compute WER if reference transcripts exist")
    parser.add_argument("--chunk_seconds", type=int, default=5, help="chunk length (seconds) for mic mode")
    parser.add_argument("--samplerate", type=int, default=16000, help="mic samplerate")
    args = parser.parse_args()

    processor, model, device = load_model()
    if args.mode == "batch":
        batch_mode(processor, model, device, args.audio_dir, compute_wer_flag=args.compute_wer)
    elif args.mode == "mic":
        mic_mode(processor, model, device, chunk_seconds=args.chunk_seconds, samplerate=args.samplerate)
    else:
        print("Unknown mode")

if __name__ == "__main__":
    main()
