"""Deterministic personal academic intent router and widgets.

Threshold provenance: docs/THRESHOLD_JUSTIFICATION.md.
"""

import threading
from typing import Any

import numpy as np

from src.engine.base import get_ollama_client

PERSONAL_PROTOTYPES: dict[str, list[str]] = {
    "sks_summary": [
        "berapa sks yang sudah saya tempuh dan berapa yang direncanakan",
        "berapa total sks yang sudah saya lulus",
        "berapa sks yang sudah saya ambil sampai sekarang",
        "saya ingin tahu total sks yang sudah saya tempuh",
        "tampilkan capaian sks saya",
        "ringkasan sks saya dan rencana studi",
        "how many credits have I completed and planned",
    ],
    "weekly_schedule": [
        "jadwal kuliah saya minggu ini",
        "apa saja jadwal kuliah saya",
        "lihat jadwal perkuliahan saya",
        "kapan jadwal kuliah saya hari ini",
        "jadwal saya hari ini apa",
        "mata kuliah apa saja yang saya ikuti minggu ini",
        "show my class schedule this week",
    ],
    "polling_votes": [
        "saya sudah vote mk pilihan apa saja",
        "sudah vote apa saja saya di polling",
        "vote saya apa saja ya",
        "daftar voting mata kuliah pilihan yang sudah saya pilih",
        "cek hasil polling peminatan saya",
        "apakah saya sudah voting mata kuliah pilihan",
        "my elective polling votes",
    ],
    "active_plan": [
        "tampilkan rencana studi aktif saya",
        "lihat rencana studi tersimpan milik saya",
        "rencana studi tersimpan saya",
        "apa isi degree plan yang sedang aktif",
        "rencana studi apa yang sudah saya buat",
        "tunjukkan degree planner saya",
        "my active degree plan",
    ],
}

NON_PERSONAL_PROTOTYPES: list[str] = [
    "berapa batas maksimal sks jika ips semester lalu 3.5",
    "berapa sks yang bisa saya ambil semester depan berdasarkan ips",
    "berapa sks yang boleh diambil semester ini menurut aturan",
    "apakah saya boleh mengambil 24 sks",
    "bagaimana cara vote mata kuliah pilihan di polling",
    "bagaimana prosedur voting mata kuliah pilihan",
    "kapan periode polling mata kuliah pilihan dibuka",
    "bagaimana cara cek hasil polling",
    "bagaimana cara melihat jadwal kuliah di aplikasi",
    "kapan jadwal kuliah semester 5 dimulai",
    "tolong buatkan rencana studi semester 7",
    "bagaimana cara membuat rencana studi di degree planner",
    "mata kuliah apa saja yang ditawarkan semester 5",
    "berapa total sks kelulusan sarjana",
    "apa saja aturan pengisian krs dan batas sks",
]


def _normalize_rows(values: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(values, axis=1, keepdims=True)
    return values / np.maximum(norms, 1e-12)


class PersonalIntentRouter:
    """Cosine exemplar classifier with a non-personal contrast gate."""

    def __init__(
        self,
        embed_model: str,
        threshold: float = 0.67,
        contrast_margin: float = 0.06,
        margin_threshold: float = 0.02,
    ):
        self.embed_model = embed_model
        self.threshold = threshold
        self.contrast_margin = contrast_margin
        self.margin_threshold = margin_threshold
        self._exemplars: dict[str, np.ndarray] | None = None
        self._non_personal: np.ndarray | None = None
        self._lock = threading.Lock()

    def _initialize(self) -> None:
        texts: list[str] = []
        labels: list[str] = []
        for label, prototypes in PERSONAL_PROTOTYPES.items():
            for text in prototypes:
                texts.append(text)
                labels.append(label)
        texts.extend(NON_PERSONAL_PROTOTYPES)
        resp = get_ollama_client().embed(
            model=self.embed_model, input=texts, keep_alive=-1
        )
        vectors = _normalize_rows(
            np.asarray(resp["embeddings"], dtype=np.float32)
        )
        exemplars: dict[str, np.ndarray] = {}
        for label in PERSONAL_PROTOTYPES:
            indices = [
                i for i, value in enumerate(labels) if value == label
            ]
            exemplars[label] = vectors[indices]
        self._exemplars = exemplars
        self._non_personal = vectors[len(labels) :]

    def classify(self, query_vec: np.ndarray | None) -> str | None:
        if query_vec is None:
            return None
        if self._exemplars is None:
            with self._lock:
                if self._exemplars is None:
                    try:
                        self._initialize()
                    except Exception:
                        return None
        if self._exemplars is None or self._non_personal is None:
            return None
        vec = np.asarray(query_vec, dtype=np.float32)
        norm = float(np.linalg.norm(vec))
        if norm <= 0:
            return None
        vec = vec / norm
        ranked = sorted(
            (
                (float(np.max(exemplars @ vec)), label)
                for label, exemplars in self._exemplars.items()
            ),
            reverse=True,
        )
        if not ranked:
            return None
        top_score, top_label = ranked[0]
        second_score = ranked[1][0] if len(ranked) > 1 else 0.0
        non_personal_score = float(np.max(self._non_personal @ vec))
        if (
            top_score < self.threshold
            or (top_score - second_score) < self.margin_threshold
            or (top_score - non_personal_score) < self.contrast_margin
        ):
            return None
        return top_label


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _format_percentage(value: Any) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "0%"
    return f"{number:.2f}".rstrip("0").rstrip(".") + "%"


def _format_sks_summary(
    context: dict[str, Any],
    profile: dict[str, Any],
) -> tuple[str, str, dict[str, Any] | None]:
    stats = _as_dict(context.get("stats"))
    if not stats:
        return (
            "Data ringkasan SKS Anda belum tersedia saat ini. Pastikan profil akademik "
            "Anda sudah terhubung dengan akun mahasiswa FTMM.",
            "PERSONAL_SKS",
            None,
        )
    sks_completed = int(stats.get("sks_completed") or 0)
    sks_target = int(stats.get("sks_target") or 144)
    completion = stats.get("completion_percentage") or 0.0
    sks_planned = int(stats.get("sks_planned") or 0)
    courses_planned = int(stats.get("courses_planned") or 0)
    current_semester = int(
        stats.get("current_semester") or profile.get("semester_saat_ini") or 1
    )
    active_plan = _as_dict(context.get("active_plan"))
    plan_ref = (
        f" pada rencana studi aktif **{active_plan.get('name')}**"
        if active_plan.get("name")
        else ""
    )
    if sks_planned > 0:
        planned_text = (
            f"**{courses_planned} mata kuliah ({sks_planned} SKS)** belum lulus "
            f"dan sedang direncanakan{plan_ref}."
        )
    else:
        planned_text = (
            f"Belum ada mata kuliah yang direncanakan{plan_ref} "
            "(**0 SKS direncanakan**)."
        )
    answer = (
        f"Anda sudah menempuh **{sks_completed} dari {sks_target} SKS** "
        f"({_format_percentage(completion)}). Semester saat ini: **{current_semester}**.\n\n"
        f"{planned_text}"
    )
    widget = {
        "type": "sks_summary",
        "data": {
            "sks_completed": sks_completed,
            "sks_target": sks_target,
            "completion_percentage": float(completion),
            "sks_planned": sks_planned,
            "courses_planned": courses_planned,
            "current_semester": current_semester,
            "gpa": float(stats.get("gpa") or 0.0),
            "predicate": str(stats.get("predicate") or ""),
        },
    }
    return answer, "PERSONAL_SKS", widget


def _format_weekly_schedule(
    context: dict[str, Any],
) -> tuple[str, str, dict[str, Any]]:
    schedule = [
        _as_dict(item)
        for item in (context.get("schedule") or [])
        if isinstance(item, dict)
    ]
    status = str(context.get("schedule_status") or "Jadwal masih dalam proses")
    items = [
        {
            "course_code": str(item.get("course_code") or ""),
            "course_name": str(item.get("course_name") or ""),
            "credits": int(item.get("credits") or 0),
            "day": str(item.get("day") or ""),
            "day_of_week": int(item.get("day_of_week") or 0),
            "start_time": str(item.get("start_time") or ""),
            "end_time": str(item.get("end_time") or ""),
            "room": str(item.get("room") or ""),
            "lecturer": item.get("lecturer"),
            "class_name": item.get("class_name"),
            "schedule_state": str(item.get("schedule_state") or "draft"),
        }
        for item in schedule
    ]
    if not items:
        answer = (
            "Belum ada jadwal kuliah untuk Anda pada periode akademik aktif. "
            f"Status jadwal: **{status}**."
        )
    else:
        answer = (
            f"Jadwal kuliah Anda pada periode akademik aktif berisi **{len(items)} kelas**. "
            f"Status jadwal: **{status}**."
        )
    widget = {
        "type": "weekly_schedule",
        "data": {"schedule_status": status, "items": items},
    }
    return answer, "PERSONAL_SCHEDULE", widget


def _format_polling_votes(
    context: dict[str, Any],
) -> tuple[str, str, dict[str, Any]]:
    raw_period = context.get("polling_period")
    period = _as_dict(raw_period) if raw_period else None
    raw_votes = context.get("polling_votes") or []
    votes = [
        {
            "course_code": str(vote.get("course_code") or ""),
            "course_name": str(vote.get("course_name") or ""),
            "priority": int(vote.get("priority") or 0),
            "credits": int(vote.get("credits") or 0),
        }
        for vote in raw_votes
        if isinstance(vote, dict)
    ]
    if period is None:
        answer = "Tidak ada periode polling mata kuliah pilihan yang sedang aktif saat ini."
    else:
        title = period.get("title") or (
            f"Polling {period.get('academic_year', '')} {period.get('term', '')}"
        ).strip()
        if not votes:
            answer = (
                f"Periode **{title}** sedang aktif, tetapi Anda belum memilih "
                "mata kuliah pilihan pada periode ini."
            )
        else:
            answer = (
                f"Anda sudah memilih **{len(votes)} mata kuliah pilihan** pada "
                f"periode **{title}**."
            )
    widget = {
        "type": "polling_votes",
        "data": {
            "period": (
                {
                    "period_id": str(period.get("period_id") or ""),
                    "title": str(period.get("title") or ""),
                    "academic_year": str(period.get("academic_year") or ""),
                    "term": str(period.get("term") or ""),
                    "target_semester_type": str(
                        period.get("target_semester_type") or period.get("term") or ""
                    ),
                    "end_date": str(period.get("end_date") or ""),
                    "max_votes_per_student": int(
                        period.get("max_votes_per_student") or 0
                    ),
                }
                if period is not None
                else None
            ),
            "votes": votes,
        },
    }
    return answer, "PERSONAL_POLLING", widget


def _format_active_plan(
    context: dict[str, Any],
    profile: dict[str, Any],
) -> tuple[str, str, dict[str, Any]]:
    raw_plan = context.get("active_plan")
    plan = _as_dict(raw_plan) if raw_plan else None
    if plan is None:
        return (
            "Anda belum memiliki rencana studi aktif yang tersimpan di Degree Planner.",
            "PERSONAL_PLAN",
            {"type": "active_plan", "data": {"plan": None}},
        )
    items = [
        {
            "code": str(item.get("code") or ""),
            "name": str(item.get("name") or ""),
            "credits": int(item.get("credits") or 0),
            "semester": int(item.get("semester") or 0),
            "type": str(item.get("type") or "Wajib"),
            "parity": str(item.get("parity") or ""),
            "planning_status": str(item.get("planning_status") or "planned"),
        }
        for item in (plan.get("items") or [])
        if isinstance(item, dict)
    ]
    total_credits = sum(item["credits"] for item in items)
    stats = _as_dict(context.get("stats"))
    current_semester = int(
        stats.get("current_semester") or profile.get("semester_saat_ini") or 1
    )
    target_semester = int(
        plan.get("target_graduation_semester")
        or profile.get("target_kelulusan_semester")
        or 8
    )
    focus_tracks = profile.get("minat_fokus") or []
    if not isinstance(focus_tracks, list):
        focus_tracks = []
    plan_data = {
        "id": str(plan.get("id") or ""),
        "name": str(plan.get("name") or "Rencana Studi Aktif"),
        "status": str(plan.get("status") or "active"),
        "program_studi": str(
            profile.get("program_studi") or "Teknologi Sains Data"
        ),
        "current_semester": current_semester,
        "target_semester": target_semester,
        "total_credits": total_credits,
        "focus_tracks": [str(item) for item in focus_tracks],
        "items": items,
    }
    if items:
        answer = (
            f"Rencana studi aktif Anda adalah **{plan_data['name']}** dengan "
            f"**{len(items)} mata kuliah ({total_credits} SKS)** dan target lulus "
            f"Semester {target_semester}."
        )
    else:
        answer = (
            f"Rencana studi aktif Anda adalah **{plan_data['name']}**, tetapi belum "
            "berisi mata kuliah."
        )
    return answer, "PERSONAL_PLAN", {"type": "active_plan", "data": {"plan": plan_data}}


def build_personal_response(
    intent: str,
    personal_context: dict[str, Any] | None,
    profile: dict[str, Any] | None = None,
) -> tuple[str, str, dict[str, Any] | None]:
    context = personal_context or {}
    student_profile = profile or {}
    if intent == "sks_summary":
        return _format_sks_summary(context, student_profile)
    if intent == "weekly_schedule":
        return _format_weekly_schedule(context)
    if intent == "polling_votes":
        return _format_polling_votes(context)
    if intent == "active_plan":
        return _format_active_plan(context, student_profile)
    return "Data personal belum dapat ditampilkan.", "GENERAL", None
