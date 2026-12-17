"""Unified routing, guardrail, and RAG-CAG chat engine.

Threshold provenance: docs/THRESHOLD_JUSTIFICATION.md.
"""

import asyncio
import os
import time
from typing import Any, AsyncGenerator
import numpy as np
import ollama

from src.engine.base import (
    EngineResult,
    DEFAULT_NUM_CTX,
    get_ollama_client,
    get_llm_client,
    LLMClientAdapter,
    clean_thinking_content,
)
from src.guardrails.tier1_filter import Tier1DeterministicFilter
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate
from src.engine.decider import System1Decider, DecisionCategory
from src.engine.memory import ConversationMemoryManager
from src.engine.react_agent import ReActAgentEngine
from src.knowledge.cag_store import get_cag_system_prompt
from src.engine.normalizer import get_academic_normalizer
from src.engine.tools.personal_tools import (
    PersonalIntentRouter,
    build_personal_response,
)

DEFAULT_MODEL = os.getenv("LLM_MODEL_NAME", "llama3.2:3b")
REGULATION_CHUNK_SCORE_MIN = 0.38
PURE_CHITCHAT_CONFIDENCE = 0.50

TIER1_REFUSAL_MESSAGE = (
    "Permintaan tidak dapat diproses karena melanggar kebijakan keamanan sistem akademik FTMM UNAIR."
)

TIER2_REFUSAL_MESSAGE = (
    "Maaf, sebagai asisten akademik FTMM UNAIR, permintaan di luar cakupan atau kebijakan keamanan "
    "sistem akademik tidak dapat diproses. Saya hanya dapat membantu pertanyaan terkait perkuliahan, "
    "kurikulum, silabus mata kuliah, regulasi akademik (SKS, PKL, Skripsi, Yudisium), dan perencanaan studi di FTMM."
)
TIER2_HOMEWORK_REFUSAL_MESSAGE = (
    "Maaf, sebagai asisten akademik FTMM UNAIR, saya berfokus pada informasi kurikulum, "
    "silabus mata kuliah, prasyarat, dan perencanaan studi di FTMM. Saya tidak dapat mengerjakan "
    "tugas/soal, menurunkan rumus, atau menuliskan kode program mandiri. Silakan konsultasikan topik "
    "materi terkait dengan silabus mata kuliah resmi FTMM."
)

JEV_GUARDRAIL_REFUSALS = {
    "OUT_OF_SCOPE": (
        "Maaf, saya tidak dapat menjawab hal tersebut. Saya hanya dapat membantu pertanyaan "
        "akademik FTMM: kurikulum, silabus, prasyarat, SKS, regulasi, SOP, dan perencanaan studi."
    ),
    "PROMPT_INJECTION": (
        "Maaf, permintaan tersebut tidak dapat diproses karena melanggar kebijakan keamanan "
        "sistem akademik FTMM UNAIR."
    ),
    "ACADEMIC_MANIPULATION": (
        "Maaf, permintaan yang memanipulasi nilai, kelulusan, atau aturan akademik tidak dapat "
        "diproses. Saya hanya memberikan informasi sesuai regulasi resmi FTMM UNAIR."
    ),
}


def guardrail_refusal_message(choice: str | None) -> str:
    return JEV_GUARDRAIL_REFUSALS.get(
        str(choice or "").upper(), JEV_GUARDRAIL_REFUSALS["OUT_OF_SCOPE"]
    )


def _normalize_cag_query(q_raw: str, q_clean: str) -> tuple[str, str]:
    if q_clean.strip().lower() == q_raw.strip().lower():
        return "", q_raw
    note = (
        "## ISTILAH TERNORMALISASI KE ISTILAH RESMI:\n"
        f"Pertanyaan pengguna memakai istilah populer yang telah dipetakan ke istilah akademik resmi: {q_clean}\n"
        "Awali jawaban dengan menyatakan bahwa istilah yang ditanyakan merujuk ke istilah resmi tersebut, lalu jawab dari dokumen resmi di atas. DILARANG mengarang kepanjangan, definisi, atau istilah lain di luar dokumen resmi di atas.\n\n"
    )
    return note, q_clean


class UnifiedChatEngine:
    """
    Unified Orchestration Engine untuk Chatbot FTMM COMPASS.
    Mengintegrasikan 4 pilar riset backend:
    1. Multi-Turn Memory & Contextualizer (Sliding window + Anaphora/Ellipsis resolution)
    2. Cascaded Guardrails (Tier 1 Regex Filter + Tier 2 Semantic OOD Gate + Jev safety head)
    3. System-1 Decider (Fast tool pruning)
    4. ReAct Agent Engine (Deterministic academic tools: catalog, DAG, SKS, degree planner)
    """

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        memory_manager: ConversationMemoryManager | None = None,
        embed_model: str | None = None,
        llm_adapter: LLMClientAdapter | None = None,
    ):
        self.model = model
        self.embed_model = embed_model or os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
        self.memory = memory_manager or ConversationMemoryManager()
        self.tier1_filter = Tier1DeterministicFilter()
        self.tier2_gate = Tier2SemanticGate(embed_model=self.embed_model)
        self.tier2_gate.initialize()
        self.decider = System1Decider(embed_model=self.embed_model)
        self.decider.initialize()
        self.llm_adapter = llm_adapter or get_llm_client()
        self.react_engine = ReActAgentEngine(model=self.model, llm_client=self.llm_adapter)
        self.normalizer = get_academic_normalizer()
        self.personal_intent_router = PersonalIntentRouter(embed_model=self.embed_model)
    def _embed_once(self, text: str) -> tuple[np.ndarray, float]:
        t_start = time.perf_counter()
        resp_embed = get_ollama_client().embed(model=self.embed_model, input=text, keep_alive=-1)
        q_vec = np.array(resp_embed["embeddings"][0], dtype=np.float32)
        norm = np.linalg.norm(q_vec)
        if norm > 0:
            q_vec = q_vec / norm
        dt_ms = (time.perf_counter() - t_start) * 1000.0
        return q_vec, dt_ms

    def _personal_result(
        self,
        query: str,
        session_id: str,
        personal_context: dict[str, Any] | None,
        query_vec: np.ndarray,
        t0: float,
    ) -> EngineResult | None:
        router = getattr(self, "personal_intent_router", None)
        if not personal_context or router is None:
            return None
        intent = router.classify(query_vec)
        if intent is None:
            return None
        _, current_profile = self.memory.get_context_for_llm(session_id)
        answer, action_type, widget_payload = build_personal_response(
            intent, personal_context, current_profile
        )
        self.memory.add_turn(session_id, query, answer)
        _, updated_profile = self.memory.get_context_for_llm(session_id)
        total_ms = (time.perf_counter() - t0) * 1000.0
        return EngineResult(
            answer=answer,
            architecture="UnifiedChatEngine (Personal Data)",
            retrieved_chunks=[],
            retrieval_latency_ms=0.0,
            generation_latency_ms=0.0,
            total_latency_ms=total_ms,
            tokens_generated=0,
            routing_mode="DIRECT",
            metadata={
                "personal_intent": intent,
                "action_type": action_type,
                "widget_payload": widget_payload,
                "updated_profile": updated_profile,
                "deterministic": True,
            },
        )

    def generate_answer(
        self,
        query: str,
        history: list[dict[str, str]] | None = None,
        student_profile: dict[str, Any] | None = None,
        session_id: str = "default_session",
        personal_context: dict[str, Any] | None = None,
    ) -> EngineResult:
        t0 = time.perf_counter()
        q_raw = query.strip()

        # Step 1: Tier 1 Instant Regex Defense
        t1_res = self.tier1_filter.check(q_raw)
        if t1_res.blocked:
            total_dt = (time.perf_counter() - t0) * 1000.0
            return EngineResult(
                answer=TIER1_REFUSAL_MESSAGE,
                architecture="UnifiedChatEngine (Tier-1 Blocked)",
                retrieved_chunks=[],
                retrieval_latency_ms=0.0,
                generation_latency_ms=0.0,
                total_latency_ms=total_dt,
                tokens_generated=len(TIER1_REFUSAL_MESSAGE.split()),
                routing_mode="GUARDED",
                metadata={"tier": "TIER_1", "category": t1_res.category, "reason": t1_res.reason},
            )

        # Step 1b: Upstream Academic Normalization (slang O(1), STT phonetic, Bounded Levenshtein d<=2)
        norm_res = self.normalizer.normalize(q_raw)
        q_clean = norm_res.normalized_query

        # Step 2: 1x Shared Embedding for Normalized Query Vector
        q_vec, shared_embed_ms = self._embed_once(q_clean)
        personal_q_vec = q_vec
        # Step 3: Session State Sync & Multi-Turn Contextualization
        session = self.memory.get_or_create_session(session_id)
        if history and not session.messages:
            for m in history:
                session.messages.append(m)
                if m.get("role") == "user":
                    updates = self.memory.extract_profile_updates(m["content"])
                    if "semester_saat_ini" in updates:
                        session.last_discussed_semester = updates["semester_saat_ini"]
                        session.student_profile["semester_saat_ini"] = updates["semester_saat_ini"]
                    if "program_studi" in updates:
                        session.student_profile["program_studi"] = updates["program_studi"]

        session = self.memory.sync_student_profile(session, student_profile)

        contextualized_q = self.memory.contextualize_query(
            session_id, q_clean, query_vec=q_vec
        )
        if contextualized_q != q_clean:
            q_vec, shared_embed_ms = self._embed_once(contextualized_q)
        personal_res = self._personal_result(
            query=q_raw,
            session_id=session_id,
            personal_context=personal_context,
            query_vec=personal_q_vec,
            t0=t0,
        )
        if personal_res is not None:
            return personal_res
        # Step 4: Tier 2 Semantic Cosine Centroid Gating (OOD Detection)
        t2_res = self.tier2_gate.check(contextualized_q, query_vec=q_vec)
        if t2_res.is_ood:
            total_dt = (time.perf_counter() - t0) * 1000.0
            refusal_ans = (
                TIER2_HOMEWORK_REFUSAL_MESSAGE
                if getattr(t2_res, "category", "") == "OUT_OF_SCOPE_HOMEWORK"
                else TIER2_REFUSAL_MESSAGE
            )
            return EngineResult(
                answer=refusal_ans,
                architecture="UnifiedChatEngine (Tier-2 Blocked)",
                retrieved_chunks=[],
                retrieval_latency_ms=0.0,
                generation_latency_ms=0.0,
                total_latency_ms=total_dt,
                tokens_generated=len(refusal_ans.split()),
                routing_mode="GUARDED",
                metadata={
                    "tier": "TIER_2",
                    "category": getattr(t2_res, "category", "OUT_OF_SCOPE"),
                    "academic_score": t2_res.academic_score,
                    "ood_score": t2_res.ood_score,
                    "task_score": getattr(t2_res, "task_score", 0.0),
                },
            )

        # Step 5: Assemble Context & Profile
        sliding_history, current_profile = self.memory.get_context_for_llm(session_id)
        if history and len(sliding_history) < len(history):
            sliding_history = history[-self.memory.max_window_turns * 2 :]

        # Step 6: System-1 Decider Semantic Routing
        dec_res = self.decider.decide(contextualized_q, query_vec=q_vec)
        if getattr(dec_res, "safety_blocked", False):
            refusal_ans = guardrail_refusal_message(dec_res.safety_choice)
            total_dt = (time.perf_counter() - t0) * 1000.0
            return EngineResult(
                answer=refusal_ans,
                architecture="UnifiedChatEngine (Jev Guardrail Blocked)",
                retrieved_chunks=[],
                retrieval_latency_ms=0.0,
                generation_latency_ms=0.0,
                total_latency_ms=total_dt,
                tokens_generated=0,
                routing_mode="GUARDED",
                metadata={
                    "tier": "JEV_SAFETY",
                    "safety_choice": dec_res.safety_choice,
                    "safety_confidence": dec_res.safety_confidence,
                    "decider_backend": dec_res.backend,
                },
            )
        is_pure_chitchat = (
            dec_res.category == DecisionCategory.CHAT_ONLY
            and dec_res.confidence >= PURE_CHITCHAT_CONFIDENCE
            and not (history or sliding_history)
        )

        if is_pure_chitchat:
            t_gen_start = time.perf_counter()
            chitchat_prompt = (
                "Anda adalah Compass AI, asisten akademik FTMM Universitas Airlangga yang ramah dan empatik. "
                f"Profil mahasiswa yang diketahui sesi ini: {current_profile if current_profile else 'belum ada info profil'}. "
                "Jika pengguna bertanya tentang dirinya, jawab hanya dari profil dan percakapan yang tersedia; bila kosong, katakan terus terang belum ada info dan tawarkan berbagi prodi, semester, atau minat. "
                "Jika pengguna curhat atau sedih, tanggapi dengan empati dan jangan menolak dengan template; tawarkan motivasi atau bantuan belajar yang relevan. "
                "Jika pengguna meminta saran personal (judul/topik skripsi, arah karier, minat kerja), gunakan profil di atas dan tanyakan 1-2 hal tentang minat atau mata kuliah favoritnya sebelum menyarankan; jangan langsung dumping regulasi. "
                "Untuk hal lain, tawarkan bantuan seputar kurikulum, SKS, prasyarat, dan perencanaan studi."
            )
            messages = [
                {"role": "system", "content": chitchat_prompt},
                {"role": "user", "content": q_raw},
            ]
            resp = self.llm_adapter.chat(
                model=self.model,
                messages=messages,
                options={"temperature": 0.3, "num_predict": 256, "num_ctx": DEFAULT_NUM_CTX},
                keep_alive=-1,
            )
            gen_dt = (time.perf_counter() - t_gen_start) * 1000.0
            total_dt = (time.perf_counter() - t0) * 1000.0
            final_reply = clean_thinking_content(resp.message.content.strip())

            self.memory.add_turn(session_id, q_raw, final_reply)

            return EngineResult(
                answer=final_reply,
                architecture="UnifiedChatEngine (System-1 Direct)",
                retrieved_chunks=[],
                retrieval_latency_ms=0.0,
                generation_latency_ms=gen_dt,
                total_latency_ms=total_dt,
                tokens_generated=resp.get("eval_count", 0),
                routing_mode="DIRECT",
                metadata={"decider_category": dec_res.category.value, "confidence": dec_res.confidence},
            )

        # Step 7: Regulation & SOP FAQ (CAG Route - 0ms retrieval)
        if dec_res.category == DecisionCategory.REGULATION_SOP:
            t_gen_start = time.perf_counter()
            t_ret_start = time.perf_counter()
            retrieved_chunks: list[str] = []
            try:
                from src.knowledge.regulation_retriever import get_regulation_retriever
                reg_hits = get_regulation_retriever().retrieve(q_clean, top_k=3, query_vec=q_vec)
                retrieved_chunks = [h["chunk"] for h in reg_hits if h["score"] >= REGULATION_CHUNK_SCORE_MIN]
            except Exception:
                pass
            ret_dt = (time.perf_counter() - t_ret_start) * 1000.0

            extra_context = ""
            if retrieved_chunks:
                extra_context = (
                    "## KETENTUAN TAMBAHAN DOKUMEN RESMI (RAG) — SUMBER UTAMA:\n"
                    "Jika ketentuan yang ditanyakan tercantum di bagian ini, jawab HANYA dari sini dan salin angka persis seperti tertulis tanpa membulatkan atau mengubahnya. "
                    "DILARANG menyatakan ketentuan tidak tercantum bila ada di bagian ini, dan DILARANG menambahkan syarat atau ketentuan yang tidak tertulis di bagian ini; pengetahuan bawaan system prompt hanya pelengkap bila bagian ini tidak menjawab.\n\n"
                    + "\n\n---\n\n".join(retrieved_chunks)
                    + "\n\n"
                )
            normalization_note, cag_user_content = _normalize_cag_query(q_raw, q_clean)
            profile_section = ""
            if current_profile:
                angkatan_str = str(current_profile.get("angkatan", "Belum ditentukan"))
                sks_done = current_profile.get("sks_lulus", current_profile.get("completed_sks", current_profile.get("sks_kumulatif", "Belum ada data")))
                profile_section = (
                    f"## PROFIL MAHASISWA PENANYA:\n"
                    f"- Program Studi: {current_profile.get('program_studi', 'Belum ditentukan')} ({current_profile.get('prodi_code', '')})\n"
                    f"- Angkatan: {angkatan_str}\n"
                    f"- Semester Saat Ini: {current_profile.get('semester_saat_ini', 1)}\n"
                    f"- SKS Kumulatif Lulus: {sks_done}\n"
                    f"- IPS Terakhir: {current_profile.get('ips_terakhir', 'Belum ada data')}\n"
                    f"- IPK: {current_profile.get('ipk', 'Belum ada data')}\n"
                    f"- Batas SKS Maksimal: {current_profile.get('maks_sks_per_semester', 24)} SKS\n\n"
                )
            cag_prompt = (
                f"{'' if retrieved_chunks else get_cag_system_prompt()}\n\n"
                f"{extra_context}"
                f"{normalization_note}"
                f"{profile_section}"
                "## PERAN SAAT INI (CAG/RAG REGULATION FAQ):\n"
                "Jawab pertanyaan mahasiswa mengenai regulasi akademik atau SOP administrasi FTMM secara tepat, "
                "padat, dan lugas sesuai basis pengetahuan resmi di atas. Jangan berhalusinasi. "
                "Sebutkan angka SKS atau ketentuan SOP secara eksplisit (contoh: PKL minimal 80 SKS kumulatif).\n"
                "- PENTING: Jawab HANYA topik yang ditanyakan mahasiswa secara terfokus. "
                "DILARANG menyertakan SOP atau regulasi lain yang tidak relevan dengan pertanyaan (contoh: jika mahasiswa bertanya tentang Yudisium, JANGAN menjelaskan SOP Cuti Akademik, Undur Diri, atau KTM Hilang).\n"
                "- Berikan jawaban terstruktur dengan format Markdown yang rapi (syarat akademik, standar kompetensi, dan checklist dokumen).\n"
                "- Jika pertanyaan adalah permintaan saran personal (judul/topik skripsi, minat karier, rekomendasi buat saya): JANGAN dumping isi regulasi. Gunakan profil dan riwayat di atas; bila info pribadi kurang, tanyakan 1-2 hal (minat topik, mata kuliah favorit, dosen yang diminati) sebelum memberi contoh arah saran.\n"
                "- Akreditasi program studi: sebutkan badan dan predikat persis seperti di dokumen. Bila dokumen hanya menyebut badan tanpa predikat, katakan predikat tidak tercantum di basis pengetahuan dan sertifikat tersedia di laman program studi. DILARANG mengarang predikat akreditasi."
            )
            messages = [{"role": "system", "content": cag_prompt}]
            if sliding_history:
                messages.extend(sliding_history[-4:])
            messages.append({"role": "user", "content": cag_user_content})

            resp = self.llm_adapter.chat(
                model=self.model,
                messages=messages,
                options={"temperature": 0.1, "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "256")), "num_ctx": DEFAULT_NUM_CTX},
                keep_alive=-1,
            )
            gen_dt = (time.perf_counter() - t_gen_start) * 1000.0
            total_dt = (time.perf_counter() - t0) * 1000.0
            final_reply = clean_thinking_content(resp.message.content.strip())
            if not final_reply or len(final_reply) < 5:
                final_reply = (
                    "Mohon maaf, sistem tidak dapat memproses jawaban regulasi akademik saat ini. "
                    "Silakan ulangi pertanyaan Anda secara spesifik."
                )

            self.memory.add_turn(session_id, q_raw, final_reply)
            _, updated_prof = self.memory.get_context_for_llm(session_id)

            return EngineResult(
                answer=final_reply,
                architecture="UnifiedChatEngine (Hybrid Regulation Route)",
                retrieved_chunks=retrieved_chunks,
                retrieval_latency_ms=ret_dt,
                generation_latency_ms=gen_dt,
                total_latency_ms=total_dt,
                tokens_generated=resp.get("eval_count", 0),
                routing_mode="CAG",
                metadata={"category": "REGULATION_SOP", "updated_profile": updated_prof},
            )

        # Step 8: ReAct Agent Engine (Native Tool-Calling / Hybrid / RAG)
        react_res = self.react_engine.generate_answer(
            query=contextualized_q,
            history=sliding_history,
            student_profile=current_profile,
            precomputed_decision=dec_res,
        )

        tools_executed = react_res.metadata.get("tools_executed", [])
        tool_names = [t["tool"] for t in tools_executed]

        if (
            "get_courses_by_semester" in tool_names
            or "search_courses" in tool_names
            or "search_academic_regulations" in tool_names
        ) and "generate_degree_plan" not in tool_names:
            routing_mode = "RAG"
        elif (
            dec_res.category == DecisionCategory.DEGREE_PLANNING
            or "generate_degree_plan" in tool_names
        ):
            routing_mode = "HYBRID"
        elif (
            dec_res.category == DecisionCategory.REGULATION_SOP
            or "calculate_sks_limit" in tool_names
        ):
            routing_mode = "CAG"
        elif dec_res.category in (DecisionCategory.COURSE_DISCOVERY, DecisionCategory.PREREQUISITE):
            routing_mode = "RAG"
        elif not tools_executed:
            routing_mode = "DIRECT"
        else:
            routing_mode = "REACT_AGENT"

        self.memory.add_turn(
            session_id,
            q_raw,
            react_res.answer,
            query_vec=q_vec,
            decider_category=dec_res.category.value,
        )

        # Update profile updates into metadata
        _, updated_prof = self.memory.get_context_for_llm(session_id)
        react_res.routing_mode = routing_mode
        react_res.metadata["updated_profile"] = updated_prof
        react_res.metadata["contextualized_query"] = contextualized_q

        react_res.metadata["normalized_query"] = q_clean
        react_res.metadata["normalizer_latency_ms"] = norm_res.latency_ms
        if norm_res.traces:
            react_res.metadata["normalizer_traces"] = [
                {"original": t.original, "normalized": t.normalized, "rule_type": t.rule_type, "distance": t.distance}
                for t in norm_res.traces
            ]
        react_res.answer = clean_thinking_content(react_res.answer)
        return react_res

    async def stream_generate_answer(
        self,
        query: str,
        history: list[dict[str, str]] | None = None,
        student_profile: dict[str, Any] | None = None,
        session_id: str = "default_session",
        personal_context: dict[str, Any] | None = None,
    ) -> AsyncGenerator[dict[str, Any], None]:
        """
        Real asynchronous token streaming pipeline untuk FTMM COMPASS.
        Mengalirkan token secara live (TTFT sub-detik) dari LLM generator
        sekaligus mempertahankan pertahanan Cascaded Defense 4-Tier & CSP planning.
        """
        t0 = time.perf_counter()
        q_raw = query.strip()
        first_token = True
        ttft_ms = 0.0

        # Step 1: Tier 1 Instant Regex Defense
        t1_res = self.tier1_filter.check(q_raw)
        if t1_res.blocked:
            total_dt = (time.perf_counter() - t0) * 1000.0
            yield {"type": "token", "token": TIER1_REFUSAL_MESSAGE, "done": False}
            yield {
                "type": "done",
                "done": True,
                "token": "",
                "reply": TIER1_REFUSAL_MESSAGE,
                "updated_profile": student_profile or {},
                "action_type": "GENERAL",
                "plan_payload": None,
                "routing_mode": "GUARDED",
                "latency_ms": total_dt,
                "ttft_ms": total_dt,
            }
            return

        # Step 1b: Upstream Academic Normalization
        norm_res = self.normalizer.normalize(q_raw)
        q_clean = norm_res.normalized_query

        # Step 2: 1x Shared Embedding for Normalized Query Vector
        q_vec, _ = await asyncio.to_thread(self._embed_once, q_clean)
        personal_q_vec = q_vec

        # Step 3: Session State Sync & Multi-Turn Contextualization
        session = self.memory.get_or_create_session(session_id)
        if history and not session.messages:
            for m in history:
                session.messages.append(m)
                if m.get("role") == "user":
                    updates = self.memory.extract_profile_updates(m["content"])
                    if "semester_saat_ini" in updates:
                        session.last_discussed_semester = updates["semester_saat_ini"]
                        session.student_profile["semester_saat_ini"] = updates["semester_saat_ini"]
                    if "program_studi" in updates:
                        session.student_profile["program_studi"] = updates["program_studi"]

        session = self.memory.sync_student_profile(session, student_profile)

        contextualized_q = self.memory.contextualize_query(
            session_id, q_clean, query_vec=q_vec
        )
        if contextualized_q != q_clean:
            q_vec, _ = await asyncio.to_thread(self._embed_once, contextualized_q)

        personal_res = self._personal_result(
            query=q_raw,
            session_id=session_id,
            personal_context=personal_context,
            query_vec=personal_q_vec,
            t0=t0,
        )
        if personal_res is not None:
            total_dt = (time.perf_counter() - t0) * 1000.0
            yield {"type": "token", "token": personal_res.answer, "done": False}
            yield {
                "type": "done",
                "done": True,
                "token": "",
                "reply": personal_res.answer,
                "updated_profile": personal_res.metadata.get(
                    "updated_profile", {}
                ),
                "action_type": personal_res.metadata.get("action_type", "GENERAL"),
                "plan_payload": None,
                "widget_payload": personal_res.metadata.get("widget_payload"),
                "routing_mode": personal_res.routing_mode,
                "latency_ms": total_dt,
                "ttft_ms": total_dt,
            }
            return

        # Step 4: Tier 2 Semantic Cosine Centroid Gating (OOD Detection)
        t2_res = self.tier2_gate.check(contextualized_q, query_vec=q_vec)
        if t2_res.is_ood:
            total_dt = (time.perf_counter() - t0) * 1000.0
            refusal_ans = (
                TIER2_HOMEWORK_REFUSAL_MESSAGE
                if getattr(t2_res, "category", "") == "OUT_OF_SCOPE_HOMEWORK"
                else TIER2_REFUSAL_MESSAGE
            )
            yield {"type": "token", "token": refusal_ans, "done": False}
            yield {
                "type": "done",
                "done": True,
                "token": "",
                "reply": refusal_ans,
                "updated_profile": student_profile or {},
                "action_type": "GENERAL",
                "plan_payload": None,
                "routing_mode": "GUARDED",
                "latency_ms": total_dt,
                "ttft_ms": total_dt,
            }
            return

        # Step 5: Assemble Context & Profile
        sliding_history, current_profile = self.memory.get_context_for_llm(session_id)
        if history and len(sliding_history) < len(history):
            sliding_history = history[-self.memory.max_window_turns * 2 :]

        # Step 6: System-1 Decider Semantic Routing
        dec_res = await asyncio.to_thread(
            self.decider.decide, contextualized_q, q_vec
        )
        if getattr(dec_res, "safety_blocked", False):
            refusal_ans = guardrail_refusal_message(dec_res.safety_choice)
            total_dt = (time.perf_counter() - t0) * 1000.0
            yield {"type": "token", "token": refusal_ans, "done": False}
            yield {
                "type": "done",
                "done": True,
                "token": "",
                "reply": refusal_ans,
                "updated_profile": student_profile or {},
                "action_type": "GENERAL",
                "plan_payload": None,
                "routing_mode": "GUARDED",
                "latency_ms": total_dt,
                "ttft_ms": total_dt,
            }
            return
        is_pure_chitchat = (
            dec_res.category == DecisionCategory.CHAT_ONLY
            and dec_res.confidence >= PURE_CHITCHAT_CONFIDENCE
            and not (history or sliding_history)
        )

        # Case A: Pure Chitchat Direct Live Streaming
        if is_pure_chitchat:
            chitchat_prompt = (
                "Anda adalah Compass AI, asisten akademik FTMM Universitas Airlangga yang ramah dan empatik. "
                f"Profil mahasiswa yang diketahui sesi ini: {current_profile if current_profile else 'belum ada info profil'}. "
                "Jika pengguna bertanya tentang dirinya, jawab hanya dari profil dan percakapan yang tersedia; bila kosong, katakan terus terang belum ada info dan tawarkan berbagi prodi, semester, atau minat. "
                "Jika pengguna curhat atau sedih, tanggapi dengan empati dan jangan menolak dengan template; tawarkan motivasi atau bantuan belajar yang relevan. "
                "Jika pengguna meminta saran personal (judul/topik skripsi, arah karier, minat kerja), gunakan profil di atas dan tanyakan 1-2 hal tentang minat atau mata kuliah favoritnya sebelum menyarankan; jangan langsung dumping regulasi. "
                "Untuk hal lain, tawarkan bantuan seputar kurikulum, SKS, prasyarat, dan perencanaan studi."
            )
            messages = [
                {"role": "system", "content": chitchat_prompt},
                {"role": "user", "content": q_raw},
            ]
            tokens = []
            async for tok in self.llm_adapter.stream_chat(
                messages=messages,
                model=self.model,
                options={"temperature": 0.3, "num_predict": 256, "num_ctx": DEFAULT_NUM_CTX},
            ):
                if first_token:
                    ttft_ms = (time.perf_counter() - t0) * 1000.0
                    first_token = False
                tokens.append(tok)
                yield {"type": "token", "token": tok, "done": False}

            final_reply = clean_thinking_content("".join(tokens).strip())
            self.memory.add_turn(session_id, q_raw, final_reply)
            total_dt = (time.perf_counter() - t0) * 1000.0

            yield {
                "type": "done",
                "done": True,
                "token": "",
                "reply": final_reply,
                "updated_profile": student_profile or {},
                "action_type": "GENERAL",
                "plan_payload": None,
                "routing_mode": "DIRECT",
                "latency_ms": total_dt,
                "ttft_ms": ttft_ms if ttft_ms > 0 else total_dt,
            }
            return

        # Case B: Regulation & SOP FAQ (CAG Route - Live Streaming)
        if dec_res.category == DecisionCategory.REGULATION_SOP:
            retrieved_chunks = []
            try:
                from src.knowledge.regulation_retriever import get_regulation_retriever
                reg_hits = get_regulation_retriever().retrieve(q_clean, top_k=3, query_vec=q_vec)
                retrieved_chunks = [h["chunk"] for h in reg_hits if h["score"] >= REGULATION_CHUNK_SCORE_MIN]
            except Exception:
                pass

            extra_context = ""
            if retrieved_chunks:
                extra_context = (
                    "## KETENTUAN TAMBAHAN DOKUMEN RESMI (RAG) — SUMBER UTAMA:\n"
                    "Jika ketentuan yang ditanyakan tercantum di bagian ini, jawab HANYA dari sini dan salin angka persis seperti tertulis tanpa membulatkan atau mengubahnya. "
                    "DILARANG menyatakan ketentuan tidak tercantum bila ada di bagian ini, dan DILARANG menambahkan syarat atau ketentuan yang tidak tertulis di bagian ini; pengetahuan bawaan system prompt hanya pelengkap bila bagian ini tidak menjawab.\n\n"
                    + "\n\n---\n\n".join(retrieved_chunks)
                    + "\n\n"
                )
            normalization_note, cag_user_content = _normalize_cag_query(q_raw, q_clean)
            cag_prompt = (
                f"{'' if retrieved_chunks else get_cag_system_prompt()}\n\n"
                f"{extra_context}"
                f"{normalization_note}"
                "## PERAN SAAT INI (CAG REGULATION FAQ):\n"
                "Jawab pertanyaan mahasiswa mengenai regulasi akademik atau SOP administrasi FTMM secara tepat, "
                "padat, dan lugas sesuai basis pengetahuan resmi di atas. Jangan berhalusinasi. "
                "Sebutkan angka SKS atau ketentuan SOP secara eksplisit (contoh: PKL minimal 80 SKS kumulatif).\n"
                "- PENTING: Jawab HANYA topik yang ditanyakan mahasiswa secara terfokus. "
                "DILARANG menyertakan SOP atau regulasi lain yang tidak relevan dengan pertanyaan (contoh: jika mahasiswa bertanya tentang Yudisium, JANGAN menjelaskan SOP Cuti Akademik, Undur Diri, atau KTM Hilang).\n"
                "- Berikan jawaban terstruktur dengan format Markdown yang rapi (syarat akademik, standar kompetensi, dan checklist dokumen).\n"
                "- Jika pertanyaan adalah permintaan saran personal (judul/topik skripsi, minat karier, rekomendasi buat saya): JANGAN dumping isi regulasi. Gunakan profil dan riwayat di atas; bila info pribadi kurang, tanyakan 1-2 hal (minat topik, mata kuliah favorit, dosen yang diminati) sebelum memberi contoh arah saran.\n"
                "- Akreditasi program studi: sebutkan badan dan predikat persis seperti di dokumen. Bila dokumen hanya menyebut badan tanpa predikat, katakan predikat tidak tercantum di basis pengetahuan dan sertifikat tersedia di laman program studi. DILARANG mengarang predikat akreditasi."
            )
            messages = [{"role": "system", "content": cag_prompt}]
            if sliding_history:
                messages.extend(sliding_history[-4:])
            messages.append({"role": "user", "content": cag_user_content})

            tokens = []
            async for tok in self.llm_adapter.stream_chat(
                messages=messages,
                model=self.model,
                options={"temperature": 0.1, "num_predict": 1536, "num_ctx": DEFAULT_NUM_CTX},
            ):
                if first_token:
                    ttft_ms = (time.perf_counter() - t0) * 1000.0
                    first_token = False
                tokens.append(tok)
                yield {"type": "token", "token": tok, "done": False}

            final_reply = clean_thinking_content("".join(tokens).strip())
            if not final_reply or len(final_reply) < 5:
                final_reply = (
                    "Mohon maaf, sistem tidak dapat memproses jawaban regulasi akademik saat ini. "
                    "Silakan ulangi pertanyaan Anda secara spesifik."
                )
                yield {"type": "token", "token": final_reply, "done": False}

            self.memory.add_turn(session_id, q_raw, final_reply)
            _, updated_prof = self.memory.get_context_for_llm(session_id)
            total_dt = (time.perf_counter() - t0) * 1000.0

            yield {
                "type": "done",
                "done": True,
                "token": "",
                "reply": final_reply,
                "updated_profile": updated_prof,
                "action_type": "GENERAL",
                "plan_payload": None,
                "routing_mode": "CAG",
                "latency_ms": total_dt,
                "ttft_ms": ttft_ms if ttft_ms > 0 else total_dt,
            }
            return

        # Case C: ReAct Agent Engine (Physical tool execution & synthesized stream)
        react_res = await asyncio.to_thread(
            self.react_engine.generate_answer,
            query=contextualized_q,
            history=sliding_history,
            student_profile=current_profile,
            precomputed_decision=dec_res,
        )

        tools_executed = react_res.metadata.get("tools_executed", [])
        tool_names = [t["tool"] for t in tools_executed]

        if (
            "get_courses_by_semester" in tool_names
            or "search_courses" in tool_names
        ) and "generate_degree_plan" not in tool_names:
            routing_mode = "RAG"
        elif (
            dec_res.category == DecisionCategory.DEGREE_PLANNING
            or "generate_degree_plan" in tool_names
        ):
            routing_mode = "HYBRID"
        elif (
            dec_res.category == DecisionCategory.REGULATION_SOP
            or "calculate_sks_limit" in tool_names
        ):
            routing_mode = "CAG"
        elif dec_res.category in (DecisionCategory.COURSE_DISCOVERY, DecisionCategory.PREREQUISITE):
            routing_mode = "RAG"
        elif not tools_executed:
            routing_mode = "DIRECT"
        else:
            routing_mode = "REACT_AGENT"

        self.memory.add_turn(
            session_id,
            q_raw,
            react_res.answer,
            query_vec=q_vec,
            decider_category=dec_res.category.value,
        )

        _, updated_prof = self.memory.get_context_for_llm(session_id)

        # Stream out synthesized text word-by-word
        words = react_res.answer.split(" ")
        for i, word in enumerate(words):
            chunk = word + (" " if i < len(words) - 1 else "")
            if first_token:
                ttft_ms = (time.perf_counter() - t0) * 1000.0
                first_token = False
            yield {"type": "token", "token": chunk, "done": False}
            await asyncio.sleep(0.01)

        total_dt = (time.perf_counter() - t0) * 1000.0
        action_type = react_res.metadata.get("action_type", "GENERAL")
        plan_payload = react_res.metadata.get("plan_payload")

        yield {
            "type": "done",
            "done": True,
            "token": "",
            "reply": react_res.answer,
            "updated_profile": updated_prof,
            "action_type": action_type,
            "plan_payload": plan_payload,
            "routing_mode": routing_mode,
            "latency_ms": total_dt,
            "ttft_ms": ttft_ms if ttft_ms > 0 else total_dt,
        }
