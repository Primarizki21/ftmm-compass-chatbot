"""Dev-only Streamlit tester for the FTMM Compass chat API."""

from __future__ import annotations

import json
import os
import sys
import uuid
from pathlib import Path

import httpx

DEFAULT_API_URL = os.getenv("CHATBOT_API_URL", "http://127.0.0.1:8000")
GT_PATH = Path("data/ground_truth/gt_master.json")
PRODI = ["TSD", "TRKB", "RN", "TI", "TE"]


def build_profile(
    enabled: bool,
    program_studi: str | None,
    semester: int,
    ips: float,
    sks_lulus: int,
    minat: str,
    riwayat: str,
) -> dict:
    if not enabled:
        return {}
    return {
        "program_studi": program_studi,
        "semester_saat_ini": int(semester),
        "ips_terakhir": float(ips),
        "sks_lulus": int(sks_lulus),
        "minat_fokus": [item.strip() for item in minat.split(",") if item.strip()],
        "riwayat_matkul_lulus": [item.strip() for item in riwayat.split(",") if item.strip()],
        "is_confirmed_by_user": True,
    }


def load_gt(path: Path = GT_PATH) -> list[dict]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else []


def _self_check() -> None:
    profile = build_profile(True, "TSD", 3, 3.2, 80, "NLP, LLM", "TSD101, TSD102")
    assert profile["program_studi"] == "TSD"
    assert profile["minat_fokus"] == ["NLP", "LLM"]
    assert build_profile(False, None, 1, 0.0, 0, "", "") == {}


if __name__ == "__main__" and "--self-check" in sys.argv:
    _self_check()
    print("chat_tester self-check OK")
    raise SystemExit(0)

import streamlit as st


@st.cache_data(show_spinner=False)
def cached_gt() -> list[dict]:
    return load_gt()


st.set_page_config(page_title="FTMM Compass Chat Tester", page_icon="💬", layout="wide")
st.title("FTMM Compass Chat Tester")
st.caption("Dev-only, non-stream `POST /api/v1/chat`; profile manual opsional.")

if "history" not in st.session_state:
    st.session_state.history = []
if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex

with st.sidebar:
    api_url = st.text_input("API base URL", DEFAULT_API_URL).rstrip("/")

    if st.button("Health check"):
        try:
            response = httpx.get(f"{api_url}/api/v1/health", timeout=10)
            response.raise_for_status()
            st.json(response.json())
        except Exception as exc:
            st.error(f"Health check gagal: {exc}")

    st.divider()
    st.subheader("Student profile")
    use_profile = st.checkbox("Kirim student_profile", value=False)
    prodi = st.selectbox("Program studi", ["—", *PRODI], disabled=not use_profile)
    semester = st.number_input("Semester", 1, 8, 1, disabled=not use_profile)
    ips = st.number_input("IPS terakhir", 0.0, 4.0, 3.0, 0.01, disabled=not use_profile)
    sks_lulus = st.number_input("SKS lulus", 0, 160, 0, disabled=not use_profile)
    minat = st.text_input("Minat fokus (pisahkan koma)", disabled=not use_profile)
    riwayat = st.text_input("Riwayat MK lulus (kode, pisahkan koma)", disabled=not use_profile)

    st.divider()
    st.subheader("Sampel GT_MASTER")
    gt = cached_gt()
    if gt:
        index = st.selectbox(
            "Pilih pertanyaan",
            range(len(gt)),
            format_func=lambda i: f"{gt[i].get('id', '?')} — {gt[i].get('question', '')[:90]}",
        )
        if st.button("Muat sampel"):
            st.session_state.pending_question = gt[index].get("question", "")
    else:
        st.caption("GT_MASTER tidak ditemukan; extract dev pack dulu.")

    if st.button("Reset percakapan"):
        st.session_state.history = []
        st.session_state.session_id = uuid.uuid4().hex
        st.rerun()

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if "pending_question" in st.session_state:
    st.session_state.question_text = st.session_state.pop("pending_question")

question = st.text_area("Pertanyaan", key="question_text", height=100)
if st.button("Kirim", type="primary", disabled=not question.strip()):
    profile = build_profile(
        use_profile,
        None if prodi == "—" else prodi,
        semester,
        ips,
        sks_lulus,
        minat,
        riwayat,
    )
    payload = {
        "message": question,
        "history": st.session_state.history[-6:],
        "student_profile": profile,
        "session_id": st.session_state.session_id,
    }

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Menunggu API..."):
            try:
                response = httpx.post(f"{api_url}/api/v1/chat", json=payload, timeout=120)
                response.raise_for_status()
                data = response.json()
            except Exception as exc:
                st.error(f"Request gagal: {exc}")
                st.stop()
        st.markdown(data.get("reply", ""))

    cols = st.columns(3)
    cols[0].metric("Routing", data.get("routing_mode", "?"))
    cols[1].metric("Latency", f"{float(data.get('latency_ms', 0)):.0f} ms")
    cols[2].metric("Action", data.get("action_type", "?"))

    with st.expander("Response JSON"):
        st.json(data)

    st.session_state.history.extend(
        [
            {"role": "user", "content": question},
            {"role": "assistant", "content": data.get("reply", "")},
        ]
    )
