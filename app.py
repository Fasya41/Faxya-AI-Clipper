import os
import streamlit as st
import whisper

# ===============================
# LOCAL MODULES
# ===============================
from ai_utils import (find_highlights, extract_keywords)
from video_utils import (
    cut_video,
    ensure_temp,
    burn_ass_subtitle,
    convert_to_vertical,
    convert_to_vertical_face,
    convert_to_vertical_smooth,
     convert_to_vertical_auto_zoom

)
from subtitle_utils import (
    generate_srt,
    generate_ass,
    generate_word_by_word_ass
)

from face_tracking_utils import ( detect_face_center, smooth_face_positions, generate_zoom_factors) 


# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="AI Video Clipper",
    page_icon="🎬",
    layout="centered"
)

ensure_temp()

# ===============================
# GLOBAL STYLE
# ===============================
st.markdown("""
<style>
body { background-color: #0e1117; }
.block-container { padding-top: 2rem; }

.card {
    background-color: #161b22;
    padding: 1.5rem;
    border-radius: 14px;
    margin-bottom: 1.5rem;
}

.title {
    font-size: 2.4rem;
    font-weight: 800;
}

.subtitle {
    color: #9ca3af;
}

</style>
""", unsafe_allow_html=True)

# ===============================
# HEADER
# ===============================
st.markdown("""
<div class="card">
    <div class="title">🎬 AI Video Clipper</div>
    <div class="subtitle">
        Ubah video panjang menjadi short clip otomatis menggunakan AI
    </div>
</div>
""", unsafe_allow_html=True)

# ===============================
# STEP 1 — UPLOAD VIDEO
# ===============================
st.markdown("<div class='card'><b>📤 Step 1 — Upload Video</b></div>", unsafe_allow_html=True)

video_file = st.file_uploader(
    "Format MP4 • Maks 5 menit • Podcast / Talking Video",
    type=["mp4"]
)

if video_file:
    video_path = "temp/input.mp4"
    with open(video_path, "wb") as f:
        f.write(video_file.read())

    st.video(video_path)

    # ===============================
    # STEP 2 — PROCESS
    # ===============================
    st.markdown("<div class='card'><b>🧠 Step 2 — Generate AI Clips</b></div>", unsafe_allow_html=True)
    
    vertical = st.checkbox(
    "📱 Convert ke format vertical (9:16)",
    value=True
    )
    
    face_tracking = st.checkbox(
    "👤 Face Tracking (fokus ke wajah)",
    value=True
    )
    
    smooth_tracking = st.checkbox(
    "🎥 Smooth Face Tracking (cinematic)",
    value=True
    )
    
    auto_zoom = st.checkbox(
    "🔍 Auto Zoom (cinematic)",
    value=True
    )



    if st.button("🚀 Generate AI Clips", use_container_width=True):

        # -------- TRANSCRIPTION --------
        with st.spinner("🔊 Transcribing audio..."):
            model = whisper.load_model("base")
            result = model.transcribe(video_path)

            transcript = result["text"]
            segments = result["segments"]

            # Subtitle outputs
            srt_path = "temp/subtitle.srt"
            generate_srt(segments, srt_path)

            base_ass_path = "temp/subtitle.ass"
            generate_ass(segments, base_ass_path)

            word_ass_path = "temp/subtitle_word.ass"
            generate_word_by_word_ass(segments, word_ass_path)

        st.success("✅ Transkripsi selesai")

        # -------- KEYWORDS --------
        with st.spinner("🔑 Mengekstrak kata kunci penting..."):
            keywords = extract_keywords(
                transcript,
                st.secrets["GEMINI_API_KEY"]
            )
            st.info(f"🔑 Kata penting: {', '.join(keywords)}")

        # -------- HIGHLIGHT ANALYSIS --------
        with st.spinner("🤖 AI menganalisis momen terbaik..."):
            highlights = find_highlights(
                transcript,
                st.secrets["GEMINI_API_KEY"]
            )

        if not highlights:
            st.error("❌ Tidak menemukan highlight")
            st.stop()

        st.success(f"🎯 {len(highlights)} clip terbaik ditemukan")

        # -------- DOWNLOAD SUBTITLE --------
        with open(srt_path, "rb") as f:
            st.download_button(
                label="📝 Download Subtitle (.srt)",
                data=f,
                file_name="subtitle.srt",
                mime="text/plain",
                use_container_width=True
            )

        # -------- CLIP GENERATION --------
        clips = []

        face_positions = None
        zoom_factors = None

        # === PREPROCESS (sekali saja, hemat performa) ===
        if face_tracking:
            with st.spinner("👤 Melacak wajah..."):
                face_positions = smooth_face_positions(video_path)
                total_frames = len(face_positions)

        if auto_zoom and face_positions is not None:
            with st.spinner("🔍 Menghitung auto zoom..."):
                zoom_factors = generate_zoom_factors(total_frames)

        # === PER CLIP ===
        for i, (start, end) in enumerate(highlights):
            raw_clip = f"temp/clip_{i+1}.mp4"
            final_clip = f"temp/clip_{i+1}_final.mp4"

            cut_video(video_path, start, end, raw_clip)

        if vertical:
            if face_tracking and face_positions is not None:
                if auto_zoom and zoom_factors is not None:
                    convert_to_vertical_auto_zoom(
                        raw_clip,
                        face_positions,
                        zoom_factors,
                        final_clip
                    )
                else:
                    convert_to_vertical_smooth(
                        raw_clip,
                        face_positions,
                        final_clip
                    )
            else:
                convert_to_vertical(raw_clip, final_clip)
        else:
            final_clip = raw_clip

        burn_ass_subtitle(final_clip, word_ass_path, final_clip)
        clips.append(final_clip)



        # ===============================
        # STEP 3 — RESULT
        # ===============================
        st.markdown("<div class='card'><b>🎥 Step 3 — Hasil Clip</b></div>", unsafe_allow_html=True)

        for idx, clip in enumerate(clips, start=1):
            st.markdown(f"**Clip #{idx}**")
            st.video(clip)

            with open(clip, "rb") as f:
                st.download_button(
                    label="⬇️ Download Clip",
                    data=f,
                    file_name=f"clip_{idx}.mp4",
                    mime="video/mp4",
                    use_container_width=True
                )

# ===============================
# FOOTER
# ===============================
st.markdown("""
<hr>
<p style="text-align:center; color:#6b7280;">
Built with ❤️ using Whisper • Gemini • FFmpeg • Streamlit
</p>
""", unsafe_allow_html=True)
