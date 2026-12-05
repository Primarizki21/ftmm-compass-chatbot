import logging
import os
import time
from dataclasses import dataclass

import httpx

logger = logging.getLogger(__name__)

JEV_ROUTE_CRITERIA: dict[str, str] = {
    "CHAT_ONLY": "Sapaan, obrolan umum, atau pertanyaan yang tidak membutuhkan data akademik.",
    "PREREQUISITE": (
        "Prasyarat atau kelayakan mengambil mata kuliah tertentu, termasuk nilai minimal, "
        "mengulang, atau boleh/tidaknya mengambil MK lanjutan. Pilih ini jika inti pertanyaan "
        "adalah prasyarat satu mata kuliah. Jika kueri meminta info mata kuliah (beban SKS, "
        "capaian pembelajaran, silabus) dan menyebut prasyarat sebagai bagian, pilih "
        "COURSE_DISCOVERY."
    ),
    "SKS_CALCULATION": (
        "Batas, jatah, atau perhitungan beban SKS yang bergantung pada IPS/IPK. Pilih ini HANYA "
        "jika inti pertanyaan adalah angka/jatah SKS untuk mahasiswa berdasarkan IPS. JANGAN "
        "pilih ini jika kueri menyebut MBKM, konversi SKS MBKM, Capstone, PKL, legalisir/"
        "transkrip, atau prosedur administrasi; itu REGULATION_SOP meskipun ada angka SKS. "
        "JANGAN pilih ini untuk aturan percepatan kelulusan atau milestone SKS; itu "
        "REGULATION_SOP."
    ),
    "DEGREE_PLANNING": (
        "Meminta dibuatkan rencana studi lengkap, plotting semester demi semester, roadmap "
        "kelulusan, atau strategi kombinasi mata kuliah. BUKAN sekadar menanyakan daftar mata "
        "kuliah satu semester. Jika kueri hanya menanyakan aturan atau angka milestone untuk "
        "mempercepat kelulusan, pilih REGULATION_SOP."
    ),
    "COURSE_DISCOVERY": (
        "Menanyakan daftar mata kuliah pada semester tertentu, silabus, info satu mata kuliah "
        "(beban SKS, capaian pembelajaran), atau lanjutan elipsis yang masih meminta daftar "
        "mata kuliah. Prioritaskan ini di atas PREREQUISITE jika objek utama adalah info mata "
        "kuliah. BUKAN meminta rencana studi."
    ),
    "REGULATION_SOP": (
        "Aturan akademik, SOP administrasi, PKL, skripsi, yudisium, cuti, UKT, MBKM, Capstone, "
        "kalender akademik, tata tertib, ujian susulan, legalisir/transkrip, atau ketentuan/"
        "kebijakan akademik. Prioritaskan ini jika kueri menyebut MBKM/konversi SKS MBKM, "
        "Capstone, PKL (termasuk pembatalan/perpindahan), legalisir/transkrip, tata tertib, "
        "ujian susulan, percepatan kelulusan/milestone, atau skenario kebijakan, meskipun "
        "menyebut angka SKS. BUKAN untuk angka batas SKS murni berdasarkan IPS atau prasyarat "
        "satu mata kuliah."
    ),
}


@dataclass
class JevResult:
    category: str
    confidence: float
    probabilities: dict[str, float]
    latency_ms: float
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0


class JevDecisionClient:
    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
    ):
        self.base_url = (
            base_url
            or os.getenv("JEV_BASE_URL", "https://opencode.ai/inference/go/systemone/v1")
        ).rstrip("/")
        self.api_key = (
            api_key
            or os.getenv("JEV_API_KEY")
            or os.getenv("OPENCODE_API_KEY", "")
        ).strip()
        self.model = model or os.getenv("JEV_MODEL_NAME", "jev-1.14")
        self.timeout = float(timeout or os.getenv("JEV_TIMEOUT_SECONDS", "3.0"))

    def decide(self, query: str) -> JevResult:
        if not self.api_key:
            raise RuntimeError("OPENCODE_API_KEY is empty; Jev cannot run.")
        payload = {
            "model": self.model,
            "state": query,
            "questions": {
                "route": {
                    "type": "choice",
                    "instructions": "Pilih rute akademik yang paling cocok untuk kueri mahasiswa ini.",
                    "criteria": JEV_ROUTE_CRITERIA,
                }
            },
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ftmm-compass-chatbot/1.0",
        }
        t0 = time.perf_counter()
        with httpx.Client(
            timeout=httpx.Timeout(self.timeout, connect=1.0)
        ) as client:
            resp = client.post(
                f"{self.base_url}/systemone", json=payload, headers=headers
            )
            resp.raise_for_status()
            data = resp.json()
        latency_ms = (time.perf_counter() - t0) * 1000.0

        answer = (data.get("answers") or {}).get("route") or {}
        choice = answer.get("choice") or answer.get("value")
        raw_probs = answer.get("probabilities") or {}
        probabilities = {str(k): float(v) for k, v in raw_probs.items()}
        confidence = answer.get("confidence")
        if confidence is None:
            confidence = max(probabilities.values(), default=0.0)
        usage = data.get("usage") or {}
        opencode_usage = usage.get("opencode") or {}
        return JevResult(
            category=str(choice or ""),
            confidence=float(confidence),
            probabilities=probabilities,
            latency_ms=latency_ms,
            model=self.model,
            input_tokens=int(usage.get("input_tokens", 0) or 0),
            output_tokens=int(usage.get("output_tokens", 0) or 0),
            cost_usd=float(
                opencode_usage.get("list_cost", usage.get("cost", 0.0)) or 0.0
            ),
        )
