# FTMM COMPASS — Arsitektur & Alur Integrasi End-to-End

> **Klasifikasi:** Dokumen Arsitektur Sistem & Spesifikasi Antarmuka (Tracked in Git).  
> **Aset Visual draw.io:** `docs/architecture/ftmm_compass_integration_flow.drawio.xml` (Bisa dibuka & diedit di [app.diagrams.net](https://app.diagrams.net/) atau VS Code Draw.io extension).  
> **Kartu Trello:** Kolom `📌 Project Hub & Quick Links` ➔ `📐 Arsitektur & Alur Integrasi End-to-End (draw.io)`.

---

## 1. Ringkasan Arsitektur Sistem Multi-Tier

Sistem **FTMM COMPASS** dirancang dengan pemisahan tanggung jawab yang tegas antar 4 layer (Tier):

```mermaid
graph LR
    Client[Mahasiswa / Browser] <--> FE[Frontend React<br/>Hans: ftmm-compass-ui]
    FE <--> GW[API Gateway Backend<br/>Mantra: FastAPI /api/v1]
    GW <--> AI[AI Engine Microservice<br/>Nauval & Ario: port 8000]
    GW <--> DB[(PostgreSQL Database<br/>Darryl: schema_v2_1_rc1)]
    AI <--> HostedLLM[Hosted Generator<br/>OpenAI-compatible API]
    AI <--> LocalEngine[Local Embedding<br/>Nomic Embed Text v2 MoE]
    AI <--> VectorStore[(FAISS IndexFlatIP + BM25)]
```

| Layer | Komponen & Repository | Penanggung Jawab | Peran Utama |
|---|---|---|---|
| **Tier 1: Client / UI** | `ftmm-compass-ui/src/pages/Chatbot.tsx`<br>`DegreePlanner.tsx` | Hans (Frontend) | Antarmuka obrolan responsif, konsumsi SSE live typing, visualisasi roadmap semester 1–8. |
| **Tier 2: API Gateway** | `ftmm-compass-ui/backend` / FastAPI Core | Mantra (Backend) | Routing reverse proxy, validasi JWT Auth, rate limiting `slowapi`, SSE streaming relay (`/api/v1/chat/stream`), dan logging sesi via `ftmm-network`. |
| **Tier 3: AI Microservice** | `ftmm-compass-chatbot/src/` | Nauval & Ario (AI/NLP) | System-1 intent routing, Hybrid RAG-CAG, ReAct agent dengan deterministic tools, SSE streaming, validasi DAG (`POST /api/v1/plans/validations`), generate rencana studi (`POST /api/v1/plans`), dan Hybrid search (`GET /api/v1/courses/search`). |
| **Tier 4: Relational DB** | PostgreSQL 16 (`schema_v2_1_rc1.sql`) | Darryl (Database) | Relasi prasyarat matkul (`course_prerequisites` DAG), paritas ganjil/genap, dan persistensi rencana studi. |


### 1.1 Pipeline Internal AI Engine Microservice

AI Engine mengimplementasikan arsitektur *Cascaded Defense-in-Depth* dan *Single-Embed Shared Latent Pipeline*:

```mermaid
graph TD
    Query[Pertanyaan Mahasiswa] --> T1[Tier 1: Filter Keamanan Input 0.0 ms<br/>Sanitasi Kode SQL & Manipulasi Parameter]
    T1 -- Ditolak: Pola SQL Injection --> RefusalT1[Penolakan Keamanan: HTTP 400]
    T1 -- Lolos Keamanan --> Norm[Penyelarasan Bahasa Akademik ~2 ms<br/>Kamus Slang O1, Fonetik STT, Typo Damerau-Levenshtein]
    Norm -- Teks Rapi --> Embed[Pembuatan Vektor Makna: Single-Embed ~30 ms<br/>Nomic Embed Text v2 MoE 768d]
    Embed -- Vektor Makna d=768 --> Mem[Penyambung Konteks Dialog<br/>Riwayat Sesi & Profil Mahasiswa]
    Mem -- Konteks Lengkap --> T2[Tier 2: Penyaring Relevansi & Etika <35 ms<br/>Penyaring Topik FTMM & Anti-Joki Tugas]
    T2 -- Ditolak: Di Luar Topik / Joki Tugas --> RefusalT2[Penolakan Etika & Batasan Topik]
    T2 -- Topik Sah FTMM --> Decider[System-1 Decider Jev: <b>route + safety</b> dalam satu panggilan<br/>6 kelas rute + label keamanan]
    Decider -- Label Safety Tidak Aman --> RefusalJev[Penolakan Template Statis<br/>Tanpa Panggilan LLM]
    Decider -- Sapaan Langsung --> DirectLLM[Jalur Sapaan Langsung: DeepSeek V4.1 Flash<br/>Respons Cepat Tanpa Alat ~0.5 dtk]
    Decider -- Aturan & SOP --> CAGRoute[Jalur Aturan & SOP Resmi: Hybrid CAG-RAG<br/>DeepSeek V4.1 Flash + Panduan Akademik FAISS & 8 SOP]
    Decider -- Info Kurikulum --> ToolsLLM[Jalur Info Kurikulum: RAG<br/>DeepSeek V4.1 Flash + FAISS 369 Silabus & Prasyarat DAG]
    Decider -- Perencana Studi --> CSPRoute[Jalur Perencana Studi: CSP Solver<br/>Sintesis Rencana 8 Semester & Dedup Agama]
    DirectLLM --> Out[Pengirim Jawaban Real-Time: SSE Stream]
    CAGRoute --> Out
    ToolsLLM --> T4[Tier 4: Validasi Aturan Akademik Fisik<br/>Pengecekan Batas SKS maks 24 & Semester 1-8]
    CSPRoute --> T4
    T4 -- Parameter Valid --> Exec[Kompilasi Jawaban & DegreePlanPayload JSON]
    T4 -- Pelanggaran Aturan --> RefusalT4[Penolakan Batas Beban SKS]
    Exec --> Out
    Out --> ClientOut[Tampilan Jawaban di Layar Mahasiswa]
```

| Komponen Pipeline | Modul Sumber | Mekanisme & Target Latensi | Status Validasi |
|---|---|---|---|
| **Tier 1 Syntax Filter** | `src/guardrails/tier1_filter.py` | Deterministic Syntax Filter (0.0 ms) untuk cegah SQL syntax injection (`DROP TABLE`, `UNION SELECT`) & parameter tampering numerik. Zero semantic regex. | Tuntas (Attack Success Rate 0.0%) |
| **Tier 2 Dual-Centroid Gating** | `src/guardrails/tier2_semantic_gate.py` | Semantic Dual-Centroid Gating (<35 ms) menggunakan L2-normalized shared latent vector untuk deteksi OOD, jailbreak adversarial, dan task-intent disambiguation sains vs homework solver. | Tuntas (OOD Rejection 100%, Task Disambiguation 100%) |
| **Jev Safety Gate** | `src/engine/jev_decider.py` & `src/engine/unified_engine.py` | Satu panggilan Jev mengembalikan `route` + `safety`; label tidak aman → template penolakan statis sebelum CAG/RAG/ReAct, tanpa panggilan LLM. | Tuntas (Exp-047: safety 96.25%, ASR 5.00%, FRR 0.00%, P50 434 ms; Tier1+2 saja ASR 40.83%) |
| **Academic Normalizer** | `src/engine/normalizer.py` | Pre-NLU Normalizer: Kamus leksikal O(1), Bounded Damerau-Levenshtein ($d \le 2$), dan penanganan noise fonetik STT. | Tuntas (F1 0.9333, Error Drop -58.33%, Latensi ~2.12 ms) |
| **Memory Manager** | `src/engine/memory.py` | Dense Gazetteer Linking (369 kurikulum FTMM) + Latent Ellipsis & Structured Context Injection (prodi, semester, IPS, minat). | Tuntas (Anaphora Resolution $\ge$95%) |
| **System-1 Decider** | `src/engine/decider.py` & `src/engine/jev_decider.py` | 6-Class System-1 Decider + Jev safety head: Jev 1.14 hosted sebagai router utama dan gate keamanan; retrieval-grounded FAISS fallback (`<1 ms`) saat timeout/error/label invalid. Label safety tidak aman menolak dengan template statis tanpa LLM. | Tuntas (Exp-037: 100% 6 kelas; Exp-039 e2e: 98.44%; Exp-045: 99.78%, FRR 0%; Exp-046 e2e: 99.78%, FRR 0%; Exp-047 safety 96.25%, ASR 5.00%, FRR 0%) |
| **ReAct Agent Engine** | `src/engine/react_agent.py` | Deterministic tool execution berdasarkan rute Jev; generator hosted DeepSeek V4.1 Flash tanpa skema tool. | Tuntas (Exp-039: 372/449 tool-only, P50 206 ms, 37.8 token/turn; Exp-046 e2e fresh: 369/449 tool-only, 80 generator, fact 59.04%, semantic 0.6349, P50 220.7 ms, 41.7 token/turn) |
| **Baseline Pure CAG / Pure RAG** | `src/engine/pure_cag.py` & `src/engine/pure_rag.py` | Pembanding arsitektur: CAG memuat regulasi/SOP/profil ke system prompt tanpa retrieval; RAG melakukan FAISS top-3 setiap turn. | Tuntas (Exp-040 deployed: RAG 81.60% / 3.36 s / 257 tok; CAG 70.88% / 4.09 s / 340 tok; Hybrid 58.44% / 0.21 s / 37.8 tok. Exp-041 korpus identik 80 QA regulasi: CAG 49.17% / 4533 ms / cache 93.6%; RAG 44.32% / 4127 ms; CAG penuh bukan default produksi; Exp-042 routing stratum 100% / FRR 0%; Exp-043 fallback retrieval 80/80, 0 SKS misroute; Exp-044 course sample 100/100 `COURSE_DISCOVERY`, FRR 0%; Exp-045 full 449 strict 448/449 (99.78%), regulasi/SOP 80/80, FRR 0%, satu residual silabus PKL→`REGULATION_SOP`; Exp-046 e2e fresh 449: routing 99.78%, FRR 0%, fact 59.04%, semantic 0.6349, P50 220.7 ms, 41.7 tok) |
| **CSP Degree Planner** | `src/engine/tools/academic_tools.py` | Neuro-Symbolic CSP Planner (`generate_degree_plan`) dengan Dense Gazetteer Normalizer, FAISS focus track expansion, penegakan paritas semester, batas SKS, dan dedup agama tunggal. | Tuntas (Sukses Penempatan 100%, Zero Fallback) |
| **Tier 4 Argument Rail** | `src/guardrails/tier4_tool_rail.py` | Validasi batas legal semester (1–8) dan SKS (0–24) sebelum pemanggilan tool fisik. Kunci skema disamakan dengan `ACADEMIC_TOOL_DEFINITIONS` (`ips`, `max_sks_per_sem`). | Tuntas (Validasi Batas Semester & SKS 100%); produksi juga meng-clamp parameter di planner deterministik |
| **Embedding Backbone** | `src/knowledge/retriever.py` & `src/engine/decider.py` | Two-Tier Native Embedding: Standard Production Mode `nomic-embed-text-v2-moe` (768d Matryoshka, Hit@3 >83%, Peak VRAM <3.5 GB) dan High-Capacity Mode `qwen3-embedding:0.6b` (1024d). | Tuntas (Konektivitas Ollama C++ Native) |

> **Catatan snapshot generator (15 Des 2026):** seluruh hasil eksperimen utama (termasuk Exp-039, Exp-040, Exp-041, Exp-046, Exp-049, Exp-051) dijalankan pada `deepseek-v4.1-flash` snapshot **1017** (rilis 17 Okt 2026), sebelum alias hosted diperbarui ke snapshot **1214** (rilis 14 Des 2026). Sensitivitas Exp-054 pada 449 QA snapshot 1214: retrieval identik (Hit@3 99.73%, MRR 0.9765), Tier 2 FRR 0.00%, fact recall 58.81% (vs 59.04%), semantic 0.6333 (vs 0.6349), P95 total 4752 ms (vs 5535 ms). Dua mismatch routing tambahan (ID 416, 433) berasal dari Jev safety head yang aktif setelah Exp-046, bukan dari pergantian snapshot. Endpoint hosted tidak dapat dipin; snapshot wajib dicatat manual via `OPENCODE_MODEL_SNAPSHOT`.

## 2. Sequence Diagram Alur Integrasi End-to-End

```mermaid
sequenceDiagram
    autonumber
    actor User as Mahasiswa (Browser)
    participant FE as Frontend React (Hans: Chatbot.tsx)
    participant GW as API Gateway Backend (Mantra: /api/v1)
    participant AI as AI Engine (Nauval & Ario: port 8000)
    participant DB as PostgreSQL Database (Darryl)

    Note over User, AI: FASE 1: KONSULTASI & STREAMING PERCAKAPAN (SSE)
    User->>FE: Input pertanyaan ("Rekomendasikan matkul semester 3 TSD fokus ML")
    FE->>GW: POST /api/v1/chat/stream (Payload: message, history, student_profile)
    GW->>GW: Validasi JWT & Rate Limit (slowapi max 20 req/menit)
    GW->>AI: Proxy forward ke AI Engine (POST /api/chat/stream)
    AI->>AI: Jev route -> deterministic tool execution (DeepSeek V4.1 Flash generator only)
    loop Asynchronous Token Stream
        AI-->>GW: Yield event: token (kata-per-kata)
        GW-->>FE: SSE event: token (live typing effect)
        FE-->>User: Teks muncul mengalir huruf demi huruf
    end
    AI-->>GW: event: profile_update (prodi, semester, minat)
    GW-->>FE: Update badge profil mahasiswa di header UI
    AI-->>GW: event: plan (JSON DegreePlanPayload action: APPLY_DEGREE_PLAN)
    GW-->>FE: Render Widget Kartu "DegreePlanCardWidget"
    AI-->>GW: event: done (latency_ms, routing_mode)
    GW-->>FE: Selesai stream (koneksi tertutup rapi)

    Note over User, DB: FASE 2: PENERAPAN KE DEGREE PLANNER & VALIDASI DATABASE
    User->>FE: Klik tombol [ Terapkan ke Degree Planner ] pada kartu
    FE->>GW: POST /api/v1/planner/validate (Payload: program_studi, plan semester)
    GW->>DB: Query tabel courses & course_prerequisites
    DB-->>GW: Data relasi graf prasyarat & paritas semester
    GW->>GW: Validasi deterministik: Prerequisite DAG, Paritas Ganjil/Genap, Batas SKS Pasal 5.4
    GW->>DB: INSERT / UPDATE ke tabel study_plans (status: DRAFT)
    GW-->>FE: Response HTTP 200 { is_valid: true, violations: [] }
    FE->>FE: Alihkan tab ke DegreePlanner.tsx & Isi visual roadmap Semester 1-8
    FE-->>User: Visual roadmap terisi otomatis & siap diekspor (.ics / PDF)
```

---

## 3. Spesifikasi Kontrak Data Antar-Layer

### A. Kontrak Dialog Streaming (Tier 2 ➔ Tier 3 & Tier 1)
- **Path:** `POST /api/v1/chat/stream`
- **Request Body:**
  ```json
  {
    "message": "Buatkan rencana studi semester 3 prodi TSD peminatan Machine Learning",
    "history": [
      { "role": "user", "content": "Halo" },
      { "role": "assistant", "content": "Halo! Ada yang bisa saya bantu?" }
    ],
    "student_profile": {
      "program_studi": "Teknologi Sains Data",
      "semester_saat_ini": 2,
      "riwayat_matkul_lulus": ["Dasar Pemrograman", "Matematika I"],
      "minat_fokus": ["Machine Learning"],
      "target_kelulusan_semester": 8,
      "maks_sks_per_semester": 24,
      "is_confirmed_by_user": true
    }
  }
  ```

- **Format Server-Sent Events (SSE):**
  ```
  event: token
  data: {"token": "Tentu"}

  event: token
  data: {"token": ", berikut"}

  event: profile_update
  data: {"program_studi": "Teknologi Sains Data", "semester": 3, "minat_fokus": ["Machine Learning"]}

  event: plan
  data: {
    "action": "APPLY_DEGREE_PLAN",
    "summary": {
      "program_studi": "Teknologi Sains Data",
      "current_semester": 3,
      "target_semester": 8,
      "total_credits": 20,
      "focus_tracks": ["Machine Learning"]
    },
    "plan": {
      "3": [
        { "code": "SID201", "name": "Algoritma dan Struktur Data", "credits": 3 },
        { "code": "SID203", "name": "Statistika Matematika", "credits": 3 }
      ]
    }
  }

  event: done
  data: {"routing_mode": "HYBRID", "latency_ms": 1824.5}
  ```

### B. Kontrak Validasi Database Degree Planner (Tier 1 ➔ Tier 2 ➔ Tier 4)
- **Path:** `POST /api/v1/planner/validate`
- **Request Body:** Sesuai field `plan` dari `DegreePlanPayload`.
- **Response Body:**
  ```json
  {
    "is_valid": true,
    "violations": [],
    "total_sks": 144,
    "semester_sks": {
      "3": 20,
      "4": 20
    }
  }
  ```

---

## 4. Kesiapan Production (Ditunda — Development-First)

`docker-compose.yml` yang aktif **adalah berkas development**, bukan berkas production. Invarian yang berlaku sekarang:

1. Selama fase development di WSL2, compose **tidak boleh** dikembalikan ke bridge network / `ftmm-network` (alasan teknis di *Failure Mode 10* pada `AGENTS.md`).
2. Perubahan menuju production dieksekusi sebagai **satu unit terpisah**, bukan tambal-sulam sebagian: compose production memakai berkas override sendiri (`docker-compose.prod.yml`) sehingga jalur development tetap utuh.

Delta yang wajib dipenuhi sebelum service dinyatakan production-ready:

| Area | Kondisi Development Sekarang | Target Production | Alasan |
|---|---|---|---|
| Jaringan | `network_mode: host` | bridge network + reverse proxy | host mode mematikan isolasi container dan mapping port |
| Source code | bind-mount `./src:/app/src:ro` | dibakar ke dalam image | image harus immutable; kode tidak boleh berubah tanpa rebuild |
| Artefak | tag lokal | image by digest + tag versi | rollback harus presisi |
| SSE streaming | port `8000` diekspos langsung | reverse proxy dengan `proxy_buffering off` | buffer default menahan token sehingga streaming mati diam-diam |
| Proses | 1 worker uvicorn | `--workers` > 1 atau beberapa replika | throughput lebih dari satu pengguna serentak |
| Session store | SQLite (`memory` / `sqlite` saja) | PostgreSQL atau Redis | SQLite single-writer, tidak bisa dipakai lintas replika |
| Secret | `.env` via `env_file` | secret runtime / secret manager | API key tidak boleh ikut ke dalam image |
| Observability | log stdout | log terstruktur + probe liveness & readiness terpisah | diagnosis insiden dan rolling restart yang aman |
| Daemon pendukung | diasumsikan ada di host | container embedding sendiri atau endpoint internal tetap | production tidak boleh bergantung pada loopback mesin developer |

**Gate:** baris tabel di atas belum boleh dieksekusi sebagian. Selama gate belum dibuka, seluruh pekerjaan fitur tetap berjalan di atas konfigurasi development yang sekarang.

---

## 5. Cara Membuka & Mengedit File Diagram draw.io

File diagram asli berada di `docs/architecture/ftmm_compass_integration_flow.drawio.xml`.
1. **Melalui Browser:**
   - Kunjungi [https://app.diagrams.net/](https://app.diagrams.net/).
   - Pilih *Open Existing Diagram* dan pilih file `docs/architecture/ftmm_compass_integration_flow.drawio.xml`.
2. **Melalui VS Code:**
   - Pasang ekstensi `Hediet.vscode-drawio`.
   - Buka file `docs/architecture/ftmm_compass_integration_flow.drawio.xml`, diagram akan langsung terbuka secara visual di editor.
