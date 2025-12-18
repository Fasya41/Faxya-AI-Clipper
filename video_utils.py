import subprocess
import os

def cut_video(input_video, start, end, output):
    duration = end - start
    subprocess.run([
        "ffmpeg", "-y",
        "-i", input_video,
        "-ss", str(start),
        "-t", str(duration),
        "-c", "copy",
        output
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def ensure_temp():
    if not os.path.exists("temp"):
        os.makedirs("temp")
        
def burn_subtitle(video_path, srt_path, output_path):
    subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf", f"subtitles={srt_path}",
        output_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def burn_ass_subtitle(video_path, ass_path, output_path):
    subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf", f"ass={ass_path}",
        "-c:a", "copy",
        output_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def extract_keywords(text, api_key):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-pro")

    prompt = f"""
    Dari teks berikut, pilih maksimal 5 kata atau frasa
    yang paling penting dan emosional.
    Jawab dalam bentuk daftar dipisahkan koma saja.

    Teks:
    {text}
    """

    response = model.generate_content(prompt)
    keywords = response.text.lower().split(",")

    return [k.strip() for k in keywords if k.strip()]

def convert_to_vertical(input_video, output_video):
    """
    Convert video to 9:16 (1080x1920) with center crop
    """
    cmd = [
        "ffmpeg", "-y",
        "-i", input_video,
        "-vf",
        "scale=1080:-1,crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2",
        "-c:a", "copy",
        output_video
    ]

    subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )


def convert_to_vertical_face(video_path, face_x, output_path):
    """
    Crop 9:16 mengikuti posisi wajah
    """
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf",
        f"scale=1080:-1,crop=1080:1920:{max(face_x-540,0)}:(in_h-1920)/2",
        "-c:a", "copy",
        output_path
    ]

    subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

def convert_to_vertical_smooth(video_path, face_positions, output_path, fps=30):
    """
    face_positions: list posisi wajah per frame
    """
    import tempfile

    # Buat file crop expression
    expr_file = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")

    for i, x in enumerate(face_positions):
        if x is None:
            expr_file.write(b"0\n")
        else:
            crop_x = max(x - 540, 0)
            expr_file.write(f"{crop_x}\n".encode())

    expr_file.close()

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf",
        f"scale=1080:-1,crop=1080:1920:x='clip(file({expr_file.name})[n],0,in_w-1080)':y=(in_h-1920)/2",
        "-c:a", "copy",
        output_path
    ]

    subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

def convert_to_vertical_auto_zoom(
    video_path,
    face_positions,
    zoom_factors,
    output_path,
    fps=30
):
    import tempfile, subprocess

    pos_file = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
    zoom_file = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")

    for x in face_positions:
        pos_file.write(f"{x if x else 540}\n".encode())
    for z in zoom_factors:
        zoom_file.write(f"{z}\n".encode())

    pos_file.close()
    zoom_file.close()

    vf = (
        "scale=iw*file({zoom})[n]:ih*file({zoom})[n],"
        "crop=1080:1920:"
        "x='clip(file({pos})[n]*file({zoom})[n]-540,0,in_w-1080)':"
        "y=(in_h-1920)/2"
    ).format(pos=pos_file.name, zoom=zoom_file.name)

    subprocess.run(
        ["ffmpeg", "-y", "-i", video_path, "-vf", vf, "-c:a", "copy", output_path],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )


