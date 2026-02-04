# ================== IMPORTS ==================
import streamlit as st
import PyPDF2
import os
import re
import time
import matplotlib.pyplot as plt
from dotenv import load_dotenv

load_dotenv()

from models.llm_client import LLMClient, OllamaLLMClient
from agents.resume_extractor import ResumeExtractor
from agents.matcher import ResumeJDMatcher
from agents.shortlister import Shortlister
from db.database import ResumeMatchDB


# ================== PAGE CONFIG ==================
st.set_page_config(
    page_title="AI Interview Ranker",
    page_icon="🎤",
    layout="wide"
)

# ================== SESSION STATE ==================
defaults = {
    "results": [],
    "resume_text": "",
    "questions": [],
    "answers": [],
    "times": [],
    "confidences": [],
    "current_q": 0,
    "interview_active": False,
    "camera_on": False,
    "answer_text": "",
    "q_start_time": None,
    "interview_start_time": None
}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ================== SIDEBAR ==================
st.sidebar.title("🎛 Interview Controls")

mode = st.sidebar.radio(
    "AI Mode",
    ["AI Mode (Ollama - Local)", "AI Mode (HuggingFace)"]
)

HF_API_KEY = os.getenv("HF_API_KEY")

try:
    ResumeMatchDB()
    st.sidebar.success("✅ Database Connected")
except:
    st.sidebar.error("❌ Database Error")

st.sidebar.divider()
st.sidebar.markdown("### 📊 Interview Status")

if st.session_state.interview_active:
    st.sidebar.success("🟢 Interview Active")
else:
    st.sidebar.info("⚪ Not Started")

if st.session_state.camera_on:
    st.sidebar.success("📷 Camera ON")
else:
    st.sidebar.warning("📷 Camera OFF")


# ================== UI ==================
st.title("🎤 AI Interview Ranker")

st.subheader("📂 Upload Resume")
uploaded_file = st.file_uploader("Upload resume (PDF)", type=["pdf"])

st.subheader("📝 Job Description")
job_description = st.text_area("Enter job description", height=160)


# ================== HELPERS ==================
def extract_candidate_info(text):
    email = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    email = email.group(0) if email else "Not found"
    name = text.split("\n")[0][:40]
    return name, email


def generate_questions(resume, jd, llm):
    prompt = f"""
Generate exactly 8 interview questions.
Mix HR, Technical, SQL, Python based on resume relevance.

RESUME:
{resume}

JOB DESCRIPTION:
{jd}

Return ONLY numbered list.
"""
    raw = llm.generate_text(prompt)
    return [q for q in raw.split("\n") if q.strip() and q[0].isdigit()]


def evaluate_interview(answers, llm):
    joined = "\n".join(answers)
    prompt = f"""
Evaluate interview answers and give:
1. HR Score
2. Technical Score
3. Communication Score
4. Overall Rank
5. Strengths
6. Areas to Improve

ANSWERS:
{joined}
"""
    return llm.generate_text(prompt)


# ================== ANALYZE RESUME ==================
if st.button("🔍 Analyze Resume"):
    if not uploaded_file or not job_description:
        st.warning("Please upload resume and enter job description.")
    else:
        extractor = ResumeExtractor(uploaded_file)
        text = extractor.get_resume_text()
        st.session_state.resume_text = text

        llm = OllamaLLMClient("llama3") if "Ollama" in mode else LLMClient(HF_API_KEY)
        matcher = ResumeJDMatcher(llm)
        match = matcher.match_resume_to_job(text, job_description)
        score = Shortlister(70).compute_final_score(match)

        st.session_state.results = [{
            "score": score,
            "summary": match["summary"]
        }]


# ================== RESULT ==================
if st.session_state.results:
    r = st.session_state.results[0]
    st.subheader("📊 Resume Analysis Result")
    st.metric("Match Score", f"{r['score']}%")
    st.write(r["summary"])

    if st.button("▶️ Start Interview"):
        llm = OllamaLLMClient("llama3") if "Ollama" in mode else LLMClient(HF_API_KEY)
        st.session_state.questions = generate_questions(
            st.session_state.resume_text,
            job_description,
            llm
        )
        st.session_state.answers = []
        st.session_state.times = []
        st.session_state.confidences = []
        st.session_state.current_q = 0
        st.session_state.answer_text = ""
        st.session_state.interview_active = True
        st.session_state.interview_start_time = time.time()
        st.session_state.q_start_time = time.time()
        st.rerun()


# ================== INTERVIEW FLOW ==================
if st.session_state.interview_active:
    i = st.session_state.current_q
    total = len(st.session_state.questions)

    if i < total:
        st.divider()
        st.progress((i + 1) / total)
        st.caption(f"Question {i+1} of {total}")

        # ⏱ Timer (question start based)
        elapsed = int(time.time() - st.session_state.q_start_time)
        st.info(f"⏱ Time Spent on this question: {elapsed} sec (Suggested: 120 sec)")

        question = st.session_state.questions[i]
        st.subheader(f"🧑‍💼 Interview Question {i+1}")
        st.write(question)

        # 🏷 Category (safe)
        if "SQL" in question:
            st.markdown("🟨 **SQL Question**")
        elif "Python" in question:
            st.markdown("🟥 **Python Question**")
        elif "project" in question.lower():
            st.markdown("🟩 **Technical Question**")
        else:
            st.markdown("🟦 **HR Question**")

        # 🔑 PER-QUESTION ANSWER STORAGE
        if f"answer_{i}" not in st.session_state:
            st.session_state[f"answer_{i}"] = ""

        answer = st.text_area(
            "✍️ Your Answer",
            value=st.session_state[f"answer_{i}"],
            key=f"answer_box_{i}",
            height=150
        )

        st.session_state[f"answer_{i}"] = answer

        # 📊 Confidence logic
        words = len(answer.split())
        if words < 30:
            confidence = "Low"
            st.warning("⚠️ Answer too short")
        elif words < 120:
            confidence = "Medium"
            st.success("✅ Ideal answer length")
        else:
            confidence = "High"
            st.info("ℹ️ Detailed answer")

        st.caption(f"Confidence Level: {confidence}")

        # 👉 NEXT QUESTION
        if st.button("➡️ Next Question"):
            if answer.strip() == "":
                st.warning("Please provide an answer.")
            else:
                st.session_state.answers.append(answer)
                st.session_state.times.append(elapsed)
                st.session_state.confidences.append(confidence)

                # 🚀 MOVE TO NEXT QUESTION
                st.session_state.current_q += 1
                st.session_state.q_start_time = time.time()

                st.rerun()

    else:
        # 🎯 INTERVIEW END
        st.session_state.interview_active = False
        total_time = int(time.time() - st.session_state.interview_start_time)

        st.subheader("🏁 Interview Completed")
        st.write(f"⏱ Total Interview Time: {total_time//60} min {total_time%60} sec")

        # 📈 Time vs Confidence
        fig, ax = plt.subplots()
        ax.plot(st.session_state.times, marker="o", label="Time per Question (sec)")
        ax.set_xlabel("Question Number")
        ax.set_ylabel("Time (sec)")
        ax.legend()
        st.pyplot(fig)

        # 📄 Report
        report = ""
        for idx, ans in enumerate(st.session_state.answers):
            report += (
                f"\nQ{idx+1} | Time: {st.session_state.times[idx]} sec | "
                f"Confidence: {st.session_state.confidences[idx]}\n{ans}\n"
            )

        st.download_button(
            "📄 Download Interview Report",
            report,
            file_name="interview_report.txt"
        )

        st.checkbox("I confirm this interview was conducted fairly.")
# ================== FINAL EVALUATION ==================
st.divider()
st.subheader("🏆 Final Evaluation")

# ✅ SAFETY CHECK
if len(st.session_state.times) > 0:

    avg_time = sum(st.session_state.times) / len(st.session_state.times)

    avg_conf_score = (
        st.session_state.confidences.count("High") * 3 +
        st.session_state.confidences.count("Medium") * 2 +
        st.session_state.confidences.count("Low") * 1
    ) / len(st.session_state.confidences)

    # Rank logic
    if avg_conf_score >= 2.5:
        rank = "Excellent"
        stars = "⭐⭐⭐⭐⭐"
    elif avg_conf_score >= 2:
        rank = "Good"
        stars = "⭐⭐⭐⭐"
    else:
        rank = "Average"
        stars = "⭐⭐⭐"

    st.markdown(f"### ⭐ Overall Confidence Rating: {stars}")
    st.markdown(f"### 🏅 Interview Rank: **{rank}**")
    st.write(f"⏱ Average Time per Question: {int(avg_time)} sec")

else:
    st.info("ℹ️ Interview data not available yet. Complete the interview to see final evaluation.")

# ================== CAMERA ==================
st.divider()
st.subheader("📸 Live Interview Camera")

c1, c2 = st.columns(2)
with c1:
    if st.button("📷 Start Camera"):
        st.session_state.camera_on = True
with c2:
    if st.button("❌ Stop Camera"):
        st.session_state.camera_on = False

if st.session_state.camera_on:
    st.camera_input("Live Camera Feed")
else:
    st.warning("⚠️ Please keep camera ON for better evaluation.")
