import google.generativeai as genai
import re

def find_highlights(transcript, api_key):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-pro")

    prompt = f"""
    Dari transkrip video berikut, pilih 3 bagian paling menarik
    untuk dijadikan video pendek.

    Berikan output dalam format:
    start_time,end_time
    (dalam detik)

    Contoh:
    30,60
    120,150

    Transkrip:
    {transcript}
    """

    response = model.generate_content(prompt)
    text = response.text

    highlights = []
    for line in text.splitlines():
        match = re.search(r"(\d+)\s*,\s*(\d+)", line)
        if match:
            start, end = match.groups()
            highlights.append((int(start), int(end)))

    return highlights
