import streamlit as st
from dotenv import load_dotenv

from src.call_transcription import analysis as analysis_mod
from src.call_transcription import report as report_mod
from src.call_transcription import transcription as transcription_mod

load_dotenv()

st.set_page_config(
    page_title="Call Transcription & Analysis",
    page_icon="📞",
    layout="wide",
)

# Session state keys:
#   transcript : str | None
#   analysis   : CallAnalysis | None
#   raw_json   : str | None
#   filename   : str | None
#   error      : str | None


def reset_state():
    for key in ["transcript", "analysis", "raw_json", "filename", "error"]:
        st.session_state.pop(key, None)


st.title("📞 Call Transcription & Analysis")
st.caption("Upload a phone call recording to get a transcript, sentiment score, and risk analysis.")

# ── Upload ─────────────────────────────────────────────────────────────────────
uploaded_file = st.file_uploader(
    "Upload audio file",
    type=["mp3", "wav", "m4a"],
    on_change=reset_state,
)

if uploaded_file is not None:
    file_bytes = uploaded_file.read()
    file_size_mb = len(file_bytes) / (1024 * 1024)

    st.info(f"**{uploaded_file.name}** — {file_size_mb:.1f} MB")

    if file_size_mb > 200:
        st.error("File exceeds the 200 MB limit. Please upload a shorter recording.")
        st.stop()

    if st.button("Transcribe & Analyze", type="primary"):
        reset_state()

        # Step 1: Transcription
        with st.status("Transcribing audio…", expanded=True) as status:
            st.write("Sending to OpenAI Whisper API…")
            if file_size_mb > 24:
                st.write(f"File is {file_size_mb:.1f} MB — splitting into chunks automatically.")
            try:
                transcript_text = transcription_mod.transcribe_audio(
                    file_bytes, uploaded_file.name
                )
                st.session_state["transcript"] = transcript_text
                st.session_state["filename"] = uploaded_file.name
                st.write("Transcription complete.")
                status.update(label="Transcription complete", state="complete")
            except Exception as e:
                st.session_state["error"] = f"Transcription failed: {e}"
                status.update(label="Transcription failed", state="error")
                st.stop()

        # Step 2: Analysis
        with st.status("Analyzing transcript with Claude…", expanded=True) as status:
            st.write("Extracting sentiment, risks, and summary…")
            try:
                call_analysis, raw_json = analysis_mod.analyze_transcript(
                    st.session_state["transcript"]
                )
                st.session_state["analysis"] = call_analysis
                st.session_state["raw_json"] = raw_json
                if call_analysis is None:
                    st.write("Warning: could not parse structured output — raw response saved.")
                    status.update(label="Analysis complete (parse error)", state="complete")
                else:
                    st.write("Analysis complete.")
                    status.update(label="Analysis complete", state="complete")
            except Exception as e:
                st.session_state["error"] = f"Analysis failed: {e}"
                status.update(label="Analysis failed", state="error")
                st.stop()

# ── Error banner ───────────────────────────────────────────────────────────────
if st.session_state.get("error"):
    st.error(st.session_state["error"])

# ── Results ────────────────────────────────────────────────────────────────────
if st.session_state.get("transcript"):
    st.divider()

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Transcript")
        st.text_area(
            label="transcript",
            value=st.session_state["transcript"],
            height=500,
            label_visibility="collapsed",
        )

    with col_right:
        st.subheader("Analysis")
        a = st.session_state.get("analysis")

        if a is None:
            st.warning("Could not parse structured output. Raw Claude response:")
            st.code(st.session_state.get("raw_json", ""), language="text")
        else:
            # Summary
            st.markdown("**Summary**")
            st.write(a.summary)

            # Sentiment
            st.markdown("**Sentiment**")
            sentiment_color = {"positive": "green", "neutral": "orange", "negative": "red"}
            color = sentiment_color.get(a.sentiment.label, "gray")
            st.markdown(
                f":{color}[**{a.sentiment.label.upper()}**] &nbsp; score: `{a.sentiment.score:+.2f}`"
            )
            st.caption(a.sentiment.reasoning)

            # Key topics
            if a.key_topics:
                st.markdown("**Key Topics**")
                st.write(" · ".join(a.key_topics))

            # Risks
            st.markdown("**Risk Items**")
            if not a.risks:
                st.success("No risks identified in this call.")
            else:
                severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
                severity_color = {
                    "critical": "red",
                    "high": "orange",
                    "medium": "blue",
                    "low": "gray",
                }
                sorted_risks = sorted(
                    a.risks, key=lambda r: severity_order.get(r.severity, 99)
                )
                for r in sorted_risks:
                    sc = severity_color.get(r.severity, "gray")
                    short_desc = r.description[:60] + ("…" if len(r.description) > 60 else "")
                    with st.expander(f":{sc}[**{r.severity.upper()}**] {r.category} — {short_desc}"):
                        st.write(r.description)
                        st.caption(f'Quote: "{r.quote}"')

    # ── Downloads ──────────────────────────────────────────────────────────────
    st.divider()
    st.subheader("Download Report")

    a = st.session_state.get("analysis")
    transcript = st.session_state.get("transcript", "")
    fname = st.session_state.get("filename", "call")

    if a:
        dl1, dl2 = st.columns(2)
        with dl1:
            json_report = report_mod.to_json_report(transcript, a, fname)
            st.download_button(
                label="Download JSON Report",
                data=json_report,
                file_name=f"{fname}_analysis.json",
                mime="application/json",
            )
        with dl2:
            text_report = report_mod.to_text_report(transcript, a, fname)
            st.download_button(
                label="Download Text Report",
                data=text_report,
                file_name=f"{fname}_analysis.txt",
                mime="text/plain",
            )
    else:
        st.info("Structured report unavailable. Copy the transcript above if needed.")
