def seconds_to_ass_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02}:{s:05.2f}"

def generate_ass(segments, keywords, output_path):
    header = """[Script Info]
Title: TikTok Highlight Subtitle
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginV
Style: Default,Arial,76,&H00FFFFFF,&H00000000,&H64000000,1,3,3,0,2,180

[Events]
Format: Layer, Start, End, Style, Text
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header)

        for seg in segments:
            start = seconds_to_ass_time(seg["start"])
            end = seconds_to_ass_time(seg["end"])
            text = seg["text"].replace("\n", " ")

            text = highlight_text(text, keywords)

            f.write(f"Dialogue: 0,{start},{end},Default,{text}\n")


def highlight_text(text, keywords):
    for word in keywords:
        if word.lower() in text.lower():
            text = text.replace(
                word,
                r"{\c&H00FFFF&\b1}" + word + r"{\r}"
            )
    return text

def generate_word_by_word_ass(segments, output_path):
    header = """[Script Info]
Title: TikTok Word Highlight
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginV
Style: Default,Arial,80,&H00FFFFFF,&H00000000,&H64000000,1,3,3,0,2,180

[Events]
Format: Layer, Start, End, Style, Text
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header)

        for seg in segments:
            start_time = seg["start"]
            end_time = seg["end"]
            words = seg["text"].strip().split()

            if not words:
                continue

            duration = (end_time - start_time) / len(words)

            for i, word in enumerate(words):
                w_start = start_time + i * duration
                w_end = w_start + duration

                start = seconds_to_ass_time(w_start)
                end = seconds_to_ass_time(w_end)

                text = r"{\c&H00FFFF&\b1}" + word + r"{\r}"

                f.write(f"Dialogue: 0,{start},{end},Default,{text}\n")


def generate_ass_word_level_whisperx(segments, output_path):
    header = """[Script Info]
Title: TikTok WhisperX Subtitle
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginV
Style: Default,Arial,82,&H00FFFFFF,&H00000000,&H64000000,1,3,3,0,2,200

[Events]
Format: Layer, Start, End, Style, Text
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header)

        for seg in segments:
            if "words" not in seg:
                continue

            for w in seg["words"]:
                start = seconds_to_ass_time(w["start"])
                end = seconds_to_ass_time(w["end"])

                text = r"{\c&H00FFFF&\b1}" + w["word"] + r"{\r}"
                f.write(f"Dialogue: 0,{start},{end},Default,{text}\n")
