import whisperx
import torch

def transcribe_word_level(video_path):
    device = "cuda" if torch.cuda.is_available() else "cpu"

    model = whisperx.load_model(
        "base",
        device=device,
        compute_type="float16" if device == "cuda" else "int8"
    )

    audio = whisperx.load_audio(video_path)
    result = model.transcribe(audio)

    align_model, metadata = whisperx.load_align_model(
        language_code=result["language"],
        device=device
    )

    aligned = whisperx.align(
        result["segments"],
        align_model,
        metadata,
        audio,
        device
    )

    return aligned["segments"]
