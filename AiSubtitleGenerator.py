import whisper
import moviepy.editor as mp
import argparse
import tempfile
import os
import torch
import time
import json

language_file_path = "language-codes.json"

def parse_arguments():
    parser = argparse.ArgumentParser(description="Subtitle Generator.")

    # Define command-line arguments
    parser.add_argument("--input", type=str, required=True, help="Path to the input .avi file")
    parser.add_argument("--output", type=str, required=True, default="output.srt", help="Path to the output subtitle file")
    parser.add_argument("--model", type=str, required=True, default="small",
                        help="Whisper model size (tiny, base, small, medium, large)")
    parser.add_argument("--device", type=str, default="gpu",
                        help="devices (gpu, cpu)")
    parser.add_argument("--language", type=str, help="Language of audio track")
    parser.add_argument("--keepaudio", type=bool, help="keep audio track")
    parser.add_argument("--audiofile", type=str, help="use this audio track")


    # Parse arguments
    return parser.parse_args()

def load_whisper_model(model_type, device):
    print(f"🔹 Loading Whisper model: {model_type}")
    model = whisper.load_model(model_type).to(device)
    #model.half()
    return model

def extract_audio_from_video(video_path):
    print(f"🎞️ Extracting audio from {video_path}...")
    clip = mp.VideoFileClip(video_path, audio=True)

    # Create a temporary WAV file
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_audio_path = tmp.name
    tmp.close()

    clip.audio.write_audiofile(tmp_audio_path, codec="pcm_s16le")
    clip.close()
    print(f"tmp = {tmp.name}. tmp_audio_path = {tmp_audio_path}")
    audio = whisper.load_audio(tmp_audio_path)
    return audio, tmp_audio_path

def write_srt(result, file):
    print(f"🖋️ writing srt to {file}...")
    """Write SRT subtitles from a Whisper transcription result."""
    for i, segment in enumerate(result["segments"], start=1):
        start = segment["start"]
        end = segment["end"]
        text = segment["text"].strip()

        # Convert seconds to SRT timestamp format (HH:MM:SS,mmm)
        def to_srt_time(t):
            hours, remainder = divmod(int(t), 3600)
            minutes, seconds = divmod(remainder, 60)
            milliseconds = int((t - int(t)) * 1000)
            return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"

        file.write(f"{i}\n{to_srt_time(start)} --> {to_srt_time(end)}\n{text}\n\n")
    file.flush()
    file.close()

def device_configuration(_device):
    device = "cuda"
    if _device == "gpu":
        print("🔥 CUDA available?", torch.cuda.is_available())
        print("Torch version:", torch.__version__)
        print("Torch version CUDA: ", torch.version.cuda)
        print("Device name:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU only")
        device = "cuda" if torch.cuda.is_available() else "cpu"
    else:
        device = "cpu"
    return device

def get_time_message(case, _ini_time, _end_time):
    return "Time for {}: {:.6f} seconds\n".format(case, (_end_time - _ini_time))

def open_stats_file(_input, _output):
    return open("stats_" + _output, "w", encoding="utf-8")

def output_message(_file, message):
    print(message)
    _file.write(message)

def check_language(_lang):
    with open(language_file_path, 'r') as file:
        data = json.load(file)
        if data[_lang.lower()] is None:
            raise Exception(f"{_lang} language code iso-639-1 is invalid")

def extract_subtitles_from_video(_input, _output, _model, _device, _lang, _keep_audio, _audiofile):
    stats_file = open_stats_file(_input, _output)
    try:
        check_language(_lang)

        device = device_configuration(_device)
        output_message(stats_file, "Running on device: " + device + "\n")

        ini_time = time.time()
        model = load_whisper_model(_model, device)
        output_message(stats_file, get_time_message("loading whisper", ini_time, time.time()))
        output_message(stats_file, "Running on device: " + device + "\n")

        if _audiofile:
            output_message(stats_file, get_time_message("Using an audio file no extraction", 0, 0))
            audio_byte = whisper.load_audio(_audiofile)
            audio_path = _audiofile
        else:    
            ini_time = time.time()
            audio_byte, audio_path = extract_audio_from_video(_input)
            output_message(stats_file, get_time_message("extracting audio from video", ini_time, time.time()))

        output_message(stats_file, "🧠 Transcribing audio with Whisper (auto language detection)...\n")
        ini_time = time.time()
        result = model.transcribe(audio_byte, word_timestamps=True, language=_lang, verbose=True)
        output_message(stats_file, get_time_message("transcribing audio", ini_time, time.time()))

        language = result.get("language", "unknown")
        output_message(stats_file, f"🌍 Detected language: {language.capitalize()}\n")

        output_message(stats_file, f"💾 Writing subtitles to {_output}\n")
        with open(_output, "w", encoding="utf-8") as f:
            ini_time = time.time()
            write_srt(result, f)
            output_message(stats_file, get_time_message("writing srt file", ini_time, time.time()))

        # Clean up temporary audio file
        if not _keep_audio:
            os.remove(audio_path)
            output_message(stats_file, "Audio track deleted.\n")
        else:
            output_message(stats_file, "Audio track kept at {}\n".format(audio_path))
        output_message(stats_file, "✅ Done! Subtitles generated successfully.\n")
    finally:
        stats_file.flush()
        stats_file.close()

def main():
    args = parse_arguments()
    extract_subtitles_from_video(args.input, args.output, args.model, args.device, args.language, args.keepaudio, args.audiofile)


if __name__ == "__main__":
    main()