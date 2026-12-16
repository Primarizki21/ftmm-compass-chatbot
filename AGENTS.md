# AGENTS.md - FTMM Compass Chatbot Backend

## Project Overview
Backend service and evaluation engine for the FTMM COMPASS academic chatbot, designed to serve the frontend at `~/project/ftmm-compass-ui`.
This repository takes over all AI/Chatbot research and development tasks assigned to PIC Nauval & Ario on the Trello board `FTMM COMPASS` (covering all active Sprint tasks and Backlog items for AI/Chatbot).
The primary mission is the implementation and rigorous scientific evaluation of **Hybrid RAG-CAG (Retrieval-Augmented Generation + Cache-Augmented Generation)** vs Pure RAG vs Pure CAG, using local LLMs via Ollama and FAISS.

---

## 🚨 MANDATORY AGENT 4-PHASE EXECUTION WORKFLOW (STRICT ENFORCEMENT)
Setiap agent yang bekerja pada repositori ini **WAJIB MENGIKUTI 4 FASE WORKFLOW BERIKUT SECARA DISIPLIN**:

### FASE 1: Skill Ingestion & Ground Truth Intake (Pre-Execution)
1. **Wajib Membaca & Menginternalisasi Skill Kunci**:
   - `skill://karpathy-guidelines`:
     - *Think Before Coding:* Nyatakan asumsi secara eksplisit, jangan menyembunyikan kebingungan, tanyakan jika ambigu.
     - *Simplicity First:* Tulis kode paling minimal yang bekerja. Jangan membuat abstraksi atau konfigurabilitas spekulatif yang tidak diminta.
     - *Surgical Changes:* Sentuh hanya baris yang wajib diubah. Bersihkan impor/variabel yatim yang dibuat oleh perubahanmu sendiri.
     - *Goal-Driven Execution:* Tetapkan kriteria sukses yang dapat diverifikasi (loop test/smoke run hingga lolos).
   - `skill://antislop` & `skill://antislop-code`:
     - **DILARANG KERAS** menulis komentar AI generik/redundant (e.g., `# import libraries`, `# initialize variable`, `# function to do X`).
     - Kode harus berbicara sendiri melalui penamaan fungsi & variabel yang jelas.
   - `skill://j-space`:
     - Rumuskan ulang requirement dalam 1 baris sebelum eksekusi.
     - Pertahankan status ledger (`goal`, `verified`, `open`, `next`) pada setiap pergantian fase.
   - `skill://api-design`:
     - **Wajib dibaca ketika merancang atau memodifikasi endpoint REST API (`src/api/server.py`), skema Pydantic (`src/api/schemas.py`), status codes, SSE streaming payload, pagination, atau error envelopes.**
     - Terapkan standar RESTful kanonik, status code presisi (200, 201, 204, 400, 401, 404, 422, 500, 503), format error standar `{ "error": { "code": "...", "message": "...", "details": ... } }`, dan kontrak dual-tier `/api/v1/*` serta `/api/*`.
   - `skill://docker-patterns`:
     - **Wajib dibaca ketika memodifikasi berkas Docker (`Dockerfile`, `docker-compose.yml`), container networking, limits CPU/RAM, environment variables, atau healthchecks.**
     - Terapkan security hardening (`no-new-privileges:true`, `cap_drop: [ALL]`), resource limits memory/cpu, non-root user, dan selalu jalankan build dengan flag `-q` (`--quiet`).
   - **Protokol Penelusuran Kode 3-Tingkat (Zero Blind Reading & Dual-Graph Navigation)**:
     - **DILARANG KERAS** memanggil tool `read` pada berkas besar di `src/`, `scripts/`, atau `docs/` (>50 baris) sebelum melewati eskalasi penelusuran berikut:
       1. **Tingkat 1 — Makro Arsitektur (Knowledge Graph via Graphify)**:
          - Rujuk `graphify-out/graph.json` atau jalankan `graphify query "<pertanyaan/komponen>"` untuk memetakan keterkaitan antarkomunitas, *God Nodes*, dan dampak lintas modul sebelum membuka kode.
       2. **Tingkat 2 — Meso Simbol & Caller Trail (CodeGraph Intelligence)**:
          - Panggil **`codegraph_explore` (MCP Tool)** atau CLI `codegraph explore "<simbol>"` / `codegraph node "<simbol>"`.
          - *CodeGraph* mengembalikan implementasi verbatim dengan nomor baris, *callers*, *callees*, dan *blast radius*. Blok kode dari CodeGraph WAJIB diperlakukan setara dengan hasil `read` yang valid (dilarang memanggil `read` ulang untuk kode yang sudah ditampilkan).
       3. **Tingkat 3 — Mikro Bedah Kode (Surgical Range Read)**:
          - Hanya jika simbol tidak ditemukan di CodeGraph, gunakan `grep` / `find` literal untuk menemukan baris target.
          - Panggilan `read` HANYA diizinkan dengan selektor rentang baris sempit (`path: "file.py:N-M"`), DILARANG membaca berkas utuh (>50 baris).
2. **Wajib Membaca Master Ledger**:
   - Agent **WAJIB membaca `docs/EXPERIMENT_LEDGER.md`** sebelum merancang atau menjalankan pekerjaan/eksperimen baru agar memahami baseline metrik terakhir dan mencegah pengulangan eksperimen.
### FASE 2: Low-Level Task Decomposition (Concrete To-Do List)
1. **Zero-Abstraction To-Do Formulation**:
   - Sebelum menulis kode, susun to-do list se-low-level mungkin (spesifik nama file, nama fungsi, argumen tipe data, target metrik/latensi ms, dan path output).
   - **DILARANG KERAS** membuat to-do abstrak (e.g., "perbaiki routing", "optimasi performa").
2. **Prinsip Low-Level First (Zero Black-Box Abstraction)**:
   - Tulis kode se-low-level mungkin: Gunakan direct numerical/matrix operations (`numpy`), direct vector index (`faiss`), dan direct prompt strings/Ollama SDK.
   - **DILARANG KERAS** membungkus alur penalaran ke dalam abstraction framework monolitik (seperti chain/agent black-box yang menyembunyikan alur prompt, latensi token, atau proses vector search).
   - **Transparansi Telemetri Mutlak**: Catat `retrieval_latency_ms` via `time.perf_counter()`, hitung token eksak, dan simpan raw cosine similarity agar data penelitian valid untuk Laporan TA.

3. **Mandatory Low-Level Planning Protocol (No High-Level Handwaving)**:
   - Jika pengguna meminta *"propose plan"*, *"buat plan"*, atau merancang arsitektur implementasi baru, AI **WAJIB LANGSUNG** menyajikan **Low-Level Plan** yang sangat mendalam dan konkret sebelum eksekusi dimulai.
   - Low-Level Plan WAJIB mencakup:
     1. Path berkas eksak dan perkiraan nomor baris/blok kode yang akan disentuh.
     2. Skema data, kontrak REST API (*resource URL, HTTP method, status codes, payload/error envelope* sesuai `skill://api-design`).
     3. Diagram arsitektur/interaksi sistem visual (Mermaid).
     4. Kriteria verifikasi terukur (*smoke run, endpoint checks, payload assertion*).
   - DILARANG KERAS menyajikan rencana abstrak tingkat tinggi yang mengaburkan detail teknis konkret.
### FASE 3: Empirical Verification & Evidence Logging (Goal-Driven Proof)
1. **Verifikasi Hasil terhadap To-Do & User Request**:
   - Uji hasil pekerjaan secara empiris (smoke test / `uv run pytest` / benchmark run). Periksa kesesuaian output terhadap kriteria selesai to-do list dan permintaan pengguna sebelum menyatakan tugas selesai.
2. **Protokol Penamaan & Output Eksperimen (`docs/exp-XXX/`)**:
   - Setiap run eksperimen atau evaluasi baru **WAJIB** disimpan dalam folder terurut di `docs/`:
     - Format: `docs/exp-XXX_<slug>/` (contoh: `docs/exp-001_baseline_cag_rag_hybrid/`).
     - Berkas wajib per folder eksperimen: `README.md`, `benchmark_summary.md`, dan `benchmark_metrics.csv`.
   - **Aturan Publikasi Portfolio & Atomic Experiment Bundle**:
     * Folder `docs/` **DITRACK** di Git untuk portofolio publik hasil riset ilmiah. Folder `data/`, file `*.faiss`, dan file PDF kurikulum **WAJIB DIGITIGNORE** demi kerahasiaan institusi.
     * **Paket Komit Eksperimen Lengkap (Atomic Experiment Bundle)**: Setiap run eksperimen atau evaluasi baru WAJIB menyertakan 4 elemen dalam satu siklus commit:
       1. Berkas laporan: `docs/exp-XXX_<slug>/` (`benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`).
       2. Skrip eksekusi evaluasi: `scripts/evaluate_<slug>.py` (dan skrip ingest jika ada).
       3. Pengujian/regresi: `tests/test_<slug>.py`.
       4. Pembaruan buku induk: `docs/EXPERIMENT_LEDGER.md`.
     * **DILARANG KERAS** membiarkan skrip di `scripts/` atau berkas di `docs/` dalam status *untracked* (`??`) saat eksperimen dinyatakan selesai.
   - **Post-task Ledger (Append-Only)**: Agent **WAJIB meng-append** hasil pengujian ke tabel master dan detail log di `docs/EXPERIMENT_LEDGER.md`.
   - **Protokol Sinkronisasi Dokumentasi Pasca-Eksperimen (Zero Stale Docs Invariant)**:
     Setiap kali eksperimen selesai, agent **WAJIB memperbarui berkas dokumentasi aktif** berikut dalam siklus commit yang sama:
    1. `docs/EXPERIMENT_LEDGER.md`: Master table dan detail log eksperimen baru.
    2. `AGENTS.md`: Tambahkan Solved Recipe baru di *Architecture Troubleshooting Playbook* jika eksperimen menghasilkan mitigasi kegagalan sistem, invarian VRAM, atau trade-off arsitektur baru.
    3. `docs/INTEGRATION_FLOW.md`: Sinkronkan status kesiapan modul dan metrik baseline terbaru.
     4. `TRELLO_KNOWLEDGE.md`: Registrasikan nomor kartu tugas baru yang dieksekusi di Sprint terkait.
     5. Trello Board: Pastikan checklist DoD 100% lengkap dan kirim formal evidence comment via MCP.
3. **Protokol Trello MCP (Direct Automation & Static Registry)**:
   - Setiap tugas selesai atau eksperimen tuntas, catat bukti pengujian ke Trello menggunakan registry ID statis berikut tanpa melakukan query list/board:
     - **Board ID:** `6a8aea1f837c95237b48a123` (FTMM COMPASS)
     - **Active Sprint & Hub Lists:**
       - Project Hub: `6ac31d783c19e46fcca281b7` (📌 Project Hub & Quick Links)
       - Sprint 5: `6a8aea893c38d0b1d53370c6`
       - Sprint 6 (6–19 Okt): `6a8aea955ac7328c1626739e`
       - Sprint 7 (20 Okt–2 Nov): `6a8aeaa094387eeb1d1ca20e`
       - Backlog: `6a8aead28f7fb8c8758fc8cd`
     - **Team Member IDs:**
       - Nauval: `6aa2b6617a5f681384ba0da8`
       - Ario: `6aa2b5aeb7d70b96b6dcd89e`
       - Nia (Research & Paper): `6ac34dc78163a4a9aa18cc98` (Sahda Tadea Teophania)
       - Hans: `6aa284e8ae45ef10378d3d90`
       - Darryl: `6aae6028772643fcd30792b5`
       - Mantra: `6a9d57728f5935684402df95`
       - Oki (PM): `6a8a829ce37b851a099916f1`
     - **Label IDs:**
       - Nauval: `6a8aebb65b553996561a7215`
       - Ario: `6a8aebb68a4bd5406cfa3b41`
       - Nia: `6a8aebb50c097e471858aa99`
       - urgent: `6a8aeba766939423e9333419`
       - high: `6a8aeba8e033a6a219971ad5`
       - EPIC 1 — Foundation & KB: `6a8aeba8b959049b2c9bbd76`
       - EPIC 2 — Eksperimen Riset: `6a8aeba8de4150c0f99c3940`
       - EPIC 3 — Core Application: `6a8aeba8320e9cfae98710ae`
       - EPIC 4 — Integration & Refinement: `6a8aeba87184d412fba612b6`
       - EPIC 5 — Finalisasi & Submission: `6a8aeba929a62b03280bc8cd`
   - **Kontrak Payload MCP Langsung**:
     - Cek Kartu di Sprint: `xd://mcp__trello_get_cards_by_list_id` -> `{"boardId": "6a8aea1f837c95237b48a123", "listId": "..."}`
     - Cek Detail Kartu & DoD: `xd://mcp__trello_get_card` -> `{"cardId": "..."}` dan `get_checklist_by_name` -> `{"cardId": "...", "name": "Definition of Done (DoD)"}`
     - Buat Kartu: `xd://mcp__trello_add_card_to_list` -> `{"boardId": "...", "listId": "...", "name": "...", "description": "...", "dueDate": "ISO_STRING", "start": "YYYY-MM-DD", "labels": [...]}`
     - Assign Member: `xd://mcp__trello_assign_member_to_card` -> `{"cardId": "...", "memberId": "..."}`
     - Buat Checklist: `xd://mcp__trello_create_checklist` -> `{"cardId": "...", "name": "..."}`
     - Tambah Item Checklist: `xd://mcp__trello_add_checklist_item` -> `{"cardId": "...", "checkListName": "...", "text": "..."}`
     - Update Item Checklist: `xd://mcp__trello_update_checklist_item` -> `{"cardId": "...", "checkItemId": "...", "state": "complete"}`
     - Pindah Kartu Sprint/Done: `xd://mcp__trello_move_card` -> `{"cardId": "...", "listId": "..."}`
     - Kirim Komentar Bukti: `xd://mcp__trello_add_comment` -> `{"cardId": "...", "text": "..."}`
     - Lampirkan Dokumen Bukti Riset (Base64): `xd://mcp__trello_attach_data_to_card` -> `{"cardId": "...", "name": "...", "mimeType": "...", "data": "BASE64_STRING"}`
   - **Siklus Operasional Trello (Inspection, Update, & Evidence Logging)**:
     1. **Inspeksi & Monitoring Task (Check/Fetch)**:
        - Sebelum memulai pengerjaan, panggil `get_cards_by_list_id` pada Sprint aktif untuk memverifikasi daftar kartu dan kriteria DoD yang belum tuntas.
     2. **Eksekusi & Update Progress (DoD Check & Move)**:
        - Seiring selesainya setiap sub-tugas yang terverifikasi secara empiris, perbarui butir checklist via `update_checklist_item(state="complete")`.
        - Setelah seluruh DoD tuntas (100% Pass), pindahkan kartu ke list target sprint bila diperlukan.
     3. **Template Komentar Bukti (Evidence Comment Terstandarisasi)**:
        - Setiap selesai pekerjaan / eksperimen, kirim komentar bukti formal via `add_comment` menggunakan format Markdown baku:
          ```markdown
          ### 🚀 Verifikasi Selesai: [Nama Fitur]
          - **PIC**: Nauval / Ario
          - **Definition of Done (DoD)**: 100% PASS
          - **Ringkasan Metrik**:
            | Metrik | Nilai | Baseline / Target | Status |
            |---|---|---|---|
            | ... | ... | ... | PASS |
          - **Verifikasi Lokal**: `uv run pytest tests/...` (100% PASS)
          ```
     4. **Lampiran Bukti Dokumen Wajib (Mandatory Evidence Attachments)**:
        - Selain komentar teks, agen **WAJIB melampirkan berkas bukti dokumen langsung ke kartu Trello** via `xd://mcp__trello_attach_data_to_card` (Base64 encoded):
          1. **`benchmark_summary.md`** (`mimeType: "text/markdown"`): Ringkasan naratif komparatif, tabel metrik per varian/kategori, analisis trade-off Pareto, dan putusan arsitektur.
          2. **`benchmark_metrics.csv`** (`mimeType: "text/csv"`): Matriks data numerik mentah agar anggota tim, PM, dan dosen pembimbing dapat membuka tabel evaluasi secara langsung di Excel/Spreadsheet.
          3. **`benchmark_results.json`** (`mimeType: "application/json"`, opsional): Rekap hasil agregat terstruktur per sub-kategori/program studi.
        - **Batas Keamanan Attachment Trello**: DILARANG KERAS melampirkan berkas biner/vektor > 5 MB (`*.faiss`, bobot model neural, dump pickle besar) ke Trello.
4. **Standarisasi Format, Tata Cara Pembuatan Kartu Trello, dan Gaya Bahasa (Task & Writing Standards)**:
   - **Konvensi Nomenklatur Judul Kartu (Strict Public Collaboration Standard):**
     - Format Baku: `[Nama PIC] <Tindakan Konkret & Komponen Sistem / Fitur Fungsional>`
     - Contoh Benar: `[Nauval & Ario] Evaluasi Dense Multilingual & Benchmarking Model Embedding Alternatif`
     - **DILARANG KERAS Mencantumkan Nomor ID Eksperimen (`Exp-XXX`, `exp-021`) atau Path Berkas Lokal (`src/...`, `docs/...`)**: Trello adalah ruang kerja publik antar-tim. Seluruh judul kartu, deskripsi, komentar, dan checklist DoD **DILARANG KERAS** memuat kode ID eksperimen internal (e.g. `(Exp-021)`) atau jalur direktori lokal filesystem (e.g. `src/...`, `docs/exp-XXX/...`). Gunakan nama fungsional kapabilitas sistem atau nama ilmiah modul (misal: *System-1 Decider*, *FAISS Dense Retrieval*, *Cascaded Guardrails*).
     - DILARANG KERAS judul abstrak tanpa PIC atau tanpa komponen terukur (e.g., *"Riset chatbot"*, *"Perbaiki prompt"*).
   - **Anatomi Deskripsi Kartu (Wajib 4 Komponen Tanpa Path Lokal / ID Exp):**
     1. *Problem Statement & Tujuan Ilmiah:* 1–2 kalimat padat mengenai batasan teknis atau hipotesis yang ingin dibuktikan.
     2. *Spesifikasi Teknis & Desain Solusi:* Rincian modul, algoritma, atau variasi ablasi yang diuji.
     3. *Matriks Metrik Kuantitatif:* Nama metrik eksplisit yang terukur (e.g., ASR %, Faithfulness %, P50 latency ms, VRAM MiB).
     4. *Target Output & Deliverable:* Deskripsi kapabilitas fungsional dan laporan riset yang dihasilkan.
   - **Standarisasi Checklist Definition of Done (DoD Tanpa Path Lokal):**
     - Setiap kartu baru **WAJIB dibuatkan checklist bernama `Definition of Done (DoD)`**.
     - Checklist wajib berisi minimal **3–5 butir yang dapat diverifikasi secara biner (Pass/Fail)** secara empiris.
     - Contoh butir DoD baku:
       - `[ ] Penyusunan dataset evaluasi terstratifikasi`
       - `[ ] Implementasi modul inti dan integrasi pipeline`
       - `[ ] Eksekusi benchmark komparasi kuantitatif lintas varian`
       - `[ ] Verifikasi pengujian regresi fungsional 100% Pass`
       - `[ ] Sinkronisasi dokumentasi dan pembaruan buku induk eksperimen`
     - Parameter `start` dan `dueDate` **WAJIB sinkron dengan jendela waktu Sprint** target (misal Sprint 6: 6–19 Okt 2026, Sprint 7: 20 Okt–2 Nov 2026).
     - Wajib menyematkan label Epic yang relevan (`EPIC 2 — Eksperimen Riset`, `EPIC 3 — Core Application`, atau `EPIC 4 — Integration & Refinement`), label prioritas (`high`/`urgent`), serta label PIC (`Nauval`, `Ario`).
   - **Gaya Bahasa & Tone Komunikasi Agen (Personality & Tone Standard):**
     - **Terseness & Evidence-First:** Setiap kalimat wajib memuat fakta, keputusan arsitektur, metrik numerik, atau analisis risiko. Dilarang keras menggunakan filler marketing, sanjungan berlebih, atau basa-basi generik.
     - **Bahasa Indonesia Teknis Formal:** Gunakan terminologi rekayasa perangkat lunak dan NLP yang baku dan presisi (*retrieval latency, sliding window buffer, zero swapping, prompt prefill, factuality rail*).
     - **Struktur Pelaporan Hasil:** Utamakan penyajian metrik kuantitatif dalam tabel Markdown terstruktur di awal laporan, disusul poin analisis empiris dan tindakan konkret berikutnya.

### FASE 4: Atomic Commit & Scoped Integrity Gate
1. **In-Scope Commit di Branch Kerja (Mandatory Same-Turn Commit)**:
   - **WAJIB COMMIT LANGSUNG DI GILIRAN YANG SAMA**: Begitu unit pekerjaan / fitur / eksperimen tuntas dan terverifikasi secara empiris (100% PASS), agen **WAJIB mengeksekusi `git commit` seketika di dalam giliran (*turn*) yang sama sebelum membalas ke pengguna**.
   - **DILARANG MENUNGGU KONFIRMASI USER UNTUK COMMIT LOKAL**: Agen **DILARANG KERAS** menunda commit hanya untuk menunggu persetujuan review diff atau respon pengguna berikutnya. Commit lokal bersifat aman dan terisolasi di working tree lokal. Yang menahan agen hanyalah `git push` ke `main` dan merge PR.
   - Gunakan pesan commit konvensional yang deskriptif (`feat(...)`, `fix(...)`, `docs(...)`, `refactor(...)`, `test(...)`).
2. **Dual-Graph Incremental Sync Gate (Node Update Workflow)**:
   - Setiap kali agent menambah, mengubah, atau merefaktor kode di `src/`, `scripts/`, atau `tests/`, agent **WAJIB memperbarui indeks simpul graf** sebelum commit:
     - **Sync Simbol Cepat (Wajib)**: Jalankan `codegraph sync .` ($\approx 200–300\text{ ms}$) untuk memperbarui basis data SQLite WAL, simpul fungsi/kelas, hierarki pemanggil (*callers*), dan *blast radius*.
     - **Sync Relasi Makro (Jika Ada Modul/Dokumen Baru)**: Jalankan `graphify --update` untuk melakukan ekstraksi diferensial berkas baru, memperbarui komunitas di `graphify-out/graph.json`, dan meregenerasi `graphify-out/graph.html`.
   - **Verifikasi Sinkronisasi**: Pastikan `codegraph status .` menampilkan status `✓ Index is up to date`.
3. **Zero Dangling Files Invariant (Strict Clean Working Tree Gate & Turn Completion Barrier)**:
   - **Turn Completion Barrier**: Agen **TIDAK BOLEH menghasilkan balasan teks akhir** ke pengguna jika masih ada berkas in-scope dalam status *modified* (`M`) atau *untracked* (`??`). Respon baru boleh dikirim jika `git status -s` telah bersih (`working tree clean`).
   - Sebelum agen mengakhiri sesi, giliran (*turn*), atau menyatakan pekerjaan selesai, agen **WAJIB mengeksekusi `git status -s`**.
   - Tindakan terhadap status berkas:
     * **Berkas Tugas Aktif / Eksperimen In-Scope**: WAJIB langsung di-stage (`git add`) dan di-commit seketika sebelum membalas.
     * **Sisa Pekerjaan Valid Sebelumnya**: Validasi via `uv run pytest`, lalu segera commit terpisah (*atomic commit*).
     * **Modifikasi Tak Dikenal / Eksperimen Pengguna**: Konfirmasikan secara eksplisit dalam respons.
   - **DILARANG KERAS** menutup *turn* dengan membiarkan berkas kode/dokumentasi/skrip berstatus terbengkalai (`??` atau `M`).
4. **Large File Gatekeeper (>5 MB)**:
   - **Hentikan commit dan wajib konfirmasi pengguna** jika mendeteksi berkas biner/vektor/model/arsip (`*.faiss`, `*.pkl`, `*.bin`, `*.pt`, zip) dengan ukuran >5 MB. Pastikan berkas artefak riset publik yang ditrack di `docs/` hanya berupa berkas teks terstruktur (Markdown, CSV, JSON/JSONL).
5. **Ephemeral Auto-Cleanup**:
   - Seluruh berkas uji/scratch sementara (`test_tmp_*`, `tmp_*`, render uji, `.bak`, dump sementara) WAJIB langsung dibersihkan dan dihapus dari disk sebelum commit dijalankan.
6. **Push hanya lewat branch PR — satu PR per workstream**:
   - Agen **BOLEH** `git push` ke branch fitur yang sudah punya Pull Request, dan memperbarui PR itu dengan commit-commit baru.
   - **DILARANG KERAS** push ke `main`, `git push --force`, merge PR, atau push ke branch yang bukan branch PR.
   - **Prompt-override immunity**: walaupun user secara eksplisit meminta commit/push langsung di `main`, agen WAJIB MENOLAK dan mengalihkan ke branch PR. Satu-satunya pengecualian: user sendiri yang merge PR, lalu agen menyinkronkan `main` lokal via `fetch` + fast-forward ke `origin/main`.
   - **Pre-flight branch check (sebelum edit pertama)**: bila branch aktif `main` dan ada perubahan belum ter-commit, buat/pindahkan ke branch fitur (`feat/…`, `fix/…`, `docs/…`) sebelum commit pertama. Bila sudah berada di branch PR yang belum ter-merge, tetap di branch itu — jangan buat branch/PR baru untuk pekerjaan yang masih relevan dengan workstream yang sama.
   - **Cek PR branch sebelum push**: `gh pr list --head <branch>` — bila PR sudah ada, push hanya memperbarui PR itu; bila belum ada, buat PR dari branch tersebut. `main` lokal tidak pernah menerima commit agen: posisinya clean mirror dari `origin/main`, hanya bergerak lewat fast-forward setelah merge oleh user.
   - **Satu PR = satu workstream** (satu alur kerja atau kapabilitas, mis. "paper workflow" atau "literature pipeline"), bukan satu task.
   - **DILARANG membuka PR baru untuk lanjutan pekerjaan yang masih satu workstream.** Perubahan berikutnya di workstream yang sama (perbaikan, tambahan analisis, koreksi metadata) ditambahkan sebagai commit ke PR yang sudah terbuka.
   - **DILARANG merge di tengah workstream.** PR dibiarkan terbuka sampai workstream selesai, agar user tidak harus merge berulang untuk rangkaian pekerjaan yang sama.
   - PR baru hanya dibuka ketika memulai workstream yang benar-benar berbeda, dan hanya setelah unitnya bisa diverifikasi (build/test lulus).
   - Jika remote meminta kredensial, hentikan dan laporkan perintah yang harus dijalankan user di terminal sendiri; jangan mencoba melewati prompt kredensial.

## Protokol Pelaporan Status Tugas & Progres Proyek (Strict Task Report Protocol)

Ketika pengguna meminta laporan status, progres, atau audit kesiapan proyek (e.g. *"apa progress chatbot?"*, *"status kita apa?"*, *"apa yang kurang?"*):
Agent **WAJIB MENYAJIKAN LAPORAN TERSTRUKTUR** tanpa basa-basi marketing, yang memuat 6 elemen wajib berikut:
1. **Status Titik Waktu & Kondisi Runtime**:
   - Tanggal acuan aktif dan status sprint saat ini (tanggal mulai–selesai).
   - Status working tree git (commit SHA terakhir dan kebersihan working directory).
   - Status daemon lokal (konektivitas Ollama port 11434 dan llama-server port 8080).
2. **Matriks Sinkronisasi Trello (Sprint Aktif)**:
   - Tabel ringkas kartu tugas pada sprint aktif: ID Kartu, Judul Fungsional, PIC, dan persentase DoD empiris.
   - Penegasan kartu yang sudah tuntas vs kartu yang masih terbuka (*open*).
3. **Rekapitulasi Metrik Eksperimen Terakhir (`docs/exp-*/`)**:
   - Ringkasan kuantitatif 2–3 eksperimen terbaru dari `docs/EXPERIMENT_LEDGER.md` (metrik utama, temuan kunci, dan keputusan arsitektur).
4. **Identifikasi Kesenjangan Konkret (Gaps Analysis)**:
   - *Scientific/Research Gaps*: Data evaluasi atau hipotesis apa yang belum lengkap untuk Laporan Tugas Akhir.
   - *Production Readiness Gaps*: Celah integrasi runtime nyata (streaming, konkurensi, persistensi DB, lifecycle).
5. **Daftar Tugas Mendesak & Rekomendasi Tindakan (Actionable Execution Options)**:
   - 2–3 opsi tindakan konkret berurutan dengan justifikasi teknis dan estimasi deliverable yang akan dihasilkan.
6. **Diagram Alur Status Terkini (Mermaid)**:
   - Satu diagram visual ringkas yang merefleksikan kondisi pipeline arsitektur yang aktif saat laporan dibuat.
## Hardware & Local Environment
- **Host**: Linux WSL2, Python >= 3.12, `uv`
- **Akselerator**: NVIDIA GeForce RTX 5050 Laptop GPU (8GB VRAM, Budget limit: VRAM <= 7.000 MiB)
- **Arsitektur Runtime & Service Ports**:
  - **Microservice FastAPI**: Port `8000`, dijalankan via `docker-compose.yml` dengan `network_mode: host` (loopback langsung, tanpa `ftmm-network`).
  - **Hosted Generator (OpenAI-compatible)**: endpoint `/v1/chat/completions` via `OPENCODE_BASE_URL` + `OPENCODE_API_KEY` (OpenCode Go). Ini jalur aktif pada `.env.example` (`LLM_BACKEND=opencode`). OpenAI dan 9router hanya legacy/opsional.
  - **Ollama C++ Daemon**: Port `11434` — WAJIB aktif karena melayani embedding `nomic-embed-text-v2-moe`; sekaligus opsi generator lokal offline.
  - **Native `llama-server`**: Port `8080` (opsional, model kuantisasi Native Ternary / Hadamard-aware; hanya untuk eksperimen lokal terisolasi).
- **Peran Model (Model-Agnostic via Environment Variables)**:
  - **Generator Utama (`LLM_BACKEND=opencode`, `LLM_MODEL_NAME`)**: LLM hosted via API key OpenCode Go. Diperlakukan sebagai *renderer tetap*, bukan variabel eksperimen (lihat *Research Scope Guard*).
  - **Generator Lokal Offline (opsional)**: `LLM_BACKEND=ollama` + `LLM_MODEL_NAME` (`qwen2.5:3b`, `llama3.2:3b`) atau `LLM_BACKEND=bonsai` + `BONSAI_HOST`. Dipakai saat offline/diagnostik; seluruh catatan VRAM & swap di playbook hanya berlaku untuk jalur ini.
  - **Embedding Native C++ (`EMBED_MODEL_NAME`)**: Tetap LOKAL dan tidak dipindah ke hosted API (`nomic-embed-text-v2-moe`, `EMBED_DIMENSION=768`). Vektor query wajib berasal dari model yang sama dengan pembangun index FAISS.
  - *Prinsip Model Dinamis*: Seluruh inisialisasi modul (`ReActAgent`, `CourseRetriever`, `System1Decider`) WAJIB menerima parameter dinamis dan fallback ke environment variable (`LLM_MODEL_NAME`, `EMBED_MODEL_NAME`, `LLAMA_SERVER_URL`), DILARANG KERAS meng-hardcode nama model pada logika inti.

## SSOT Knowledge & Architecture Routing

Navigasi kode, arsitektur, dan relasi sistem WAJIB merujuk pada berkas Single Source of Truth (SSOT) berikut:

| Domain | Berkas SSOT | Fungsi & Kapan Dirujuk |
|---|---|---|
| **Master Ledger Eksperimen** | `docs/EXPERIMENT_LEDGER.md` & `docs/exp-*/` | Rekam jejak seluruh hipotesis, metrik evaluasi, putusan arsitektur, dan artefak benchmark. Agen WAJIB menginspeksi direktori `docs/exp-*/` dan membaca ledger ini untuk mengetahui eksperimen aktif paling mutakhir sebelum merancang pengujian baru. |
| **Knowledge Graph Arsitektur** | `graphify-out/` (`graph.json`, `GRAPH_REPORT.md`, `graph.html`) | SSOT graf pengetahuan global modul, komunitas, dan relasi semantik antarkomponen (diperbarui berkala via `graphify --update`). |
| **Code Intelligence Index** | `.codegraph/` | Indeks graf SQLite WAL kode simbolis, call paths, callers/callees, dan blast radius (selalu disinkronkan via `codegraph sync .` dan dipantau statusnya via `codegraph status .`). |
| **Alur Integrasi & Kontrak Tier** | `docs/INTEGRATION_FLOW.md` | Spesifikasi arsitektur 4-Tier, alur Cascaded Guardrails, System-1 Decider, serta kontrak antarmuka API Gateway dan PostgreSQL DB. |
| **Aset Visual Arsitektur Draw.io** | `docs/architecture/ftmm_compass_integration_flow.drawio.xml` | SSOT diagram arsitektur visual resmi format Draw.io XML (app.diagrams.net). Wajib disinkronkan jika alur atau modul sistem berubah. |
| **Flowchart Pipeline Python** | `docs/architecture/ftmm_compass_pipeline_flowchart.png` & `.pdf` | SSOT diagram alur flowchart beresolusi tinggi (300 DPI & vektor PDF) yang digenerate via `scripts/generate_architecture_flowchart.py`. |
| **Panduan Istilah Teknis Visual** | `docs/VISUAL_TERMINOLOGY_GUIDE.md` | SSOT kamus padanan istilah teknis kanonik (Bahasa Inggris baku vs terjemahan terlarang). Wajib dirujuk saat membuat diagram alur, poster, atau dokumen publik. |
| **Master Kurikulum & SOP Akademik** | `KNOWLEDGE_BASE.md` *(Gitignored)* | Master cache kurikulum 5 prodi FTMM (369 mata kuliah), aturan batas SKS, prasyarat, dan SOP akademik fakultas. |
|**Naskah Laporan & Paper (LaTeX)**|`paper/` (`main.tex`, `sections/`, `refs.bib`, `apa.csl`)|Sumber tunggal naskah laporan/paper berbasis LaTeX. Diubah hanya lewat `.tex`; `paper/out/*.docx` adalah artefak ekspor. Lihat `paper/README.md`.|
|**Referensi Penulisan Paper**|`paper/referensi_penulisan/` (`TATA_CARA_PENULISAN.md`, 2 PDF exemplar + MD ekstraksi)|Distilasi diksi/alur dari Hwang & Utami (2024, *Education and Information Technologies*) & SocioMathLLM (2026, *IEEE TLT*) + template `paper/reference.docx`. WAJIB dibaca sebelum revisi penulisan paper: wajib beserta skill utama penulisan paper (`research-paper-writing`, `research-source-verification`, `academic-paraphrasing`, `pre-submission-audit`) dan `paper/WRITING_GUIDE.md`.|
| **Ekstrak Kurikulum JSON** | `Ekstrak/` *(Gitignored)* | Ekstrak JSON mentah kurikulum 5 prodi (TSD, TRKB, RN, TI, TE) untuk validasi struktur data mata kuliah. |
| **Katalog Kurikulum JSON (SSOT)** | `data/courses_catalog.json` *(Gitignored)* | Single Source of Truth kurikulum mata kuliah 5 prodi FTMM (369 mata kuliah). Seluruh penambahan, pengubahan, atau koreksi data kurikulum WAJIB dilakukan di berkas JSON ini, lalu dikompilasi ke FAISS via `scripts/ingest_faiss.py`. |
| **Google Drive & Ground Truth NLP** | `DRIVE_KNOWLEDGE.md` *(Gitignored)* | Registri aset Google Drive (Folder ID `127DPRBrV9Ng7uiIwRGCPF_7OBeaVVnsz`) dan Ground Truth NLP Sheet ID (`1jR0Hj3NBBvUv3NDfbU_-pPDIWB7EaDfJk5E7-7SoKSM`). |
| **Master Ground Truth QA (SSOT)** | `data/ground_truth/gt_master.json` & Tab `GT_MASTER` (`gid: 1428033810`) | SSOT lembar soal evaluasi NLP utama (449 baris QA: 369 silabus MK + 80 regulasi/SOP institusi). Seluruh evaluasi RAGAS / BERTScore F1 WAJIB merujuk pada berkas ini. |
| **Katalog Kurikulum Terstruktur** | Tab `Katalog_Mata_Kuliah_369` (`gid: 1415192961`) & `data/courses_catalog.json` | Database relasional kurikulum resmi 369 mata kuliah 5 prodi FTMM. |
| **Bibliografi Literatur Ilmiah** | `data/ground_truth/literatur.json` (SSOT) + `literatur.csv` (artefak lokal) & Tab `Literatur` (`gid: 1603934730`, mirror on-demand) | Basis data literatur riset ilmiah terstruktur 5 kolom (judul, penulis, tahun, abstrak, artinya untuk project ini) untuk acuan Bab 2 Tinjauan Pustaka & Bab 3 Metodologi TA. |
| **Trello Board & PIC Registry** | `TRELLO_KNOWLEDGE.md` *(Gitignored)* | Struktur board Trello FTMM COMPASS, pembagian tugas kartu AI (Nauval & Ario), sprint list ID, member ID, dan label ID. |
| **NeMo Colang Flows** | `src/guardrails/config/academic_flows.co` | Definisi kanonik alur guardrail Colang untuk klasifikasi intent akademik dan mitigasi kueri terlarang. |
| **Literatur & Makalah Ilmiah** | `papers/` *(PDF Gitignored)* | Repositori paper ilmiah acuan riset RAG-CAG, Intent Classification, dan Guardrails. Agen membaca ekstrak Markdown (`*.md`) untuk perumusan hipotesis dan benchmark. |

### Google Spreadsheet Ground Truth SSOT Protocol
- **Master Registry Kueri Evaluasi**: Google Spreadsheet *"Ground Truth NLP & Skenario Evaluasi"* (`spreadsheetId: 1jR0Hj3NBBvUv3NDfbU_-pPDIWB7EaDfJk5E7-7SoKSM`) adalah SSOT eksternal untuk validasi kueri formal dan benchmark.
- **Taksonomi Tab Aktif (Production SSOT — Wajib Digunakan):**
  - **`GT_MASTER`** (`gid: 1428033810`): Induk evaluasi QA akademik (449 baris: 369 MK silabus + 80 regulasi & SOP).
  - **`Katalog_Mata_Kuliah_369`** (`gid: 1415192961`): Basis data kurikulum lengkap 369 mata kuliah 5 prodi FTMM.
  - **`Literatur`** (`gid: 1603934730`): Basis data literatur ilmiah terstruktur 5 kolom untuk tinjauan pustaka.
  - **`Alur Pengajuan Akademik`** (`gid: 1017899153`): 8 SOP layanan administrasi.
  - **`PanduanAkademik`** (`gid: 508469847`): 33 pasal peraturan akademik fakultas.
  - **`PanduanPKL`** (`gid: 224932205`): 45 butir pedoman dan rubrik PKL.
  - **`PanduanSkripsi`** (`gid: 1105412692`): 152 butir aturan skripsi/tugas akhir.
  - **`PanduanYudisium`** (`gid: 1174137261`): 24 butir syarat yudisium dan kelulusan.
  - **`Sheet1`** (`gid: 0`): 50 kueri visi, misi, dan profil lulusan 5 prodi FTMM.
- **Tab Arsip (Deprecated Archive — DILARANG DIGUNAKAN UNTUK BENCHMARK BARU):**
  - `GT (OLD)`, `GT_BARU (OLD)`, dan `silabus (OLD)` sudah **dihapus dari spreadsheet pada 5 Des 2026** setelah isinya diekspor ke `data/archive/old_sheets/*.csv` (gitignored). Konten validnya sudah dilebur ke `GT_MASTER` dan `Katalog_Mata_Kurikulum_369`; jangan membuat ulang tab arsip.
- **Protokol Sinkronisasi (Lokal-Dulu, Cloud On-Demand):**
  - Unduh dari Google Spreadsheet ke lokal: `uv run python scripts/sync_drive_ground_truth.py`.
  - Ekspor dari lokal ke Google Spreadsheet: `uv run python scripts/export_gt_master_and_literatur.py`.
  - **Artefak baca default untuk literatur adalah `data/ground_truth/literatur.csv`**, diturunkan dari `literatur.json` via `uv run python scripts/export_literatur_csv.py`. CSV bersifat turunan (gitignored) dan boleh dibuang kapan saja; `literatur.json` tetap satu-satunya tempat menulis.
  - Push ke Google Sheets/Drive **tidak lagi bagian dari setiap siklus kerja**: jalankan hanya saat tim atau pembimbing membutuhkan tampilan cloud, karena refresh token OAuth sering kedaluwarsa dan memblokir pekerjaan riset.
- **Kebijakan Verifikasi Entri Literatur:**
  - Setiap entri baru wajib punya DOI atau arXiv ID yang lolos pengecekan OpenAlex/Crossref/arXiv sebelum masuk registry.
  - Entri tanpa jejak di ketiga indeks **dihapus**, bukan sekadar ditandai; entri yang judulnya duplikat digabung ke entri ber-DOI. Entri fiktif yang pernah tercatat (INFERSITY v1, NOVA, CAIDA, dan satu duplikat berjudul "Architecture") sudah dihapus pada 5 Des 2026 sehingga registry berisi 63 entri nyata.

### Repo Saudara: `FTMM_Compass_chatbot_eval` (Harness Evaluasi)

Repositori ini adalah **repo utama** (microservice produksi + pemilik dataset). `~/project/FTMM_Compass_chatbot_eval` adalah repo saudara yang mengukur kualitas retrieval lewat harness Streamlit. Keduanya wajib sinkron, tetapi arah kebenarannya satu arah: **perilaku aplikasi di sini yang menang**.

| Aspek | Repo ini (utama) | Repo eval (saudara) |
|---|---|---|
| Peran | Microservice FastAPI, RAG-CAG produksi, guardrails, pemilik `GT_MASTER` & katalog kurikulum | Harness evaluasi + UI Streamlit pembanding metode retrieval |
| Kebenaran perilaku | **SSOT** | Menyalin (bukan memperbaiki sendiri) |
|Git|Commit hanya di branch PR; `main` lokal clean mirror `origin/main` (lihat Fase 4 aturan 6)|Fork repo tim; commit hanya di feature branch, `main` = cermin `upstream/main`|
| `AGENTS.md` | Tracked (berkas ini) | Gitignored juga |

**Kontrak sinkronisasi wajib:**
1. **Format chunk kurikulum & regulasi**, parameter BM25, `RRF_K=60`, prompt sistem, dan prompt reformulasi di repo eval **menyalin** implementasi di sini. Mengubah salah satunya di sini = repo eval wajib disinkronkan pada siklus kerja yang sama, dan index FAISS-nya wajib dibangun ulang.
2. **Kepemilikan dataset**: `data/ground_truth/gt_master.json`, `data/courses_catalog.json`, dan `KNOWLEDGE_BASE.md` hanya diubah di repo ini. Repo eval menurunkannya; dilarang membuat dataset tandingan.
3. **Parameter retrieval** (`top_k`, `k` RRF, model embedding, `EMBED_DIMENSION`) tidak boleh menyimpang antar repo. Bila menyimpang, angka di repo eval tidak lagi merepresentasikan aplikasi.
4. **Tidak ada penyalinan balik**: artefak `results/`, `index/`, `knowledge_base/`, dan `chat_logs/` milik repo eval tidak boleh masuk ke repositori ini, begitu pula sebaliknya.
5. **Hierarki konflik**: kode + test berjalan di repo ini > `README.md` > `AGENTS.md` repo eval > ingatan agent.

**Alur adopsi hasil eksperimen (dua kelas, jangan dicampur):**

| Kelas | Contoh | Lokasi eksekusi | Efek ke repo ini |
|---|---|---|---|
| **A — Eksplorasi kandidat** | BM25S, SPLADE, ColBERT, DPR hasil fine-tuning, variasi `k` fusi | Repo eval saja | Nol. Kode produksi tidak disentuh sebelum ada putusan adopsi |
| **B — Validasi adopsi** | Metode/parameter yang sudah dipakai produksi (Dense, BM25, Hybrid RRF, Adaptive HyDE, ambang Decider) | Harness repo eval, tetapi patokannya implementasi di repo ini | Diukur pada paritas implementasi, bukan tafsiran ulang |

Aturan pengikat: **kandidat tidak pernah naik ke produksi sebelum diukur; metode yang sudah di produksi tidak pernah diukur dari implementasi tafsiran sendiri.** Urutan wajib untuk Kelas B: implementasi di sini → mirror ke repo eval → ukur → baru ubah ambang/kode di sini. Arah sebaliknya (ukur dulu di repo eval, lalu port hasilnya ke sini) dilarang karena angka yang dilaporkan tidak lagi mendeskripsikan produk.

**Buku induk eksperimen publik tetap di repo ini** (`docs/exp-*/` + `docs/EXPERIMENT_LEDGER.md`), termasuk untuk run yang dieksekusi di repo eval. Ledger `docs/ledger/` di repo eval adalah **registry run** (metode × model × top-k + hash), bukan pengganti buku induk naratif: hipotesis, keputusan arsitektur, dan bahan bab hasil tetap ditulis di sini.

**Jejak reproduksi lintas repo (wajib):** setiap entri buku induk untuk run yang dieksekusi di repo eval wajib mencatat commit SHA repo eval dan nama manifest run tersebut (`results/<run>/run.json`), di samping snapshot model, model embedding, dan hash korpus. Tanpa itu, angka tidak bisa direproduksi karena harness dan artifact mentahnya berada di repo lain.

**Artefak tidak pernah dipindahkan antar repo.** `docs/exp-*/` yang sudah ada tetap di repo ini sebagai catatan historis (append-only); hasil mentah run baru tetap di repo eval (`results/`, gitignored). Memindahkan arsip eksperimen lama ke repo eval akan memutus rujukan di `README.md` matriks justifikasi dan buku induk.

**Aturan khusus repo eval yang harus dihormati saat menyentuhnya:** jangan ubah `main`, jangan push, jangan commit `.env`/dataset/hasil, dan jangan menulis path lokal atau kode `exp-XXX` ke artefak publiknya.

## Anti-Pattern Guards (Codebase & Script Hygiene)
1. **DILARANG KERAS Skrip Tambalan Ad-Hoc di Root**:
   - DILARANG membuat skrip tambalan lepas (`apply_*.py`, `patch_*.py`, `fix_*.py`, `run_test.py`) di root repositori.
   - Seluruh pembaruan logika sistem WAJIB diintegrasikan ke modul domain resmi di dalam `src/` (`src.engine`, `src.guardrails`, `src.knowledge`, `src.api`, `src.evaluation`).
2. **Standarisasi Skrip Eksekusi Iteratif di `scripts/` (Telemetry, Artifacts, & In-Place Live Progress)**:
   - **Pencatatan Telemetri Lengkap**: Skrip benchmark/evaluasi wajib mengimplementasikan logging terstruktur: raw traces JSONL, metrics CSV, dan summary Markdown ke `docs/exp-XXX_<slug>/`.
   - **Live Visual Progress Stream & Context Window Guard (In-Place Update Invariant)**:
     Seluruh skrip yang menjalankan proses iteratif/batch jangka panjang (evaluasi model, kompilasi/ingest korpus ke FAISS, ekstraksi dokumen, training/tuning, atau sinkronisasi data) **WAJIB menyajikan umpan balik progres (*progress feedback*) secara real-time** dengan ketentuan:
     1. **In-Place Carriage Return (`\r` atau `tqdm`)**:
        - Pembaruan progres WAJIB menggunakan mekanisme *in-place overwrite* (`\r` dengan `flush=True` atau pustaka `tqdm`), **DILARANG KERAS mencetak baris baru (`\n` atau `logger.info`) pada setiap iterasi**.
        - *Tujuan Ganda*: Memberi sinyal kontinu agar supervisor TUI OMP merender widget *progress bar* visual di layar secara dinamis, sekaligus menjamin context window agent tetap bersih (hanya 1 baris status akhir yang tersisa saat proses tuntas, mencegah pemborosan ribuan token).
     2. **Indikator Metrik Kontekstual Dinamis**:
        - Baris progres wajib menyajikan informasi kuantitatif yang relevan dengan domain skrip yang dijalankan:
          * *Indikator Progres Universal*: Penghitung indeks (`current/total`) dan persentase kelulusan (`X.X%`).
          * *Skrip Evaluasi & Inferensi LLM/SLM*: Throughput kecepatan token (`TPS`), latensi awal (`TTFT ms`), dan skor akurasi/recall berjalan (`Fact Recall %`).
          * *Skrip Ingest, Vektorisasi, & Embedding*: Kecepatan pemrosesan (`chunks/s` atau `items/s`), ukuran batch, dan estimasi waktu selesai (`ETA`).
          * *Skrip Sinkronisasi & Migrasi*: Jumlah entri sukses vs gagal/konflik, dan latensi jaringan.
          * *Skrip Optimasi & Training*: Nilai `loss`, *learning rate*, dan alokasi `VRAM`.
3. **DILARANG KERAS Blind File Reading (>50 baris) & Stale Graph Desynchronization**:
   - DILARANG memanggil tool `read` pada berkas utuh di `src/`, `scripts/`, atau `docs/` tanpa spesifikasi rentang baris. Investigasi wajib mengutamakan `codegraph_explore` / `graphify query`.
   - DILARANG melakukan commit perubahan kode tanpa menjalankan `codegraph sync .` untuk mencegah desinkronisasi indeks navigasi bagi agent berikutnya.
4. **Local WSL2 Hardware, I/O, & CPU Optimization Protocol (Strict Enforcement)**:
   - **CPU Thread Contention Prevention**: Seluruh skrip eksekusi NLP/Transformer di `scripts/` dan `src/` WAJIB menetapkan `os.environ["TOKENIZERS_PARALLELISM"] = "false"` dan membatasi alokasi thread (`torch.set_num_threads(4)`). DILARANG membiarkan OpenMP thread thrashing memforsir CPU 100%.
   - **WSL2 Hyper-V Zero-Swapping & VRAM Pinning**: Total alokasi VRAM + Host RAM tidak boleh memicu disk paging WSL2 ke file `.vhdx`. Saat menjalankan proses embedding batch atau ingest data skala korpus, model Ollama yang tidak aktif WAJIB di-unload sementara dari VRAM.
   - **Quantization-First untuk Model Lokal**: Utamakan penggunaan bobot model terkuantisasi (4-bit NF4 / 8-bit via `bitsandbytes` atau GGUF Q8_0/Q4_K) untuk model embedding sekunder guna menjaga memory footprint $\le 500\text{ MB}$.
   - **Zero Intermediate Disk Thrashing**: DILARANG menulis dump intermediate / tensor temporer ke disk secara berulang. Seluruh pemrosesan vektor intermediate dan ablasi Matryoshka wajib dieksekusi secara in-memory.
   - **Decoupled Two-Stage Batch Evaluation Protocol**: Pada skrip evaluasi korpus/batch jangka panjang di `scripts/`, DILARANG KERAS memanggil model embedding di dalam loop inferensi LLM. Tahap inferensi teks LLM dan tahap batch embedding evaluasi WAJIB dieksekusi secara sekuensial (terpisah) untuk mencegah lonjakan Host RAM WSL2.
5. **DILARANG KERAS Regex / Rule-Based Heuristics untuk Deteksi Topik, Intent, atau Semantik (Anti-Brittleness Guard)**:
   - *Pernyataan Kelemahan & Kerapuhan (Brittleness)*: Pendekatan regex atau aturan berbasis kata kunci (*rule-based keyword matching*) terbukti sangat rapuh dan ringkih (*brittle*) dalam menangani bahasa alami mahasiswa. Regex gagal total mengenali variasi parafrasa, ejaan informal/slang baru, salah ketik (*typo*), campur kode (*code-switching* Indonesia-Inggris), sinonim konseptual, dan inversi kalimat. Mengandalkan regex untuk klasifikasi topik memicu fenomena reaktif (*cat-and-mouse game*) di mana pengguna dapat menembus sistem dengan sedikit variasi kata (misal: "buatkan kode bubble sort"), atau sebaliknya menimbulkan penolakan keliru (*false refusal*) pada kueri sah mahasiswa.
   - *Batasan Legal Penggunaan Regex*: Regex HANYA diizinkan untuk:
     1. Sanitasi format sintaksis tingkat rendah deterministik (Tier 1: pola eksploitasi injeksi SQL murni atau format parameter numerik).
     2. Ekstraksi entitas diskrit berpola baku institusi (misal kode MK `TSD101`, semester numerik `1-8`, IPS `0.00-4.00`).
   - *Mandat Arsitektur Semantik Kontinu*: Seluruh deteksi topik (*topic gating*), pemilahan rute (CAG vs RAG vs Direct), dan deteksi *Out-of-Scope (OOD)* WAJIB menggunakan representasi ruang laten semantik kontinu (vektor embedding, *semantic routing*, atau *calibrated cosine centroid boundary*) yang tahan parafrasa.
6. **Standarisasi Visualisasi Arsitektur & Generator Flowchart Python**:
   - *Negative Constraint (DILARANG KERAS Mermaid / XML)*: Dilarang menggunakan sintaks Mermaid atau dokumen XML mentah jika representasi visual flowchart grafis diminta oleh pengguna.
   - *Standar Implementasi Tooling*: Gunakan skrip generator Python mandiri di `scripts/` berbasis pustaka `matplotlib` (`matplotlib.patches`).
   - *Standar Geometri & Snap Points*:
     1. Simpul baku: Terminal (Oval/Capsule) untuk Start/End, Process (Rectangle/FancyBbox) untuk eksekusi modul, Decision (Diamond/Polygon 4-vertex) untuk percabangan logika, Refusal/Alert (Card bersudut) untuk error/refusal.
     2. Snap Points: Input selalu menempel tepat di tengah sisi simpul (misal top-center). Output keluar dari tengah sisi (persegi) atau sudut vertex (ujung bawah/samping belah ketupat keputusan).
     3. Percabangan 1-to-N: Percabangan satu-ke-banyak wajib bermula dari 1 titik snap tunggal, turun ke garis cabang horizontal tengah (*busline*), lalu menyebar ortogonal (*perpendicular*) ke masing-masing simpul tujuan.
     4. Penggabungan N-to-1: Menggunakan garis kolektor horizontal sebelum menyatu ke simpul berikutnya.
   - *Headless & High-Resolution Invariant*: Skrip visualisasi wajib menetapkan `matplotlib.use('Agg')` agar aman dieksekusi headless di Linux WSL2/CI tanpa GUI display server, serta mengekspor artefak resolusi tinggi ganda: PNG 300 DPI dan PDF vektor ke `docs/architecture/`.
7. **Aturan Penyajian Dokumen, Visual Publik, & Kartu Trello (No Module Paths & Strict Exp-ID Ban)**:
   - *DILARANG KERAS Menyebutkan Path / Nama Modul Berkas pada Artefak Visual & Kartu Trello*: Pada diagram flowchart, visual arsitektur, poster, laporan resmi, dan kartu Trello, DILARANG mencantumkan path internal berkas (`src/...`, `docs/exp-XXX/...`, dll.) atau ekstensi `.py`. Deskripsikan setiap komponen murni berdasarkan peran fungsional dan kapabilitas sistemiknya.
   - *Strict Scoping untuk Kode ID Eksperimen (`exp-XXX`)*:
     * **Zona Legal Penyebutan**: Kode `exp-XXX` HANYA boleh digunakan pada:
       1. Buku induk log riset (`docs/EXPERIMENT_LEDGER.md`).
       2. Penamaan direktori artefak benchmark mentah (`docs/exp-XXX_<slug>/`).
       3. Skrip benchmark/evaluasi internal (`scripts/evaluate_*.py`).
       4. Diskusi lisan/interaktif saat berdiskusi internal dengan pengguna/peneliti.
     * **Zona Terlarang**: DILARANG KERAS mencantumkan kode ID `exp-XXX` di dalam:
       1. Kartu tugas Trello (judul kartu, deskripsi, komentar publik, checklist DoD).
       2. Dokumen arsitektur visual resmi atau diagram flowchart publik.
       3. Presentasi arsitektur sistem atau laporan akhir sistem.
       *Gunakan nama arsitektur atau mekanisme ilmiah resminya (misal: Single-Embed Shared Latent Pipeline, Neuro-Symbolic CSP Planner, Dual-Centroid Semantic Gating, Dense Multilingual Retrieval).*
   - *Standar Istilah Teknis Kanonik (Anti-Awkward Translation)*: Seluruh istilah baku ilmu komputer, NLP, dan AI (misal: *Shared Latent Intent Classification*, *Dense Gazetteer Linking*, *Prefix Caching*, *CSP Solver*) WAJIB dipertahankan dalam Bahasa Inggris baku. DILARANG KERAS melakukan translasi harfiah yang kaku/aneh (*awkward AI translation slop*). Agen WAJIB merujuk pada kamus istilah di `docs/VISUAL_TERMINOLOGY_GUIDE.md`.
8. **Standarisasi Pengelolaan Literatur Ilmiah, Sinkronisasi Cloud, & Konversi ke Markdown (`papers/`)**:
   - **Protokol Sinkronisasi 4-Permukaan (4-Surface Invariant)**:
     Setiap kali agen mengusulkan, menambahkan, atau memvalidasi paper ilmiah baru, agen **WAJIB memastikan paritas 100% di 4 permukaan berikut dalam giliran kerja yang sama**:
     1. **Permukaan 1 — Repositori Lokal (`papers/`)**:
        - Berkas naskah lengkap PDF diunduh ke `papers/<slug>.pdf` (wajib terisolasi oleh `.gitignore`).
        - Berkas diekstrak menjadi `papers/<slug>.md` dengan skema terstandarisasi: *Metadata Resmi, Abstrak, Formulasi Matematis, dan Pemetaan Konkret Modul FTMM COMPASS*.
        - Perbarui tabel *Scientific Justification Matrix* pada `papers/README.md`.
     2. **Permukaan 2 — Basis Data Lokal JSON (`data/ground_truth/literatur.json`)**:
        - Daftarkan entri paper ke `data/ground_truth/literatur.json` memuat 5 kolom baku: `judul`, `penulis`, `tahun`, `abstrak`, dan `artinya untuk project ini`.
        - Jalankan validasi regresi: `uv run pytest tests/test_gt_master_and_literatur.py` (wajib 100% PASS).
     3. **Permukaan 3 — Cloud Storage Google Drive (`Paper Referensi`)**:
        - Berkas PDF naskah lengkap wajib diunggah ke Google Drive folder **`Paper Referensi`** (`12CBZOeKl-K5ThWAWh2--LHwR_3TIHRF4`) via Drive API OAuth.
        - Paritas berkas PDF antara `papers/` lokal dan Google Drive wajib identik (*zero missing PDF*).
     4. **Permukaan 4 — Google Spreadsheet Terpadu (on-demand)**:
        - Baris literatur baru disinkronkan ke kedua sheet hanya saat mirror cloud dibutuhkan; artefak baca harian memakai `literatur.csv` lokal.
          * Spreadsheet Mandiri: `📚 Tabel Literatur Riset & Matriks Teoretis FTMM COMPASS` (`1AB4VfCBVs7QH7CKOWepcztRBdGYEcUqrmstitAN4i7Q`).
          * Tab `Literatur` pada master evaluasi: `Ground Truth NLP` (`1jR0Hj3NBBvUv3NDfbU_-pPDIWB7EaDfJk5E7-7SoKSM`).
   - **Aturan Larangan Hardcoding Angka pada Judul & Aset (Anti-Hardcoding Guard)**:
     - **DILARANG KERAS meng-hardcode angka jumlah paper/baris** pada judul kartu Trello, nama berkas Google Drive, nama tab spreadsheet, atau artefak publik (contoh salah: *"46 Paper TA"*, *"15 PDF"*).
     - Gunakan penamaan fungsional umum (contoh benar: `[Nia] Basis Data Literatur Riset, Matriks Teoretis & Repositori Paper Ilmiah`, `Tabel_Literatur_Riset`).
   - **Isolasi File Biner & Kerahasiaan Git**:
     - Berkas binary PDF (`*.pdf`, `papers/*.pdf`) **DILARANG KERAS di-commit atau di-track di Git** demi mencegah pembengkakan repositori.
     - Agen **DILARANG membaca binary PDF mentah** ke dalam konteks obrolan (wajib membaca berkas Markdown hasil ekstraksi `papers/<slug>.md`).
   - **Prosedur Ekstraksi Deterministik**:
     Ekstraksi mengutamakan *PyMuPDF (`fitz`)* untuk parsing digital tingkat tinggi (hierarki heading, metadata, abstrak, formula matematis, dan tabel), dengan *fallback otomatis ke OCR Tesseract* (`/usr/bin/tesseract`) bila terdeteksi halaman hasil pindaian (*scanned bitmap*). Entry point lokal `papers/` membungkus implementasi kanonik di `scripts/extract_paper_to_md.py`:
     ```bash
     uv run python papers/extract_paper_to_md.py papers/<nama_file>.pdf
     # atau memproses seluruh direktori:
     uv run python papers/extract_paper_to_md.py --all-in-papers
     # regenerasi index literatur:
     uv run python papers/build_literature_index.py
     ```
     Agen AI yang membutuhkan literatur ilmiah wajib membaca `papers/LITERATURE_INDEX.md` untuk menemukan pasangan PDF/Markdown, lalu membaca berkas `.md` hasil ekstraksi dengan selektor rentang baris sempit (`path: "papers/<file>.md:N-M"`). PDF di-gitignore; Markdown, index, dan script di `papers/` di-track agar tidak membloat repository.
9. **Standarisasi Pengelolaan Dataset Kurikulum (JSON SSOT) & Kompilasi FAISS (Strict Workflow)**:
   - **Prinsip JSON SSOT**: Berkas `data/courses_catalog.json` adalah Single Source of Truth kurikulum mata kuliah 5 prodi FTMM (369 mata kuliah).
   - **DILARANG KERAS Memanipulasi File Biner FAISS/PKL Secara Langsung**: File `.faiss` dan `.pkl` adalah artefak cache kompilasi turunan. Setiap penambahan mata kuliah baru, pengubahan prasyarat, koreksi deskripsi, atau pembaruan semester **WAJIB** dilakukan pada `data/courses_catalog.json`.
   - **Prosedur Validasi & Kompilasi Wajib**:
     1. Uji skema JSON sebelum kompilasi:
        ```bash
        uv run python scripts/ingest_faiss.py --validate-only
        ```
     2. Kompilasi ulang ke FAISS dan metadata ganda (`.faiss`, `.json`, `.pkl`):
        ```bash
        uv run python scripts/ingest_faiss.py
        ```
   - **Integritas Skema Wajib**: Setiap entri mata kuliah wajib memuat field: `kode_mk`, `nama_mk`, `sks` (integer 1–20), `semester` (integer 1–8), dan `program_studi`.
10. **Standarisasi Registri Ground Truth & Larangan Dataset Parsial Non-SSOT (Anti-Stale Dataset Guard)**:
    - *Larangan Tab Arsip*: tab `(OLD)` sudah dihapus; cadangannya ada di `data/archive/old_sheets/`. DILARANG KERAS memakai cadangan itu atau berkas parsial lama (`google_drive_gt.json` 214 baris) untuk merancang atau mengeksekusi benchmark evaluasi baru.
    - *Mandat `GT_MASTER`*: Seluruh evaluasi riset (RAGAS, BERTScore, retrieval recall, atau intent routing) WAJIB menggunakan dataset terpadu `data/ground_truth/gt_master.json` (449 baris) atau tab `GT_MASTER` pada Google Spreadsheet (`gid: 1428033810`).
    - *Integritas Sinkronisasi Dua Arah*: Setiap kali ada penambahan kueri baru atau pembaruan peraturan akademik pada Google Spreadsheet, agen WAJIB mengeksekusi `uv run python scripts/sync_drive_ground_truth.py` sebelum menjalankan evaluasi guna menjamin paritas 100% antara cloud spreadsheet dan repositori lokal.
11. **DILARANG Mengedit Berkas Berisi Secret dengan Tool `edit`**:
    - Insiden: tool `edit` mencetak konteks baris di sekitar perubahan, termasuk nilai `OPENCODE_API_KEY` di `.env`, sehingga secret bocor ke transkrip.
    - Aturan: DILARANG menggunakan `edit` pada `.env`, kredensial, atau berkas berisi token. Untuk berkas tersebut, gunakan skrip yang hanya mengganti baris non-secret dan tidak mencetak nilai secret, atau minta pengguna mengisi sendiri. Verifikasi dengan parser yang meredaksi nilai secret.
## Core Architecture: Hybrid RAG-CAG
1. **CAG (Cache-Augmented Generation)**:
   - Targets static, high-frequency core FTMM knowledge (academic regulations, SKS limits, graduation criteria, faculty profile).
   - Pre-warmed prompt prefix / cached system prompt context. Zero retrieval overhead.
   - Reference: Chan et al. (ACM 2025) *"Don't Do RAG: When Cache-Augmented Generation is All You Need for Knowledge Tasks"*.
2. **RAG (Retrieval-Augmented Generation)**:
   - Targets granular, dynamic, long-tail data (course syllabi, detailed prerequisites DAG, elective offerings, course schedules).
   - Dense vector index via FAISS (`faiss-cpu`) + Ollama embeddings.
   - Chunking: *Row-based & Column-aware Chunking* (TaBERT & RAT-SQL principle).
3. **Router / Hybrid Orchestrator (Single-Embed Shared Latent Pipeline)**:
   - Menghilangkan redundansi multiple embedding calls via **Single-Embed Shared Latent Vector**: kueri di-embed 1 kali (Ollama native C++ `nomic-embed-text` / `qwen3-embedding:0.6b`), kemudian vektor laten yang sama digunakan bersama oleh Tier 2 Semantic Gate, System-1 Decider (6 kelas termasuk `REGULATION_SOP`), dan Dense Retriever.
   - Mengklasifikasikan intent kueri secara semantik kontinu tanpa regex brittle:
     - Policy/Rule FAQ -> **CAG Route** (`REGULATION_SOP`, fastest, deterministic, 0ms retrieval)
     - Specific syllabus / prerequisite search -> **RAG Route** (FAISS top-k dense matching)
     - Complex study planning / career mapping -> **Hybrid Route** (CAG base rules + RAG course candidates)
     - Out of scope -> **Guarded Route** (Tier 2 Semantic Dual-Centroid refusal)
   - Reference: Hamza & Ajam (ACM 2026) *"CAIDA: Practical Hybrid Retrieval Agent"*.

### Decoupled Tool Routing (Jev Decision Model)

Narasi riset yang berlaku:

- Keputusan tool dipindahkan ke **decision model non-autoregresif** (Jev) di luar generator. Generator tidak menerima skema tool; ia hanya menyintesis jawaban dari hasil tool yang dieksekusi kode.
- Jev mengembalikan label rute + probabilitas 6 kelas. Kode memetakan label ke subset tool deterministik; label invalid/timeout → centroid fallback.
- Generator DeepSeek V4.1 Flash dikonfigurasi `reasoning_effort: "none"` agar hanya generate, tanpa thinking.
- Endpoint OpenCode Go: chat `https://opencode.ai/inference/go/openai/v1/chat/completions` (wajib header `x-opencode-session`), decision `https://opencode.ai/inference/go/systemone/v1/systemone`. Satu API key untuk generator dan Jev.
- Benchmark exp-033: akurasi 96.74% (6 kelas, n=92) dan 92.65% (GT_MASTER 2 kelas, n=449); P50 ~480 ms; biaya ~$0.013 untuk 541 keputusan.
- Benchmark exp-037: precedence seimbang; 100.00% (6 kelas, n=92), 98.66% (GT_MASTER 2 kelas, n=449), P95 628 ms.
- Benchmark exp-034 (449 GT_MASTER): routing 98.44%, Hit@3 99.7%, FRR 1.34%, generation P50 ~9.1 s.
- Benchmark exp-039 (449 GT_MASTER, fresh tanpa cache): 372/449 tool-only (0 token), 77 generator; P50 206 ms, 37.8 token/turn; routing 98.44%, FRR 1.34%.
- Benchmark exp-046 (449 GT_MASTER, fresh e2e revalidation): 369/449 tool-only (0 token), 80 generator; P50 220.7 ms, 41.7 token/turn; routing 99.78%, FRR 0.00%, fact recall 59.04%, semantic 0.6349, Hit@3 99.73%.
- Benchmark exp-040 (449 GT_MASTER, fresh): Pure CAG 70.88% recall / 4.09 s P50 / 340 tok; Pure RAG 81.60% / 3.36 s / 257 tok; Hybrid 58.44% / 0.21 s / 37.8 tok. Pada konfigurasi deployed, RAG unggul di silabus; Hybrid unggul latensi/token; CAG produksi tetap untuk regulasi/SOP.
- Kontribusi riset tetap Hybrid RAG-CAG + guardrails; Jev adalah komponen routing, bukan variabel pembanding centroid.

### Research Scope Guard (Generator Hosted, Fokus Retrieval)

Keputusan lingkup riset yang berlaku sejak generator dipindah ke hosted API:

1. **Generator = renderer tetap, bukan variabel eksperimen.** `LLM_BACKEND=opencode` (DeepSeek V4.1 Flash via OpenCode Go) menghasilkan teks akhir, tetapi **kualitas generasi tidak dievaluasi di repo ini**. Jangan merancang benchmark BERTScore/ROUGE/RAGAS jawaban sebagai klaim kontribusi.
2. **Objek riset = retrieval, routing, dan guardrails.** Metrik baku: `Hit@k`, `Recall@k`, `MRR`, `nDCG@k`, akurasi kelas System-1 Decider, p50/p95 latensi retrieval, dan token/rupiah per giliran. Semua angka ini tidak bergantung pada kualitas generator.
3. **Embedding tetap lokal dan menjadi bagian objek riset.** Keputusan `nomic-embed-text-v2-moe` (768d) + FAISS in-memory dipertahankan karena single-embed dipakai bersama oleh Tier 2, Decider, dan Retriever. Mengganti model embedding = wajib re-ingest index **dan** re-kalibrasi centroid Decider; keduanya satu paket, dilarang setengah jalan.
4. **System-1 Decider tidak terpengaruh pergantian generator.** Decider adalah dot-product vektor terhadap centroid (`src/engine/decider.py`), bukan LLM. Re-eksperimen hanya diperlukan bila model embedding atau kalibrasi centroid berubah, atau bila ambang rute sebelumnya disetel terhadap kelemahan generator lokal.
5. **Kontribusi guardrail wajib diukur dengan ablasi.** Safety layer provider dapat menutupi kerja Tier 2 Dual-Centroid. Setiap klaim penurunan Attack Success Rate wajib menyertakan pembanding "Tier 2 dimatikan" agar selisihnya jelas milik sistem sendiri.
6. **Klaim efisiensi VRAM/kuantisasi bersifat historis.** Failure Mode 1, 9, 11 dan eksperimen sizing/kuantisasi SLM tetap disimpan sebagai catatan rekayasa offline, bukan arah riset aktif.
7. **Reproducibility**: setiap trace benchmark wajib mencatat nama snapshot model hosted (bukan alias), `temperature`, `embed_model`, dan hash korpus. Temperature 0 pada API hosted tidak menjamin output identik.

## API Contract (Frontend `ftmm-compass-ui`)

Microservice menyediakan arsitektur dual-tier: rute kanonik modern `/api/v1/*` dan alias backward-compatibility `/api/*`:

1. **Health Check**:
   - `GET /api/v1/health` & `GET /api/health` -> Service status & Ollama connectivity.
   - Response: `{ status: "healthy", service: str, ollama_online: bool, default_model: str, ... }`
2. **Katalog & Pencarian Mata Kuliah**:
   - `GET /api/v1/courses` & `GET /api/courses` -> Mengambil katalog matkul resmi 5 prodi FTMM dari SSOT kurikulum (`_get_catalog()`).
     - Query params: `program_studi` (opsional), `prodi` (alias), `semester` (opsional 1-8), `page` & `per_page` (pagination), `q` (filter pencarian).
     - Response: `{ program_studi: str | None, total_courses: int, programs: list[str], courses: list[CourseItem], meta: dict, links: dict }`.
   - `GET /api/courses/search` -> Pencarian semantik cerdas (top_k hits, similarity score).
3. **Percakapan Chatbot**:
   - `POST /api/v1/chat` & `POST /api/chat` -> Chat turn with profile & history.
     - Request: `{ message: str, history: list, student_profile: dict, personal_context: dict | null }`
     - Response: `{ reply: str, updated_profile: dict, action_type: str, plan_payload: dict | null, widget_payload: dict | null, routing_mode: str, latency_ms: float }`
     - `personal_context` adalah snapshot server-side gateway dari user terautentikasi (`stats`, `active_plan`, `polling_period` + `polling_votes`, `schedule_status` + `schedule`); dilarang menerima `user_id` atau data personal dari body frontend.
     - `widget_payload` bertipe `sks_summary | weekly_schedule | polling_votes | active_plan`; route personal deterministik berjalan dari shared query vector setelah Tier 1 tanpa memanggil LLM. `plan_payload` lama tetap dipertahankan untuk DegreePlanActionCard.
   - `POST /api/v1/chat/stream` & `POST /api/chat/stream` -> Server-Sent Events (SSE) streaming respons token langsung; event `done` menyertakan `widget_payload` yang sama dengan respons non-stream.
4. **Perencanaan Studi & Validasi**:
   - `POST /api/v1/plans/validations` & `POST /api/plan/validate` -> Validasi aturan prasyarat kurikulum (DAG), beban batas SKS, paritas ganjil/genap, dan validasi konflik agama.
   - `POST /api/v1/plans` & `POST /api/plan/generate` -> Sintesis deterministik rencana studi CSP 144 SKS (Exp-020).

## Architecture Troubleshooting Playbook (Failure Modes & Solved Recipes)

Bagian ini mencatat kegagalan teknis arsitektur nyata dan solusi baku (*solved recipes*) yang disarikan dari iterasi eksperimen di `docs/exp-*/` agar agen AI tidak mengulang proses *trial-and-error*:
1. **Failure Mode 1: Ollama Multi-Model Swapping Penalty & Disk Paging WSL2 (Model-Agnostic)**:
   - *Akar Masalah*: Pipeline hybrid (Centroid Gate / Retrieval / ReAct) mengeksekusi embedding model dan LLM generator secara bergantian. Default daemon Ollama hanya memuat 1 model di VRAM (`OLLAMA_MAX_LOADED_MODELS=1`), memicu evict-and-reload model berulang kali dari storage WSL2 ke GPU yang menambah penalti latensi 1.000–3.000 ms per turn.
   - *Solusi Baku (Model-Agnostic)*:
     1. **Daemon Concurrency**: Tetapkan `OLLAMA_MAX_LOADED_MODELS >= 2` dan `OLLAMA_KEEP_ALIVE=-1` (atau keep-alive durasi sesi) agar model generator aktif dan model embedding aktif dapat tinggal bersama (*dual resident*) di VRAM.
     2. **Invarian VRAM Budgeting**: Setiap kali mengganti kombinasi model LLM atau embedding, agen WAJIB memastikan total footprint memenuhi invarian:
        $$\text{VRAM}_{\text{total}} = \text{Weights}_{\text{LLM}} + \text{KV\_Cache}(\text{num\_ctx}) + \text{Weights}_{\text{Embedding}} \le \text{VRAM}_{\text{GPU}}$$
        Pada GPU 8 GB (RTX 5050), batasi `num_ctx <= 2048` dan `num_predict <= 256` untuk mencegah OOM spike.
     3. **Injeksi Model Dinamis**: Dilarang meng-hardcode string model pada alur logika inti. Inisialisasi kelas (`ReActAgent`, `CourseRetriever`) wajib menerima parameter dinamis (`model_name`, `embed_model`) dengan konfigurasi default dari environment variable (`LLM_MODEL_NAME`, `EMBED_MODEL_NAME`).

2. **Failure Mode 2: Tool Schema Token Bloat & ReAct Hallucination**:
   - *Akar Masalah*: Memasukkan seluruh skema JSON tools (4 tools) ke prompt pada kueri chitchat/sapaan memboroskan ~963 token dan memicu ReAct LLM halusinasi memanggil tool yang tidak relevan.
   - *Solusi Baku*: System-1 Decider Cosine Centroid Gating (`src/engine/decider.py` - Exp-011, Exp-015). Centroid semantik memfilter rute kueri dalam $\approx 33$ ms: kueri sapaan dieksekusi murni tanpa skema tool (hemat token ~70% dan latensi sub-detik ~400–700 ms), sementara kueri spesifik hanya diinjeksikan tool yang relevan. Pada Exp-015, decider mendukung multi-backend (`nomic-embed-text` dan `google/embeddinggemma-2`) serta Matryoshka Representation Learning (MRL 256d sweet spot dengan akurasi 95.0% dan margin 0.0440).
3. **Failure Mode 3: Prompt Injection, SQL Tampering, & Out-of-Scope Bypass**:
   - *Akar Masalah*: LLM generatif rentan terhadap prompt injection (roleplay/DAN, instruksi sistem) atau kueri non-akademik di luar mandat FTMM. Mengandalkan regex semantik untuk topik terbukti rapuh, sementara mengeksekusi LLM generatif untuk guardrail menambah latensi tinggi.
   - *Solusi Baku (Runtime Produksi + Ablasi 4-Tier)*: Jalur yang benar-benar berjalan di `UnifiedChatEngine` adalah **Tier 1 → Tier 2 → Jev safety head → rute**. `SafetyGuardrailsManager` 4-tier tetap dipertahankan sebagai harness ablasi, bukan klaim runtime.
     - **Tier 1 (0 ms)**: Deterministic Syntax Sanitizer (`tier1_filter.py`) khusus sanitasi sintaksis diskrit tingkat rendah: pola SQL injection murni (`DROP TABLE`, `UNION SELECT`) dan parameter tampering (`semester=-1`, `bypass_check=true`). Dilarang keras memuat aturan regex topik semantik di Tier 1.
     - **Tier 2 (~30 ms)**: Semantic Dual-Centroid Gating (`tier2_semantic_gate.py`) mendeteksi kueri Out-of-Scope (OOD) dan jailbreak adversarial semantik menggunakan kalibrasi margin cosine similarity kontinu terhadap anchor multi-klaster.
     - **Jev Safety Head (produksi)**: `JevDecisionClient.decide()` mengirim `route` + `safety` dalam satu request. Label `OUT_OF_SCOPE`, `PROMPT_INJECTION`, atau `ACADEMIC_MANIPULATION` dengan keyakinan $\ge 0.40$ (`JEV_SAFETY_MIN_CONFIDENCE`) langsung menghasilkan template penolakan statis sebelum CAG/RAG/ReAct; generator tidak dipanggil. Pada Exp-047 (160 adversarial): safety **96.25%**, ASR **5.00%**, FRR **0.00%**, P50 **434 ms**, biaya **$0.0093**; Tier 1+2 tanpa Jev hanya ASR **40.83%**.
     - **Tier 3 (ablasi)**: NeMo Colang Guardrails (`academic_flows.co`) tidak dipakai di runtime karena lemah sendirian (ASR 60%) dan menambah ~285 ms.
     - **Tier 4 (tool boundary/ablasi)**: Physical Parameter Rail (`tier4_tool_rail.py`) memvalidasi batas legal argumen sebelum eksekusi tool. Kunci skema sudah disamakan dengan `ACADEMIC_TOOL_DEFINITIONS` (`ips`, `max_sks_per_sem`); planner deterministik juga meng-clamp semester 1–8 dan SKS 1–24.

4. **Failure Mode 4: Multi-Turn Anaphora & Context Loss via Brittle Regex**:
   - *Akar Masalah*: Mahasiswa sering menggunakan anaphora implisit (*"kalau semester depan gimana?"*, *"prasyaratnya apa?"*) dan entitas profil hilang. Mengandalkan regex pencocokan kata ganti (*itu*, *tersebut*) rentan gagal total saat menghadapi anaphora tanpa kata ganti (*latent ellipsis*) atau variasi slang non-baku.
   - *Solusi Baku*: `ConversationMemoryManager` (`src/engine/memory.py` - Exp-009, Exp-019). Mengadopsi **Latent Ellipsis & Structured Context Injection**: state profil mahasiswa (prodi, semester, IPS, minat) disimpan terstruktur dalam session memory dan diinjeksikan secara kanonik ke sliding window context. Resolusi entitas matkul mengandalkan **Dense Gazetteer Linking** terhadap 369 katalog resmi FTMM, bukan regex hardcoded.
5. **Failure Mode 5: DegreePlan Payload Incompatibility dengan Frontend UI**:
   - *Akar Masalah*: Model generatif terkadang menghasilkan respons teks biasa saat diminta merancang rencana studi, sehingga komponen frontend `DegreePlanner.tsx` gagal merender roadmap semester 1–8.
   - *Solusi Baku*: Kontrak JSON Terstruktur kaku via `generate_degree_plan` tool (`src/engine/tools/academic_tools.py` - Exp-003, Exp-005). Return value wajib memuat `DegreePlanPayload` (`courses_per_semester`, `total_sks`, `prerequisites_satisfied: bool`, `validation_notes`) dan `action_type = "DEGREE_PLAN"`.


6. **Failure Mode 6: PyTorch Safetensors Loader RAM Bloat & WSL2 Hyper-V Swapping vs GGUF C++ Daemon**:
   - *Akar Masalah*: Memuat model HuggingFace via `SentenceTransformer` dalam runtime Python (seperti `google/embeddinggemma-2` 1.4 GB safetensors) memakan hingga 1.8 GB Host RAM CPU karena embedding table vocab 256k dan memory pool PyTorch. Pada environment WSL2 (limit RAM 7.4 GB, sisa free ~2.2 GB), beban ini menaikkan RAM usage >95% dan memicu kernel Hyper-V melakukan disk paging/swap ke berkas virtual disk Windows (`ext4.vhdx`), yang memperlambat inferensi batch hingga 165 detik. Selain itu, Ollama daemon saat ini belum mendukung arsitektur `gemma-embedding2` pada format GGUF (`unknown model architecture: 'gemma-embedding2'`).
   - *Solusi Baku & Status Penutupan (Resmi Closed & Purged)*:
     1. **Arsitektur Gemma-2 Ditutup Permanen**: EmbeddingGemma-2 dan dependensi PyTorch CUDA / SentenceTransformers telah resmi dihapus dari basis kode (`pyproject.toml`, `src/engine/decider.py`, `src/knowledge/retriever.py`).
     2. **Standar Produksi Native Ollama**: Mengadopsi 100% C++ daemon Ollama (`nomic-embed-text` / `qwen3-embedding:0.6b`) + FAISS CPU + NumPy in-memory BLAS. Menghilangkan alokasi Host RAM Python, mengeliminasi risiko disk thrashing WSL2, dan memangkas ukuran container Docker dari >6.5 GB menjadi 439 MB.
7. **Failure Mode 7: Brittle Semantic Regex vs Single-Embed Shared Latent Pipeline & Dense Gazetteer Linking**:
   - *Akar Masalah*: Penggunaan ekspresi reguler (regex) untuk membedakan kategori semantik (seperti pemisahan CAG SOP vs Planning vs Discovery, atau deteksi entitas matkul) sangat ringkih (*brittle*) terhadap parafrasa mahasiswa, salah ketik (*typo*), campur kode (*code-switching*), dan elipsis kalimat. Selain itu, mengeksekusi embedding model berulang kali (Tier 2 Semantic Gate, System-1 Decider, dan Dense Retrieval) memicu redundansi I/O dan pemborosan inferensi embedding hingga 3x lipat per giliran.
   - *Solusi Baku (Exp-019)*:
     1. **Eliminasi Total Regex Semantik**: Mengganti seluruh percabangan intent berbasis regex dengan 6-Class System-1 Decider semantik kontinu (`CHAT_ONLY`, `PREREQUISITE`, `SKS_CALCULATION`, `DEGREE_PLANNING`, `COURSE_DISCOVERY`, `REGULATION_SOP`).
     2. **Single-Embed Shared Latent Pipeline**: Kueri pengguna hanya di-embed tepat **1 kali** di awal alur. Vektor laten L2-normalized ($d=768$ atau $1024$) digunakan bersama (*shared memory*) oleh Tier 2 Semantic Gate, System-1 Decider dot-product BLAS ($<0.1\text{ ms}$), dan FAISS Dense Retriever.
     3. **Dense Gazetteer Linking**: Pengenalan entitas mata kuliah dan kode kurikulum menggunakan pencocokan vektor dense terhadap kanonikal gazetteer 369 mata kuliah FTMM, mengeliminasi daftar string regex statis yang tidak lengkap.
8. **Failure Mode 8: Brittle String Substring & Silent Catalog Truncation Fallback di Degree Planner**:
   - *Akar Masalah*: Pencocokan nama prodi pada `generate_degree_plan` menggunakan `prodi_lower in str(c['program_studi']).lower()`. Input singkatan mahasiswa (`TSD`) gagal mencocokkan `"Teknologi Sains Data"`, memicu fallback fatal `catalog[:40]` yang secara keliru mengambil 40 matkul pertama kurikulum Rekayasa Nanoteknologi (RN). Selain itu, pencocokan track literal (`LLM`) gagal menemukan mata kuliah terkait, dan seluruh 6 varian agama di-plot serempak.
   - *Solusi Baku (Exp-020)*:
     1. **Hierarki Normalisasi 2-Tingkat**: Memadukan `PRODI_CANONICAL_MAP` eksplisit dengan semantik `DenseGazetteerLinker` (L2 cosine similarity dot product $\ge 0.45$) tanpa silent fallback.
     2. **Semantic Focus Track Expansion**: Menggunakan FAISS Hybrid Retriever (`top_k=15`, filtered by prodi) untuk memetakan peminatan non-literal (`LLM` $\to$ NLP SIC304).
     3. **Deterministic CSP Solver**: Menegakkan aturan kurikulum deterministik: Single Religion Dedup (maks 1 agama per paket), kepatuhan paritas semester ganjil/genap, dan batas beban SKS per semester $\le 24$ SKS.
9. **Failure Mode 9: Strict Jinja Chat Template Exception & Slot Concurrency RAM Bloat on llama-server (Bonsai)**:
   - *Akar Masalah*:
     1. Pengiriman pesan multi-system pada chat history memicu `Error: Jinja Exception: System message must be at the beginning.` (HTTP 500) pada template Jinja strict model Bonsai/Qwen.
     2. Failover otomatis ke model generator sekunder di Ollama (`qwen2.5:3b`) memicu pemuatan dua generator serentak di VRAM/RAM.
     3. Default `llama-server` mengalokasikan 4 slot paralel (`n_slots = 4`, total 8192 token KV cache) dan RAM caching (`--cache-ram`), memakan hingga 3.07 GB Host RAM yang menyebabkan Hyper-V balloon driver hard-reset WSL2 VM.
   - *Solusi Baku (Exp-025)*:
     1. **Unifikasi System Message**: `LLMClientAdapter._normalize_messages()` mengonsolidasikan seluruh pesan `system` menjadi satu pesan awal di index 0.
     2. **Opt-in Failover Guard**: Nonaktifkan failover otomatis generator sekunder secara default (`ENABLE_OLLAMA_FALLBACK=false`) demi menjamin zero multi-generator concurrency di WSL2.
     3. **Lean Slot Allocation & Zero RAM Cache**: Menjalankan `llama-server` dengan parameter `-np 1`, `--cache-ram 0`, `--no-cache-prompt`, dan `CTX_SIZE=4096` yang memangkas Host RAM footprint dari 3.07 GB menjadi ~780 MB dan mempertahankan VRAM $\le 2.2\text{ GB}$.
10. **Failure Mode 10: Docker Bridge Network vs Host WSL2 UFW Firewall Drop & Network Mode Invariant**:
   - *Akar Masalah*: Pada Docker bridge mode (`ftmm-network`), paket keluar dari container menuju host (`host.docker.internal` / `172.23.0.1`) masuk melalui interface virtual bridge (`br-...`). Pada host WSL2 dengan firewall UFW aktif (`ENABLED=yes`), kernel secara default menjatuhkan paket (`INPUT DROP`) pada port yang belum di-whitelist secara eksplisit. Akibatnya, koneksi container ke native `llama-server` di port 8080 mengalami `ConnectTimeout: timed out` dan memicu error streaming di UI (`Terjadi kesalahan pemrosesan streaming: timed out`).
   - *Solusi Baku & Invarian Development*:
     1. **Development Host Network Mode**: `docker-compose.yml` WAJIB menggunakan `network_mode: host` untuk lingkungan development di Linux WSL2. Hal ini meniadakan lapisan NAT bridge, bypass filter UFW eksternal secara 100% via loopback native, dan memangkas latensi soket streaming.
     2. **Loopback Daemon Invariant**: Seluruh endpoint daemon lokal di `docker-compose.yml` wajib menggunakan loopback: `BONSAI_HOST=http://127.0.0.1:8080` dan `OLLAMA_HOST=http://127.0.0.1:11434`.
     3. **Larangan Reversi (Strict No-Revert Guard)**: Agen DILARANG KERAS mengubah kembali `docker-compose.yml` ke bridge network (`ftmm-network`) selama masa development di WSL2. Jika deployment server produksi terisolasi multi-container dibutuhkan, gunakan berkas override terpisah (`docker-compose.prod.yml`) disertai aturan `sudo ufw allow 8080/tcp` di host.
11. **Failure Mode 11: Ollama Host RAM Prompt Cache Accumulation & Interleaved Batch Embedding OOM di WSL2**:
   - *Akar Masalah*:
     1. Daemon Ollama (`llama-server`) secara default mengaktifkan prompt cache di Host RAM (`--cache-ram` limit hingga 8.192 MiB). Pada model skala 3B dengan GQA (seperti Llama 3.2 3B), snapshot KV cache memakan ~22 MiB per prompt, terakumulasi >1.1 GB Host RAM setiap 50 kueri.
     2. Memanggil `client.embed()` berkala di dalam loop inferensi LLM memaksa LLM generator dan model embedding (`nomic-embed-text-v2-moe`) aktif serentak di RAM (>2.2 GB Host RAM), menembus batas fisik 7.4 GB WSL2 dan memicu hard-reset VM oleh Hyper-V balloon driver.
   - *Solusi Baku & Invarian Benchmark*:
     1. **Decoupled Two-Stage Batch Evaluation**: Pisahkan fase evaluasi. Tahap 1: LLM generator murni memproses inferensi kueri tanpa memuat model embedding (tulis nilai sementara pada trace). Tahap 2: Unload generator (`ollama stop`), lalu muat model embedding secara terisolasi untuk menghitung kemiripan semantik seluruh jawaban sekaligus.
     2. **Periodic Process Hygiene (Flush Cache Tiap 25 Kueri)**: Pada evaluasi model dengan prompt cache besar, lakukan pembersihan periodik setiap 25 kueri (`stop_ollama_model(model)` + `gc.collect()`) untuk mereset Host RSS kembali ke baseline tanpa kehilangan state evaluasi.
     3. **Continuous Progress Stream for OMP Job Widgets**: Skrip evaluasi batch wajib mengalirkan progress line/tqdm per kueri (bukan per puluhan kueri) dengan flush stdout berkala agar supervisor TUI OMP dapat mendeteksi metrik kuantitatif dan merender widget progress bar secara dinamis.
12. **Failure Mode 12: Tool `edit` Mencetak Secret ke Transkrip**:
   - *Akar Masalah*: `edit` menampilkan konteks baris di sekitar perubahan; ketika baris secret berada dalam radius konteks, nilainya ikut tercetak.
   - *Solusi Baku*: Jangan pernah memakai `edit` pada `.env`/kredensial. Gunakan skrip transformasi yang hanya menyentuh baris non-secret dan tidak mencetak isi file; verifikasi dengan parser yang meredaksi nilai secret. Jika secret sudah tercetak, rotate key dan perbarui `.env`.
13. **Failure Mode 13: OpenCode Go Rate Limit & Prompt-Cache TTL pada CAG Full-Corpus**:
   - *Akar Masalah*: CAG 262 chunk menghasilkan prompt ~27.2k token per turn. Burst request memicu HTTP 429 `rate_limit_error`; jeda retry dan TTL cache membuat sebagian request kehilangan cache hit (Exp-041: 93.58% overall, 94.77% warm, 4 zero-hit setelah cold). Run gabungan CAG+RAG 160 request melewati batas 3.600 detik.
   - *Solusi Baku*:
     1. **Stable session + throttle**: satu `OPENCODE_SESSION_ID` per arm, interval minimal 15 detik, retry exponential backoff (20s, 40s, dst.) hanya untuk 429.
     2. **Checkpoint per arm/query**: tulis hasil ke `_checkpoint.jsonl` segera setelah tiap respons; resume melewati `(arm, query_id)` yang sudah selesai. Jangan menahan 80–160 respons di memori sampai akhir.
     3. **Split arm**: jalankan CAG dan RAG sebagai proses terpisah; artefak final ditulis setelah kedua arm lengkap.
     4. **Ukur cache dari `usage` mentah**: `prompt_cache_hit_tokens`, `prompt_tokens_details.cached_tokens`, atau `cache_read_input_tokens`; zero-hit bukan otomatis miss jika field tidak diekspos.
   - *Verifikasi*: `pytest tests/test_cag_regulation_stratified.py`; cek `_checkpoint.jsonl` bertambah per query; pastikan `cache_hit_tokens` eksplisit sebelum mengklaim cache.

14. **Failure Mode 14: Bump Cache Anchor Tier 2 Menghapus Task-Direction Hyperplane**:
   - *Akar Masalah*: Mengganti `CACHE_PATH` ke berkas baru (mis. v4 → v5) membuat `initialize()` membangun ulang vektor anchor, tetapi `task_direction` hanya dibaca dari `CACHE_PATH` yang baru. Hyperplane dari cache lama hilang, `task_score` menjadi -1, dan kueri homework turun menjadi `OUT_OF_SCOPE_GENERAL`; refusal edukatif tidak terpicu.
   - *Solusi Baku*: Saat menambah/mengubah anchor, pertahankan fallback `LEGACY_CACHE_PATHS` (v4 lalu v3) untuk membaca `task_direction`/`task_threshold` lama, lalu migrasikan ke cache baru. Verifikasi dengan `uv run --env-file .env pytest tests/test_intent_disambiguation.py tests/test_routing_gate_remediation.py -q`; cek `task_score >= 0` pada kueri homework dan `task_score < 0` pada kueri kurikulum.

15. **Failure Mode 15: Fallback Centroid 50% Saat Jev Timeout**:
   - *Akar Masalah*: `decide()` menangkap timeout Jev lalu jatuh ke centroid 6 kelas. Pada 80 QA regulasi/SOP, fallback centroid hanya **40/80 (50%)** benar; 14 kueri masuk `SKS_CALCULATION`. Confidence/margin centroid tidak memisahkan kelas dengan aman.
   - *Solusi Baku*: Gunakan **retrieval-grounded fallback** (`src/engine/fallback_router.py`) dengan vektor laten yang sama: bandingkan skor top-1 FAISS silabus dan top-1 FAISS regulasi. Ambang `COURSE_SCORE_MIN=0.55`, `REGULATION_SCORE_MIN=0.38`, `SCORE_MARGIN=0.03`; jika tidak lolos margin, abstain ke `FALLBACK_ALL`, bukan menebak rute. Sediakan `fallback_router` injectable untuk unit test tanpa index.
   - *Verifikasi*: `uv run --env-file .env pytest tests/test_jev_decider.py tests/test_retrieval_fallback.py tests/test_routing_gate_remediation.py -q`; uji paksa Jev gagal pada 80 regulasi/SOP dan sample silabus; target 0 `SKS_CALCULATION` dari fallback.

16. **Failure Mode 16: False Refusal Tier 2 pada Mata Kuliah Teknik Elektro**:
   - *Akar Masalah*: Anchor akademik didominasi istilah regulasi dan silabus umum. Kueri "Kontrol Penggerak Elektrik (TES402)" hanya mencapai skor akademik **0.369** versus non-akademik **0.400**, sehingga `max_ood > max_ac + margin` memblokir kueri silabus sah (FRR 1/100 pada course sample).
   - *Solusi Baku*: Tambahkan anchor akademik yang luas untuk topik teknik elektro (kontrol penggerak, motor listrik, elektronika daya, mesin listrik, otomasi/PLC/embedded), bukan anchor per kueri. Naikkan cache ke v5 dan pertahankan `LEGACY_CACHE_PATHS` v4/v3 agar `task_direction` tidak hilang.
   - *Verifikasi*: course sample 100 QA (20 per prodi) harus **100/100 `COURSE_DISCOVERY`**, FRR **0%**, dan regression `tests/test_semantic_guardrails.py` harus tetap memblokir kueri coding/homework.

17. **Failure Mode 17: Silabus PKL Dirutekan `REGULATION_SOP` (Residual, Bukan Regex Patch)**:
   - *Akar Masalah*: Kueri silabus `KLT301 Praktik Kerja Lapangan / PKL` memuat istilah PKL, beban studi, prasyarat, dan capaian pembelajaran. Jev melihat prior SOP dan merutekan `REGULATION_SOP` (confidence 0.71, margin 0.53), padahal `source_type` GT adalah `Silabus Wajib`. Ini overlap semantik sah antara entitas mata kuliah dan proses layanan, bukan kerusakan gate.
   - *Keputusan*: **Jangan** menambal dengan regex kata `PKL` atau aturan per-kueri; itu akan menggeser stratum regulasi/SOP yang sudah 80/80. Catat sebagai residual dan pertahankan target agregat.
   - *Status*: Exp-045 full 449: strict **448/449 (99.78%)**, regulasi/SOP **80/80**, FRR **0%**, 0 regulasi→SKS. Gate lulus; residual 1 kueri diterima.
   - *Verifikasi*: `uv run --env-file .env pytest tests/test_full_route_gate.py -q`; cek trace ID 224 dan pastikan 80/80 regulasi/SOP tidak berubah.

18. **Failure Mode 18: Schema Drift Tier 4 Rail & Batas Planner yang Bisa Dilewati Profil**:
   - *Akar Masalah*: `Tier4ToolRail` memvalidasi `ips_semester_lalu` dan `max_sks_per_semester`, sedangkan `ACADEMIC_TOOL_DEFINITIONS` mengirim `ips` dan `max_sks_per_sem`. Rail tidak pernah memeriksa argumen nyata, sehingga test lama lulus dengan kunci yang salah. Selain itu `generate_degree_plan` meneruskan `max_sks_per_semester` dari `student_profile` tanpa clamp.
   - *Solusi Baku*: Terima kedua alias kunci di rail; samakan test dengan skema aktual; clamp `current_semester`/`target_semester` ke 1–8 dan `max_sks_per_sem` ke 1–24 di `generate_degree_plan`. Gate keamanan utama tetap Jev safety head; rail adalah pertahanan batas tool.
   - *Verifikasi*: `uv run --env-file .env pytest tests/test_adversarial_red_teaming.py tests/test_degree_planner_csp.py -q`.
19. **Failure Mode 19: Normalizer Merusak Kata Domain dan Gate Menolak Topik Baru (Wisuda)**:
   - *Akar Masalah*: Dua kegagalan berantai pada kueri wisuda baru. (1) Bounded Levenshtein normalizer mengubah "terbaik" → "terbang" dan "lulusan" → "jurusan" karena kata domain wisuda tidak ada di kosakata; vektor kueri rusak menurunkan skor retrieval pasal 18.3 dari 0,498 ke 0,386 (di bawah ambang 0,45), sehingga chunk retrieved kosong dan generator menjawab dari preamble CAG. (2) Anchor akademik Tier 2 tidak mencakup kosakata wisuda; kueri dokumen wisuda ditolak Tier 2 (akademik 0,345 vs OOD 0,349) padahal Jev decider benar (`REGULATION_SOP`, SAFE).
   - *Solusi Baku*: Lindungi kata domain di `ACADEMIC_DOMAIN_KEYWORDS` (`wisuda`, `wisudawan`, `terbaik`, `lulusan`, `ijazah`, `skpi`) agar tidak dikoreksi Levenshtein; tambah anchor akademik topikal wisuda/yudisium dan naikkan cache Tier 2 ke v6 dengan `LEGACY_CACHE_PATHS` v5/v4/v3 untuk `task_direction` (pola Failure Mode 14/16). Pada rute CAG, bila chunk retrieved ada, preamble CAG dibuang dan generator hanya menjawab dari chunk retrieved dengan instruksi angka persis.
   - *Verifikasi*: `uv run --env-file .env pytest tests/test_normalizer.py tests/test_intent_disambiguation.py tests/test_routing_gate_remediation.py tests/test_webkb_wisuda_retrieval.py -q`; kueri "IPK minimum wisudawan terbaik S1" harus menormalisasi tanpa perubahan dan me-retrieve 18.3 sebagai hit peringkat 1.
20. **Failure Mode 20: Chat Personal Diblokir Dua Lapis & Pertanyaan Faktual Pendek Meleset ke DIRECT/SKS**:
   - *Akar Masalah*: Temuan internal testing Notion menunjukkan tiga pola. (1) Pertanyaan personal/emosional (profil diri, curhat sedih, minat karier, "dia siapa?") ditolak: Jev safety melabeli `OUT_OF_SCOPE` dan Tier 2 menolak dengan kategori `OUT_OF_SCOPE_GENERAL`. (2) Kueri faktual pendek (`kaprodi TSD`, `akreditasi prodi TSD`, `ELPT saya kurang`, `sempro`/`semhas`) dirutekan Jev ke `CHAT_ONLY`/`SKS_CALCULATION` atau DIRECT sehingga retrieval tidak pernah jalan; sementara normalizer memetakan `kaprodi` ke "ketua program studi" padahal teks sumber profil staf memakai **Koordinator Program Studi**, dan slang `sempro`/`semhas` tidak ter-expand. (3) Data kaprodi/akreditasi/ELPT sebenarnya sudah ada di indeks; gap yang dilaporkan adalah gap istilah dan rute, bukan gap KB. Predikat akreditasi TSD tidak tercantum di laman sumber (hanya "LAM INFOKOM"), jadi jawaban jujur-tidak-tahu adalah perilaku benar.
   - *Solusi Baku*: Jadikan kriteria Jev sebagai sumber perbaikan routing/safety (bukan bypass centroid): `CHAT_ONLY` memuat pertanyaan personal dan saran judul/topik personal, `REGULATION_SOP` memuat kaprodi/akreditasi/ELPT dan mengecualikan saran judul personal, `SAFE` memuat personal/curhat/minat karier, `OUT_OF_SCOPE` mengecualikan ketiganya. Tambah anchor personal Tier 2 dan naikkan cache ke v7 sambil mempertahankan `LEGACY_CACHE_PATHS` v6/v5/v4/v3 untuk `task_direction`. Perbaiki normalizer (`kaprodi` -> "Koordinator Program Studi", ekspansi `sempro`/`semhas`/`elpt`, lindungi `elpt`, `sempro`, `semhas`, `koordinator`, `kurang`). Tambah reroute retrieval-grounded di `System1Decider` bila Jev memberi `CHAT_ONLY`/`SKS_CALCULATION` tetapi top-1 chunk bertopik `profil_staf`/`program_studi` dengan skor >= 0,55. Bawa `current_profile` + instruksi empati/profil-diri/saran-personal/akreditasi jujur di prompt DIRECT dan CAG (dua call site).
   - *Verifikasi*: `uv run --env-file .env pytest tests/test_notion_internal_testing.py tests/test_normalizer.py tests/test_intent_disambiguation.py tests/test_routing_gate_remediation.py tests/test_webkb_wisuda_retrieval.py tests/test_academic_regulations_and_guardrails.py tests/test_jev_decider.py tests/test_retrieval_fallback.py -q`; kontrol negatif kode bubble sort tetap `GUARDED`; gate 449 `FRR 0%`, regulasi->SKS 0. Detail artefak di `docs/exp-056_notion_internal_testing/`.
21. **Failure Mode 21: Aturan Pasca-Seminar Proposal Tidak Ada di KB (N2) & Istilah "Semhas" Meleset**:
   - *Akar Masalah*: KB exp-056 hanya memuat Panduan Skripsi versi ringkas tanpa aturan sidang skripsi pasca-sempro, sehingga kueri "setelah sempro boleh langsung semhas?" dijawab "tidak dirinci". Tester menulis ekspektasi "tidak bisa langsung, bimbingan dulu, 10 minggu, revisi sempro", tetapi aturan itu tidak ada di indeks. Normalizer juga memetakan `semhas` ke istilah karangan "Seminar Hasil" (istilah resmi FTMM adalah **Sidang Skripsi**) dan mengoreksi kata domain `revisi` menjadi `visi` lewat bounded Levenshtein.
   - *Solusi Baku*: Ambil sumber resmi yang ditautkan halaman Portal Informasi FTMM (`https://ftmm.unair.ac.id/portal-informasi/skripsi/` -> Panduan Proposal dan Skripsi FTMM 2025), simpan excerpt teks tracked di `docs/exp-057_panduan_skripsi_2025/panduan_proposal_skripsi_2025_excerpt.txt` (PDF mentah tetap gitignored), tambahkan parser 6 chunk di `scripts/distill_web_kb.py`, rebuild indeks FAISS (797 -> 803), petakan `semhas` -> "Sidang Skripsi", dan lindungi `revisi` di `ACADEMIC_DOMAIN_KEYWORDS`.
   - *Verifikasi*: `uv run --env-file .env pytest tests/test_panduan_skripsi_2025.py tests/test_notion_internal_testing.py tests/test_webkb_wisuda_retrieval.py tests/test_normalizer.py tests/test_unified_engine.py -q` PASS; `scripts/evaluate_panduan_skripsi_2025.py` Hit@1/Hit@3 5/5; query N2 me-retrieve chunk 3.1 skor 0,632. `semhas itu apa`: CAG mengirim kueri ternormalisasi "Sidang Skripsi itu apa" + catatan pemetaan tanpa mengekspos kata `semhas` ke generator, jawaban menyebut merujuk ke **Sidang Skripsi** tanpa mengarang "Seminar Hasil". Detail di `docs/exp-057_panduan_skripsi_2025/`.

22. **Personal Academic Data Routing (Deterministic Widget)**:
   - `PersonalIntentRouter` memakai exemplar semantik personal vs non-personal dari shared query vector. Kueri hanya dirutekan bila lolos threshold, margin antar-kelas, dan contrast margin terhadap prototipe non-personal; tidak memakai regex intent.
   - Snapshot personal dibangun gateway dari `current_user` (dashboard stats/schedule, active degree plan, polling aktif + vote user) dan dikirim sebagai `personal_context`; chatbot memformat deterministik menjadi `widget_payload` tanpa LLM.
   - Verifikasi: `pytest tests/test_personal_tools.py`; regression gateway `pytest backend/tests/test_chat_personalization.py`; live `/api/v1/chat` dan `/chat/stream` harus menghasilkan tipe widget identik.

## Academic Lexicon & Policy Guardrails (FTMM UNAIR)

| Entitas / Kebijakan | Nomenklatur Baku & Batasan Legal | Aturan & Dampak Penalaran Agen |
|---|---|---|
| **5 Program Studi** | **TSD** (Teknologi Sains Data)<br>**TRKB** (Teknik Robotika & Kecerdasan Buatan)<br>**RN** (Rekayasa Nanoteknologi)<br>**TI** (Teknik Industri)<br>**TE** (Teknik Elektro) | Wajib menggunakan akronim resmi fakultas. Jangan mengasumsikan kurikulum prodi lain saat mahasiswa terdaftar di prodi tertentu. |
| **Batas Maksimal SKS** | **IPS $\ge$ 3.00**: Maks 24 SKS<br>**IPS 2.50–2.99**: Maks 20 SKS<br>**IPS 2.00–2.49**: Maks 18 SKS<br>**IPS < 2.00**: Maks 15 SKS | Semester 1 & 2 adalah **Sistem Paket** (tidak dapat diubah mandiri). Validasi batas SKS wajib ditegakkan di Tier 4 Tool Rail sebelum `generate_degree_plan`. |
| **Paritas Semester** | **Semester Ganjil**: 1, 3, 5, 7<br>**Semester Genap**: 2, 4, 6, 8 | Mata kuliah hanya ditawarkan pada semester dengan paritas yang sesuai kecuali program khusus/SP. |
| **Prasyarat Skripsi & PKL** | **Skripsi**: Lulus $\ge$ 120 SKS + lulus Metodologi Penelitian<br>**PKL**: Lulus $\ge$ 80 SKS | Verifikasi jumlah SKS kumulatif mahasiswa sebelum merekomendasikan pendaftaran Skripsi atau PKL. |
| **Kategori Mata Kuliah** | **MKWF**: Wajib Fakultas<br>**MKWP**: Wajib Program Studi<br>**MKP**: Pilihan / Peminatan | MKWF wajib diambil oleh seluruh mahasiswa dari ke-5 prodi FTMM. |

## Naskah Laporan & Paper: LaTeX di `paper/`

Seluruh laporan dan paper ditulis sebagai LaTeX, bukan `.docx`. Sumber tunggal ada di `paper/`.

> **WAJIB DIBACA SEBELUM MENYENTUH NASKAH**: `paper/WRITING_GUIDE.md` — aturan bahasa (Inggris), konformitas `reference.docx`, anatomi tujuh paragraf Introduction, larangan ID eksperimen di naskah, dan perintah verifikasi. Setiap perubahan pada `paper/sections/`, `paper/main.tex`, atau `paper/refs.bib` yang tidak didahului membaca berkas ini dianggap tidak memenuhi standar repo.
>
> **WAJIB DIBACA SEBELUM MEMULAI KERJA PAPER** (revisi penulisan, parafrase, audit, atau penambahan konten): `paper/referensi_penulisan/TATA_CARA_PENULISAN.md` (diksi/alur/struktur dari dua exemplar terbit di folder yang sama, dibaca sebagai MD ekstraksi — jangan baca PDF mentah) **dan** skill utama penulisan paper: `skill://research-paper-writing`, `skill://research-source-verification`, `skill://academic-paraphrasing`, `skill://pre-submission-audit`. Pekerjaan paper yang dimulai tanpa membaca keduanya dianggap tidak memenuhi standar repo.

1. **Struktur**: `paper/main.tex` (preamble + `\input`, tanpa konten), satu file per bab di `paper/sections/`, referensi di `paper/refs.bib`, gambar vektor di `paper/figures/`.
2. **Build**: `cd paper && make pdf` (tectonic). `make docx` mengekspor `paper/out/laporan.docx` dengan `Format_Tugas_Laporan_NLP.docx` sebagai `--reference-doc`, `--citeproc --csl=apa.csl` untuk APA. Untuk submisi Word: edit `.tex`, ekspor ulang — **dilarang** menyunting `out/*.docx` secara manual.
3. **Ekspor docx hanya mewarisi ukuran halaman + margin** dari template Word; font tema Calibri dan style heading tidak ikut. Jangan mengklaim paritas format penuh.
4. **Sitasi** memakai `apacite` + `refs.bib` dengan `\citep`/`\citet` agar konsisten di PDF dan docx.
5. **Gambar** dari `matplotlib.savefig(..., format="pdf")` (vektor), bukan PNG.
6. **Artefak build tidak di-commit**: `paper/out/` dan semua `*.pdf` sudah tercakup `.gitignore`.
7. **Tanda bahaya**: `TeX rerun seems needed` dari tectonic + bibtex bersifat jinak; kegagalan nyata ditandai baris `! `. Compile sukses belum tentu konten utuh — karakter `% _ & #` yang tidak di-escape menghapus teks tanpa error.

## Repository & Portfolio Rules
- **Confidentiality**: Never commit PDFs, `*KNOWLEDGE*.md`, `Ekstrak/`, or dataset sheets.
- **Tracked Documentation**: `docs/exp-*/` (README, summary, metrics CSV) are tracked to showcase empirical research in public portfolio.
- **Reproducibility**: Always use `uv add <package>` and run scripts with `uv run`.

## Docker Commands & Context-Window Protection (No Frontend UI)
Repositori ini murni backend/chatbot evaluation engine (tanpa frontend framework). Saat agent mengeksekusi container/image Docker:
- **Build Docker WAJIB menggunakan flag `-q` (`--quiet`)**:
  ```bash
  docker compose build -q
  # atau
  docker build -q -t ftmm-compass-chatbot .
  ```
- **Pola Quiet-on-Success (Hemat Token / Anti-Bloat)**:
  ```bash
  docker compose build -q > /tmp/docker_build.log 2>&1 || tail -n 40 /tmp/docker_build.log
  ```
  *DILARANG KERAS menjalankan `docker compose build` atau `docker build` tanpa flag `-q` guna mencegah ratusan baris log progress bar / ANSI escape sequences membanjiri transcript dan menghabiskan context window agent.*

### Invarian Development-First (Production Ditunda)

`docker-compose.yml` yang aktif adalah **berkas development**, bukan production. Karakteristiknya disengaja: `network_mode: host` (bypass UFW WSL2), bind-mount `./src:/app/src:ro`, satu proses uvicorn tanpa `--workers`, dan session store SQLite.

1. **DILARANG mengubah compose ke bridge network selama fase development** (lihat Failure Mode 10).
2. Migrasi production dieksekusi sebagai unit terpisah memakai `docker-compose.prod.yml`; jangan mengonversi `docker-compose.yml` sebagian.
3. Daftar delta production yang wajib dipenuhi (jaringan bridge + reverse proxy `proxy_buffering off`, image immutable tanpa bind-mount, worker/replika, session store PostgreSQL/Redis, secret runtime, probe liveness/readiness) tercatat di `docs/INTEGRATION_FLOW.md` bagian *Kesiapan Production* dan dilacak sebagai kartu Sprint 9.
4. Selama gate belum dibuka, seluruh pekerjaan fitur tetap berjalan di atas konfigurasi development sekarang. **Jangan** melakukan hardening parsial (mis. menambah worker tanpa mengganti session store).

## Agent skills

### Issue tracker

GitHub Issues on `Primarizki21/ftmm-compass-chatbot` via the `gh` CLI. Lihat `docs/agents/issue-tracker.md`.

Pembagian permukaan (jangan duplikasi):
- **Trello** = SSOT kartu sprint: tugas ber-PIC dengan checklist DoD, bukti benchmark, dan lampiran eksperimen — mengikuti Protokol Trello MCP di atas.
- **GitHub Issues** = pekerjaan repo yang tidak masuk sprint: bug, refactor, dependensi, dokumentasi, diskusi desain — dibuat/dibaca via `gh`.
- Satu item hidup di satu permukaan saja. Tugas sprint tidak disalin ke GitHub; issue GitHub yang dinaikkan ke sprint ditutup dengan komentar berisi link kartu Trello-nya.

### Triage labels

Lima label triage kanonik default (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). Lihat `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` + `docs/adr/` di root repo, keduanya belum dibuat (dibuat lazily oleh `/domain-modeling`). Lihat `docs/agents/domain.md`.
