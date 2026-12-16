"""
Pydantic Schemas untuk REST API Chatbot FTMM COMPASS.
Kompatibel 100% dengan kontrak frontend di ~/project/ftmm-compass-ui/src/pages/Chatbot.tsx.
"""

from typing import Annotated, Any, Literal
from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    field: str | None = None
    message: str
    code: str = "invalid_input"


class ErrorPayload(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] = Field(default_factory=list)


class ApiErrorResponse(BaseModel):
    error: ErrorPayload


class PaginationMeta(BaseModel):
    total: int
    page: int
    per_page: int
    total_pages: int


class PaginationLinks(BaseModel):
    self: str
    next: str | None = None
    prev: str | None = None
    first: str | None = None
    last: str | None = None


class StudentProfile(BaseModel):
    program_studi: str | None = None
    semester_saat_ini: int | None = None
    riwayat_matkul_lulus: list[str] = Field(default_factory=list)
    minat_fokus: list[str] = Field(default_factory=list)
    target_kelulusan_semester: int = 8
    maks_sks_per_semester: int = 24
    ips_terakhir: float | None = Field(None, ge=0.0, le=4.0)
    ipk: float | None = Field(None, ge=0.0, le=4.0)
    sks_lulus: int | None = Field(None, ge=0, le=160)
    is_confirmed_by_user: bool = False


class DegreePlanSummary(BaseModel):
    program_studi: str
    current_semester: int
    target_semester: int
    total_credits: int
    focus_tracks: list[str] = Field(default_factory=list)
    note: str | None = None


class DegreePlanPayload(BaseModel):
    action: Literal["APPLY_DEGREE_PLAN"] = "APPLY_DEGREE_PLAN"
    summary: DegreePlanSummary
    plan: dict[int, list[dict[str, Any]]] = Field(default_factory=dict)


class PersonalStats(BaseModel):
    sks_completed: int = 0
    sks_target: int = 144
    completion_percentage: float = 0.0
    current_semester: int = 1
    courses_planned: int = 0
    sks_planned: int = 0
    gpa: float = 0.0
    predicate: str = ""


class PersonalPlanItem(BaseModel):
    code: str = ""
    name: str = ""
    credits: int = 0
    semester: int = 0
    type: str = "Wajib"
    parity: str = ""
    planning_status: str = "planned"


class PersonalActivePlan(BaseModel):
    id: str = ""
    name: str = ""
    status: str = "active"
    target_graduation_semester: int | None = None
    items: list[PersonalPlanItem] = Field(default_factory=list)


class PersonalPollingPeriod(BaseModel):
    period_id: str = ""
    title: str = ""
    academic_year: str = ""
    term: str = ""
    target_semester_type: str = ""
    end_date: str = ""
    max_votes_per_student: int = 0


class PersonalPollingVote(BaseModel):
    course_code: str = ""
    course_name: str = ""
    priority: int = 0
    credits: int = 0


class PersonalScheduleItem(BaseModel):
    course_code: str = ""
    course_name: str = ""
    credits: int = 0
    day: str = ""
    day_of_week: int = 0
    start_time: str = ""
    end_time: str = ""
    room: str = ""
    lecturer: str | None = None
    class_name: str | None = None
    schedule_state: str = "draft"


class PersonalContext(BaseModel):
    stats: PersonalStats | None = None
    active_plan: PersonalActivePlan | None = None
    polling_period: PersonalPollingPeriod | None = None
    polling_votes: list[PersonalPollingVote] = Field(default_factory=list)
    schedule_status: str | None = None
    schedule: list[PersonalScheduleItem] = Field(default_factory=list)


class SksSummaryWidgetData(BaseModel):
    sks_completed: int = 0
    sks_target: int = 144
    completion_percentage: float = 0.0
    sks_planned: int = 0
    courses_planned: int = 0
    current_semester: int = 1
    gpa: float = 0.0
    predicate: str = ""


class SksSummaryWidget(BaseModel):
    type: Literal["sks_summary"] = "sks_summary"
    data: SksSummaryWidgetData


class WeeklyScheduleWidgetItem(BaseModel):
    course_code: str = ""
    course_name: str = ""
    credits: int = 0
    day: str = ""
    day_of_week: int = 0
    start_time: str = ""
    end_time: str = ""
    room: str = ""
    lecturer: str | None = None
    class_name: str | None = None
    schedule_state: str = "draft"


class WeeklyScheduleWidgetData(BaseModel):
    schedule_status: str = ""
    items: list[WeeklyScheduleWidgetItem] = Field(default_factory=list)


class WeeklyScheduleWidget(BaseModel):
    type: Literal["weekly_schedule"] = "weekly_schedule"
    data: WeeklyScheduleWidgetData


class PollingVotesWidgetData(BaseModel):
    period: PersonalPollingPeriod | None = None
    votes: list[PersonalPollingVote] = Field(default_factory=list)


class PollingVotesWidget(BaseModel):
    type: Literal["polling_votes"] = "polling_votes"
    data: PollingVotesWidgetData


class ActivePlanWidgetInfo(BaseModel):
    id: str = ""
    name: str = ""
    status: str = "active"
    program_studi: str = ""
    current_semester: int = 1
    target_semester: int = 8
    total_credits: int = 0
    focus_tracks: list[str] = Field(default_factory=list)
    items: list[PersonalPlanItem] = Field(default_factory=list)


class ActivePlanWidgetData(BaseModel):
    plan: ActivePlanWidgetInfo | None = None


class ActivePlanWidget(BaseModel):
    type: Literal["active_plan"] = "active_plan"
    data: ActivePlanWidgetData


WidgetPayload = Annotated[
    SksSummaryWidget
    | WeeklyScheduleWidget
    | PollingVotesWidget
    | ActivePlanWidget,
    Field(discriminator="type"),
]


class ChatMessageItem(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str = Field(default="", min_length=0, max_length=8000, description="Isi teks pesan riwayat.")


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="Pesan input mahasiswa (minimal 1 karakter, maksimal 4.000 karakter).",
    )
    history: list[ChatMessageItem] = Field(
        default_factory=list,
        max_length=50,
        description="Riwayat percakapan sebelumnya (maksimal 50 pesan).",
    )
    student_profile: StudentProfile = Field(default_factory=StudentProfile)
    personal_context: PersonalContext | None = None
    session_id: str | None = Field(
        default=None,
        max_length=128,
        description="Identitas unik sesi percakapan (opsional, maksimal 128 karakter).",
    )


class ChatResponse(BaseModel):
    reply: str
    updated_profile: StudentProfile
    action_type: str = "GENERAL"  # "NEED_INFO" | "INFO_CONFIRMED" | "PLAN_GENERATED" | "GENERAL"
    plan_payload: DegreePlanPayload | None = None
    widget_payload: WidgetPayload | None = None
    routing_mode: str = "HYBRID"
    latency_ms: float = 0.0


class BonsaiHealthDetail(BaseModel):
    online: bool
    host: str
    default_model: str


class OllamaHealthDetail(BaseModel):
    online: bool
    host: str
    default_model: str

class NineRouterHealthDetail(BaseModel):
    online: bool
    host: str
    default_model: str


class OpenCodeHealthDetail(BaseModel):
    online: bool
    base_url: str
    models_url: str
    default_model: str



class HealthResponse(BaseModel):
    status: str = "healthy"
    service: str = "FTMM COMPASS Chatbot Backend"
    active_backend: str = "bonsai"
    bonsai_online: bool = False
    ollama_online: bool = True
    nine_router_online: bool = False
    opencode_online: bool = False
    generator_model: str = "bonsai-2-4b"
    embedding_model: str = "nomic-embed-text-v2-moe"
    default_model: str = "bonsai-2-4b"
    bonsai: BonsaiHealthDetail | None = None
    ollama: OllamaHealthDetail | None = None
    nine_router: NineRouterHealthDetail | None = None
    opencode: OpenCodeHealthDetail | None = None


class CourseItem(BaseModel):
    id: str
    code: str | None = None
    name: str
    credits: int = 3
    semester: int = 1
    type: Literal["Wajib", "Pilihan"] = "Pilihan"
    parity: Literal["odd", "even"] = "odd"
    desc: str = ""
    program: str
    prerequisites: list[str] = Field(default_factory=list)


class CourseCatalogResponse(BaseModel):
    program_studi: str | None = None
    total_courses: int
    programs: list[str]
    courses: list[CourseItem]


class PaginatedCourseResponse(BaseModel):
    data: list[CourseItem]
    meta: PaginationMeta
    links: PaginationLinks
    program_studi: str | None = None

class PlanValidationRequest(BaseModel):
    plan: dict[int, list[dict[str, Any]]] = Field(
        default_factory=dict,
        description="Rancangan mata kuliah semester 1-8 hasil plotting mahasiswa atau AI.",
    )
    riwayat_matkul_lulus: list[str] = Field(
        default_factory=list,
        description="Daftar nama/kode mata kuliah yang telah diselesaikan mahasiswa.",
    )
    maks_sks_per_semester: int = Field(
        default=24,
        description="Batas beban SKS maksimum yang diperbolehkan.",
    )
    program_studi: str | None = Field(
        default=None,
        description="Program studi mahasiswa untuk filter validasi kurikulum spesifik.",
    )


class PlanValidationResponse(BaseModel):
    is_valid: bool
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    total_sks_planned: int = 0
    details_per_semester: dict[int, dict[str, Any]] = Field(default_factory=dict)


class CourseSearchItem(BaseModel):
    id: str
    code: str | None = None
    name: str
    credits: int
    semester: int
    type: Literal["Wajib", "Pilihan"]
    parity: Literal["odd", "even"]
    desc: str = ""
    program: str
    prerequisites: list[str] = Field(default_factory=list)
    score: float = 0.0


class CourseSearchResponse(BaseModel):
    query: str
    program_studi: str | None = None
    total_hits: int
    results: list[CourseSearchItem]
