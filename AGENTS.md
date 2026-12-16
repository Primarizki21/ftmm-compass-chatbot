# AGENTS.md - FTMM Compass Chatbot Backend

## Project Overview
Backend service dan evaluation engine untuk chatbot akademik FTMM COMPASS (frontend: `~/project/ftmm-compass-ui`). Mengambil alih tugas riset AI/Chatbot PIC Nauval & Ario (Trello board `FTMM COMPASS`). Fokus: implementasi dan evaluasi **Hybrid RAG-CAG** vs Pure RAG vs Pure CAG dengan retrieval lokal FAISS + embedding Ollama, generator hosted.

## Mandatory Agent Workflow (4 Fase)

### Fase 1 — Skill, Memory, & Ground Truth Intake
- Baca skill yang relevan sebelum mengerjakan (`skill://karpathy-guidelines`, `antislop`, `j-space`; `api-design` untuk endpoint/schema; `docker-patterns` untuk Docker). Ikuti juga CodeGraph/Graphify policy global; untuk kode di repo ini utamakan `codegraph_explore` / `codegraph explore` dan `graphify query`, lalu baca range baris sempit (`path:file.py:N-M`) — dilarang blind read berkas utuh >50 baris.
- **Memory proaktif (WAJIB)**: memory tidak auto-inject. Sebelum tugas non-trivial, panggil `memory_search(query="<istilah tugas>", project="ftmm-compass-chatbot")`; sebelum mengulang fix yang gagal, cari category `failure`/`tool-quirk`. Setelah menemukan kejadian durable (error, keputusan arsitektur, preferensi user, konvensi), simpan via `memory_add`/`memory_replace` (jangan duplikasi topik). Jangan simpan progres tugas atau log sesi.
- Baca `docs/EXPERIMENT_LEDGER.md` sebelum merancang/menjalankan eksperimen baru.
- Protokol penelusuran: makro `graphify-out/graph.json` / `graphify query`; meso `codegraph_explore`; mikro `grep`/`find` literal + range read hanya bila simbol tak ditemukan.

### Fase 2 — Low-Level Task Decomposition
- To-do harus konkret (file, fungsi, tipe argumen, target metrik/latensi ms, path output); dilarang to-do abstrak.
- Kode low-level: operasi numerik/matriks langsung (`numpy`), index `faiss`, prompt string/Ollama SDK langsung. Dilarang membungkus alur ke framework agent/chain black-box yang menyembunyikan prompt, latensi, atau vector search. Catat `retrieval_latency_ms` via `time.perf_counter()`, token eksak, dan raw cosine similarity.
- Jika diminta plan: sajikan low-level plan dengan path + nomor baris, kontrak REST API (method, URL, status code, error envelope `{ "error": { "code", "message", "details" } }`), diagram Mermaid, dan kriteria verifikasi terukur.

### Fase 3 — Empirical Verification & Evidence Logging
- Verifikasi hasil secara empiris (`uv run pytest`, smoke test, benchmark) sebelum menyatakan selesai.
- Eksperimen/evaluasi baru wajib di `docs/exp-XXX_<slug>/` (append-only) memuat `README.md`, `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`. Satu siklus commit wajib memuat: artefak `docs/exp-XXX_<slug>/`, skrip `scripts/evaluate_<slug>.py` (+ ingest bila ada), test `tests/test_<slug>.py`, dan update `docs/EXPERIMENT_LEDGER.md`. Dilarang meninggalkan skrip/berkas eksperimen sebagai untracked.
- Sinkronisasi dokumen pasca-eksperimen (satu commit): `docs/EXPERIMENT_LEDGER.md`; tambah Solved Recipe di AGENTS.md bila ada mitigasi/invarian/tradeoff baru; `docs/INTEGRATION_FLOW.md`; sesuai kebutuhan `TRELLO_KNOWLEDGE.md` (kartu Trello tidak lagi rutin dipakai).
- Skrip iteratif/batch wajib progress real-time in-place (`\r` + `flush=True` atau `tqdm`), bukan baris baru per iterasi; tampilkan metrik kontekstual (indeks/total, persen, TPS/TTFT, chunks/s, ETA, sukses/gagal). Dilarang ad-hoc patch script (`apply_*.py`, `patch_*.py`, `fix_*.py`, `run_test.py`) di root; logika masuk `src/` (`src.engine`, `src.guardrails`, `src.knowledge`, `src.api`, `src.evaluation`).
- Eksperimen yang dieksekusi di repo eval wajib mencatat commit SHA repo eval, manifest `results/<run>/run.json`, snapshot model, embed model, dan hash korpus di ledger repo ini.

### Fase 4 — Atomic Commit & Integrity Gate
- Setelah verifikasi PASS, langsung commit di turn yang sama (tanpa menunggu konfirmasi). Pesan conventional commit deskriptif.
- Sebelum commit: `codegraph sync .` lalu pastikan `codegraph status .` menunjukkan index up to date; jalankan `graphify --update` bila ada modul/dokumen baru.
- Turn selesai hanya jika `git status -s` bersih: berkas tugas di-commit; sisa pekerjaan valid sebelumnya divalidasi via pytest lalu commit terpisah; modifikasi tak dikenal dilaporkan ke pengguna. Hapus berkas scratch/tmp/`.bak` sebelum commit.
- Berkas biner/vektor/model/arsip >5 MB (`*.faiss`, `*.pkl`, `*.bin`, `*.pt`, zip) dilarang di-commit tanpa konfirmasi pengguna; artefak publik di `docs/` hanya teks (md/csv/json/jsonl).
- Git/PR: ikuti aturan global (jangan push `main`, jangan force push, jangan merge PR). Repo-specific: pre-flight bila sedang di `main` dengan perubahan belum di-commit, buat/pindah ke branch fitur; satu PR per workstream dan jangan buka PR baru untuk lanjutan workstream yang sama; `main` lokal hanya fast-forward dari `origin/main`. Jika remote minta kredensial, hentikan dan laporkan perintahnya.

### Protokol Laporan Status
Jika diminta status/progres: sajikan (1) tanggal, sprint aktif, SHA & status working tree, status Ollama 11434 / llama-server 8080; (2) tabel kartu Trello hanya bila relevan; (3) ringkasan 2–3 metrik eksperimen terbaru dari ledger; (4) gap riset vs production readiness; (5) 2–3 opsi tindakan konkret; (6) satu diagram Mermaid pipeline aktif. Tanpa basa-basi marketing.

## Hardware & Local Environment
- Host: Linux WSL2, Python ≥3.12, `uv`. GPU NVIDIA RTX 5050 Laptop 8 GB; budget VRAM lokal ≤7.000 MiB.
- Service: FastAPI port `8000` via `docker-compose.yml` (`network_mode: host`); generator hosted OpenAI-compatible `/v1/chat/completions` via `OPENCODE_BASE_URL` + `OPENCODE_API_KEY` (`LLM_BACKEND=opencode`; OpenAI/9router legacy opsional); Ollama daemon port `11434` wajib aktif untuk embedding native `nomic-embed-text-v2-moe` (768 dim, harus sama dengan pembangun index FAISS); `llama-server` port `8080` opsional untuk eksperimen offline.
- Generator lokal (`LLM_BACKEND=ollama`/`bonsai`) hanya untuk offline/diagnostik; catatan VRAM/swap playbook historis bukan arah riset aktif.
- Model wajib dinamis via env (`LLM_MODEL_NAME`, `EMBED_MODEL_NAME`, `LLAMA_SERVER_URL`); dilarang hardcode nama model di logika inti.

## SSOT Knowledge & Architecture Routing

| Domain | Berkas SSOT | Catatan |
|---|---|---|
| Master ledger eksperimen | `docs/EXPERIMENT_LEDGER.md`, `docs/exp-*/` | Wajib baca sebelum eksperimen baru; append-only |
| Knowledge graph arsitektur | `graphify-out/` (`graph.json`, `GRAPH_REPORT.md`, `graph.html`) | Sync via `graphify --update` |
| Code intelligence | `.codegraph/` | Sync via `codegraph sync .` |
| Alur integrasi & tier | `docs/INTEGRATION_FLOW.md` | 4-tier, guardrails, System-1, API gateway, DB, kesiapan production |
| Diagram arsitektur visual | `docs/architecture/ftmm_compass_integration_flow.drawio.xml` | SSOT Draw.io; sync jika alur/modul berubah |
| Flowchart pipeline | `docs/architecture/ftmm_compass_pipeline_flowchart.png` & `.pdf` | Digenerate `scripts/generate_architecture_flowchart.py` |
| Kamus istilah visual | `docs/VISUAL_TERMINOLOGY_GUIDE.md` | Terminologi teknis kanonik (English baku) |
| Master kurikulum & SOP | `KNOWLEDGE_BASE.md` *(gitignored)* | Cache kurikulum 5 prodi, aturan SKS, prasyarat, SOP |
| JSON kurikulum SSOT | `data/courses_catalog.json` *(gitignored)* | 369 MK; edit di sini lalu `scripts/ingest_faiss.py` |
| Ekstrak kurikulum JSON | `Ekstrak/` *(gitignored)* | Data mentah 5 prodi |
| Drive & GT registry | `DRIVE_KNOWLEDGE.md` *(gitignored)* | Folder ID & Spreadsheet GT |
| Master evaluasi QA | `data/ground_truth/gt_master.json`, tab `GT_MASTER` | 449 QA (369 silabus + 80 regulasi/SOP) |
| Registri Trello/PIC | `TRELLO_KNOWLEDGE.md` *(gitignored)* | ID board/list/member; Trello tidak lagi rutin dipakai; MCP trello dinonaktifkan |
| Bibliografi literatur | `data/ground_truth/literatur.json` (SSOT) + `literatur.csv` (turunan) | Diedit hanya di JSON; CSV via `scripts/export_literatur_csv.py` |
| Paper/LaTeX | `paper/`, `paper/WRITING_GUIDE.md`, `paper/referensi_penulisan/` | Sumber tunggal naskah; lihat section Paper |
| Colang flows | `src/guardrails/config/academic_flows.co` | Guardrail NeMo (ablasi) |
| Makalah ilmiah | `papers/` (PDF gitignored, `.md` tracked) | Baca `papers/LITERATURE_INDEX.md` lalu `papers/<slug>.md` |
| Skill & issue docs | `docs/agents/issue-tracker.md`, `triage-labels.md`, `domain.md` | Issue via `gh` CLI repo `Primarizki21/ftmm-compass-chatbot` |

### Google Spreadsheet Ground Truth Protocol
Spreadsheet master `1jR0Hj3NBBvUv3NDfbU_-pPDIWB7EaDfJk5E7-7SoKSM` adalah SSOT eksternal evaluasi. Tab aktif: `GT_MASTER` (1428033810), `Katalog_Mata_Kuliah_369` (1415192961), `Literatur` (1603934730), `Alur Pengajuan Akademik` (1017899153), `PanduanAkademik` (508469847), `PanduanPKL` (224932205), `PanduanSkripsi` (1105412692), `PanduanYudisium` (1174137261), `Sheet1` (0). Tab `(OLD)` sudah dihapus; cadangan `data/archive/old_sheets/*.csv` terlarang untuk benchmark baru. Sinkronisasi lokal-dulu: `uv run python scripts/sync_drive_ground_truth.py`; ekspor cloud on-demand `scripts/export_gt_master_and_literatur.py` (token OAuth sering kedaluwarsa, jangan blokir riset). Entri literatur wajib ber-DOI/arXiv dan lolos cek OpenAlex/Crossref/arXiv sebelum masuk; entri tanpa jejak dihapus, duplikat digabung; dilarang entri fiktif.

### Repo Saudara: `FTMM_Compass_chatbot_eval` (Harness Evaluasi)
Repo ini pemilik perilaku aplikasi & dataset (SSOT); repo eval menyalin implementasi retrieval/prompt/chunk dan memiliki harness Streamlit. Kontrak:
1. Format chunk, BM25, `RRF_K=60`, prompt sistem/reformulasi, `top_k`, model embedding, `EMBED_DIMENSION` harus sama antar repo; perubahan di sini = mirror ke repo eval + rebuild FAISS.
2. Dataset (`gt_master.json`, `courses_catalog.json`, `KNOWLEDGE_BASE.md`) hanya diubah di repo ini.
3. Artefak (`results/`, `index/`, `knowledge_base/`, `chat_logs/`) tidak boleh berpindah repo.
4. Kelas A (eksplorasi kandidat: BM25S, SPLADE, ColBERT, DPR, variasi `k`) hanya di repo eval, nol efek ke produksi. Kelas B (validasi metode yang sudah di produksi) wajib mirror implementasi dulu → ukur → baru ubah ambang/kode di sini.
5. Buku induk publik tetap di `docs/exp-*/` + `docs/EXPERIMENT_LEDGER.md`; `docs/ledger/` repo eval hanya registry run. Urutan konflik: kode+test repo ini > `README.md` > AGENTS repo eval > ingatan agent. Jangan ubah `main`/push/commit dataset-hasil di repo eval.

## Anti-Pattern Guards (Repo Hygiene)
1. **Larangan regex/heuristik untuk topik, intent, atau semantik**: regex hanya untuk sanitasi sintaks Tier 1 (SQL injection murni, parameter tampering numerik) dan ekstraksi entitas berpola baku (kode MK, semester, IPS). Deteksi topik/OOD/rute wajib representasi semantik kontinu (embedding, semantic routing, centroid margin).
2. **Optimasi lokal WSL2**: set `os.environ["TOKENIZERS_PARALLELISM"] = "false"` dan `torch.set_num_threads(4)` untuk skrip NLP/transformer; unload model Ollama tidak aktif saat ingest/embedding batch; quantization-first (≤500 MB) untuk model lokal sekunder; tanpa dump intermediate ke disk (in-memory); wajib **decoupled two-stage batch evaluation** — jangan panggil embed di dalam loop inferensi LLM.
3. **Visual arsitektur**: skrip `scripts/generate_architecture_flowchart.py` berbasis matplotlib `Agg` (headless), ekspor PNG 300 DPI + PDF vektor ke `docs/architecture/`. Simpul baku: oval start/end, rectangle process, diamond decision, card alert. Snap point di tengah sisi; percabangan 1-to-N dari satu titik → busline horizontal → ortogonal; penggabungan N-to-1 pakai kolektor. Dilarang Mermaid/XML mentah untuk flowchart grafis yang diminta. Dilarang menulis path modul/berkas atau nama `.py` di diagram/visual publik.
4. **Artefak publik & kartu**: dilarang mencantumkan ID `exp-XXX` di kartu Trello, diagram publik, presentasi, laporan akhir; `exp-XXX` hanya di ledger, nama folder `docs/exp-XXX_<slug>/`, skrip evaluasi, dan diskusi internal. Dilarang hardcode jumlah paper/baris di judul kartu/Drive/tab; dilarang hardcode angka pada artefak publik. Istilah teknis kanonik wajib English baku (lihat `docs/VISUAL_TERMINOLOGY_GUIDE.md`).
5. **Literatur & paper (`papers/`)**: protokol 4-permukaan — (a) PDF `papers/<slug>.pdf` (gitignored) + ekstrak `papers/<slug>.md` (metadata, abstrak, formulasi matematis, pemetaan modul) + update tabel `papers/README.md`; (b) entri 5 kolom (`judul`, `penulis`, `tahun`, `abstrak`, `artinya untuk project ini`) di `data/ground_truth/literatur.json` + `uv run pytest tests/test_gt_master_and_literatur.py`; (c) upload PDF ke Google Drive folder `Paper Referensi` (`12CBZOeKl-K5ThWAWh2--LHwR_3TIHRF4`) dengan paritas 100%; (d) sync Spreadsheet literatur on-demand. Ekstraksi via `uv run python papers/extract_paper_to_md.py papers/<file>.pdf` (`--all-in-papers` untuk semua) dan `papers/build_literature_index.py`. PDF biner tidak boleh di-commit/dibaca mentah ke konteks; baca `.md` hasil ekstraksi.
6. **Kurikulum JSON SSOT**: dilarang manipulasi `.faiss`/`.pkl` langsung. Edit `data/courses_catalog.json` (field wajib `kode_mk`, `nama_mk`, `sks` int 1–20, `semester` int 1–8, `program_studi`), validasi `uv run python scripts/ingest_faiss.py --validate-only`, kompilasi `uv run python scripts/ingest_faiss.py`.
7. **Ground Truth**: dilarang memakai tab `(OLD)` atau berkas parsial lama (`google_drive_gt.json` 214 baris). Evaluasi RAGAS/BERTScore/retrieval wajib `data/ground_truth/gt_master.json` atau `GT_MASTER`; sync dulu via `scripts/sync_drive_ground_truth.py`.
8. **Secret files**: dilarang memakai `edit`/`write` pada `.env` atau berkas berisi token (konteks baris ikut tercetak). Sunting lewat skrip/heredoc tanpa echo nilai; verifikasi dengan parser yang meredaksi. Jika secret bocor ke transkrip, rotate key dan perbarui `.env`.
9. **Docker build**: wajib `-q`/`--quiet`; pola quiet-on-success: `docker compose build -q > /tmp/docker_build.log 2>&1 || tail -n 40 /tmp/docker_build.log`.

## Core Architecture: Hybrid RAG-CAG
- **CAG**: pengetahuan inti statis (regulasi akademik, batas SKS, kriteria kelulusan, profil fakultas) via prompt prefix cached / chunk ter-retrieve.
- **RAG**: data granular panjang (silabus, prasyarat DAG, MK pilihan, jadwal) via FAISS dense + Ollama embedding.
- **Router / Single-Embed Shared Latent Pipeline**: kueri di-embed 1x (`nomic-embed-text-v2-moe`, 768d), vektor sama dipakai Tier 2 Semantic Gate, System-1 Decider (dot-product BLAS), dan Dense Retriever. Kelas: `CHAT_ONLY`, `PREREQUISITE`, `SKS_CALCULATION`, `DEGREE_PLANNING`, `COURSE_DISCOVERY`, `REGULATION_SOP`; rute CAG (regulasi/SOP), RAG (silabus/prasyarat), Hybrid (planning/karier), Guarded (OOD).
- **Jev Decision Model (produksi)**: model keputusan non-autoregresif di luar generator; mengembalikan label rute + probabilitas 6 kelas + safety; timeout/invalid → retrieval-grounded fallback (`src/engine/fallback_router.py`), bukan tebak centroid. Generator DeepSeek V4.1 Flash (`reasoning_effort: "none"`) hanya mensintesis jawaban tool. Endpoint chat `https://opencode.ai/inference/go/openai/v1/chat/completions` (header `x-opencode-session`), decision `https://opencode.ai/inference/go/systemone/v1/systemone`; satu API key.
- **Metrik terbaru (SSOT: ledger)**: exp-046 (449 QA fresh): tool-only 369, generator 80, P50 220.7 ms, 41.7 token/turn, routing 99.78%, FRR 0.00%, fact recall 59.04%, Hit@3 99.73%; exp-047 (160 adversarial): safety 96.25%, ASR 5.00%, FRR 0.00%, P50 434 ms. Jev routing exp-037: 100% (6 kelas, n=92), 98.66% (GT_MASTER 2 kelas, n=449). Angka lain (exp-033–040) di ledger.

### Research Scope Guard (Generator Hosted, Fokus Retrieval)
1. Generator = renderer tetap (`LLM_BACKEND=opencode`, DeepSeek V4.1 Flash); kualitas generasi tidak dievaluasi sebagai kontribusi; jangan rancang benchmark BERTScore/ROUGE/RAGAS jawaban.
2. Objek riset = retrieval, routing, guardrails. Metrik baku: `Hit@k`, `Recall@k`, `MRR`, `nDCG@k`, akurasi System-1, p50/p95 latensi, token/rupiah per giliran.
3. Embedding tetap lokal dan bagian objek riset; ganti model embedding = re-ingest FAISS **dan** re-kalibrasi centroid Decider (satu paket).
4. Decider tidak terpengaruh pergantian generator (dot-product centroid, bukan LLM).
5. Klaim penurunan ASR wajib ablasi pembanding "Tier 2 dimatikan"; safety provider dapat menutupi kerja Tier 2.
6. Klaim efisiensi VRAM/kuantisasi/sizing SLM bersifat historis (catatan rekayasa offline), bukan arah riset aktif.
7. Reproducibility: trace wajib mencatat snapshot model hosted (bukan alias), `temperature`, `embed_model`, hash korpus. Temperature 0 tidak menjamin output identik.

## API Contract (Frontend `ftmm-compass-ui`)
**WAJIB BACA `docs/API_DOCUMENTATION.md` sebelum mengubah endpoint/schema**; kontrak di kode + test menang. Ringkas: dual-tier `/api/v1/*` kanonik dan alias `/api/*`. Endpoint inti: `GET /health`; `GET /courses` (filter `program_studi`/`prodi`, `semester`, `page`/`per_page`, `q`, response `meta`/`links`), `GET /courses/search`; `POST /chat` + `/chat/stream` (SSE event `done` menyertakan `widget_payload`), `personal_context` snapshot server-side gateway (`stats`, `active_plan`, `polling_period`+`polling_votes`, `schedule_status`+`schedule`) — dilarang terima `user_id`/data personal dari body; `widget_payload` bertipe `sks_summary | weekly_schedule | polling_votes | active_plan`; `plan_payload` lama tetap untuk `DegreePlanActionCard`. `POST /plans/validations` / `/plan/validate`; `POST /plans` / `/plan/generate` (CSP 144 SKS). **Personal routing deterministik (FM22)**: `PersonalIntentRouter` memakai exemplar semantik personal vs non-personal dari shared query vector (threshold + margin + contrast margin); lolos → widget diff-format tanpa LLM; live `/chat` dan `/chat/stream` harus menghasilkan tipe widget identik. Verifikasi: `pytest tests/test_personal_tools.py` + regression gateway `backend/tests/test_chat_personalization.py`.

## Architecture Troubleshooting Playbook (Solved Recipes)
Detail eksperimen di `docs/EXPERIMENT_LEDGER.md` & `docs/exp-*/`. Mode historis offline (Ollama multi-model VRAM swap, PyTorch Gemma-2 RAM, llama-server Bonsai Jinja/slots, Ollama prompt-cache RAM) sudah dipurge/histori dan tidak dipakai di stack hosted.

| Mode | Aturan baku |
|---|---|
| Safety & guardrails (FM3) | Runtime: Tier 1 sanitasi sintaks (0 ms) → Tier 2 Dual-Centroid Semantics (~30 ms) → Jev safety head (`OUT_OF_SCOPE`/`PROMPT_INJECTION`/`ACADEMIC_MANIPULATION` conf ≥0.40 → template penolakan statis, generator tidak dipanggil) → rute. Tier 3 NeMo Colang hanya ablasi. Tier 4 rail validasi argumen tool sebelum eksekusi. |
| Multi-turn anaphora (FM4) | `ConversationMemoryManager` menyimpan profil terstruktur & menginjeksikan ke sliding context; resolusi entitas via Dense Gazetteer Linking ke 369 MK, bukan regex. |
| DegreePlan payload (FM5) | `generate_degree_plan` wajib mengembalikan `DegreePlanPayload` (`courses_per_semester`, `total_sks`, `prerequisites_satisfied`, `validation_notes`) dan `action_type="DEGREE_PLAN"`. |
| Planner prodi/track (FM8) | Normalisasi prodi 2 tingkat (`PRODI_CANONICAL_MAP` + `DenseGazetteerLinker` cosine ≥0.45), tanpa silent fallback `catalog[:40]`; track non-literal via FAISS `top_k=15` filtered prodi; CSP: maks 1 MK agama, paritas ganjil/genap, beban ≤24 SKS, clamp semester 1–8 & SKS 1–24. |
| CAG rate limit/cache (FM13) | Satu `OPENCODE_SESSION_ID` per arm, interval ≥15 detik, retry exponential backoff hanya 429; checkpoint `_checkpoint.jsonl` per `(arm, query_id)`; split arm CAG/RAG proses terpisah; ukur cache dari `usage` mentah (`prompt_cache_hit_tokens`, `prompt_tokens_details.cached_tokens`, `cache_read_input_tokens`). |
| Tier 2 anchor cache (FM14/FM16) | Saat menambah anchor/versi cache Tier 2, pertahankan `LEGACY_CACHE_PATHS` untuk membaca `task_direction`/`task_threshold` lama (hilang → task_score -1 → refusal salah). Anchor akademik harus mencakup topik prodi (teknik elektro: kontrol penggerak, motor listrik, elektronika daya, mesin listrik, otomasi/PLC/embedded) tanpa anchor per kueri. |
| Jev timeout fallback (FM15) | Fallback retrieval-grounded dengan vektor laten sama: bandingkan top-1 FAISS silabus vs regulasi; `COURSE_SCORE_MIN=0.55`, `REGULATION_SCORE_MIN=0.38`, `SCORE_MARGIN=0.03`; di bawah margin abstain ke `FALLBACK_ALL`. `fallback_router` injectable untuk test. |
| PKL residual (FM17) | Kueri silabus PKL seit 224 boleh dirute `REGULATION_SOP` (overlap semantik sah); jangan tambal regex; strict 448/449 (99.78%), regulasi/SOP 80/80, FRR 0%. |
| Tier 4 schema (FM18) | Rail menerima alias `ips`/`ips_semester_lalu` dan `max_sks_per_sem`/`max_sks_per_semester`; test harus memakai skema aktual `ACADEMIC_TOOL_DEFINITIONS`; planner clamp input profil. |
| Normalizer (FM19) | Lindungi `ACADEMIC_DOMAIN_KEYWORDS` dari koreksi Levenshtein: `wisuda`, `wisudawan`, `terbaik`, `lulusan`, `ijazah`, `skpi`, `revisi`, `elpt`, `sempro`, `semhas`, `koordinator`, `kurang`; `kaprodi` → `Koordinator Program Studi`, `semhas` → `Sidang Skripsi`, ekspansi `sempro`/`semhas`/`elpt`. Rute CAG dengan chunk retrieved: buang preamble dan jawab hanya dari chunk + instruksi angka persis. |
| Notion testing (FM20) | Pertanyaan personal/emosional & saran judul → `CHAT_ONLY`/SAFE (Tier 2 punya anchor personal), bukan OOD; pertanyaan faktual pendek (kaprodi, akreditasi, ELPT, sempro/semhas) → `REGULATION_SOP`; reroute retrieval-grounded di `System1Decider` bila Jev `CHAT_ONLY`/`SKS_CALCULATION` tapi top-1 chunk `profil_staf`/`program_studi` ≥0.55; prompt DIRECT/CAG membawa `current_profile` + empati/profil-diri/akreditasi jujur; kontrol negatif "bubble sort" tetap `GUARDED`. |
| Panduan skripsi 2025 (FM21) | Sumber resmi Panduan Proposal & Skripsi FTMM 2025 di `docs/exp-057_panduan_skripsi_2025/panduan_proposal_skripsi_2025_excerpt.txt`; parser 6 chunk di `scripts/distill_web_kb.py`; indeks FAISS 803 chunk; jawaban "setelah sempro" merujuk chunk 3.1 (bimbingan, revisi, 10 minggu), bukan "tidak dirinci". |

## Academic Lexicon & Policy Guardrails (FTMM UNAIR)

| Entitas | Nomenklatur & Aturan |
|---|---|
| 5 Prodi | TSD (Teknologi Sains Data), TRKB (Teknik Robotika & Kecerdasan Buatan), RN (Rekayasa Nanoteknologi), TI (Teknik Industri), TE (Teknik Elektro); pakai akronim resmi, jangan asumsikan kurikulum prodi lain. |
| Batas SKS | IPS ≥3.00 → maks 24; 2.50–2.99 → 20; 2.00–2.49 → 18; <2.00 → 15. Semester 1 & 2 Sistem Paket. Validasi batas di Tier 4 sebelum `generate_degree_plan`. |
| Paritas semester | Ganjil 1,3,5,7; Genap 2,4,6,8; MK hanya ditawarkan pada paritas sesuai kecuali program khusus. |
| Prasyarat | Skripsi: lulus ≥120 SKS + Metodologi Penelitian; PKL: lulus ≥80 SKS. |
| Kategori MK | MKWF wajib fakultas; MKWP wajib prodi; MKP pilihan/peminatan. |

## Naskah Laporan & Paper: LaTeX di `paper/`
**WAJIB BACA sebelum menyentuh naskah**: `paper/WRITING_GUIDE.md`, `paper/referensi_penulisan/TATA_CARA_PENULISAN.md` (baca MD ekstraksi, bukan PDF mentah), dan skill `research-paper-writing`, `research-source-verification`, `academic-paraphrasing`, `pre-submission-audit`. Ringkas:
- Sumber tunggal `.tex` di `paper/` (`main.tex` preamble + `\input` per bab di `sections/`, `refs.bib`, gambar vektor di `figures/`); `out/*.docx` hanya artefak ekspor, dilarang diedit manual.
- Build: `cd paper && make pdf` (tectonic); `make docx` mengekspor `paper/out/laporan.docx` dengan `--reference-doc`, `--citeproc --csl=apa.csl`. Ekspor docx hanya mewarisi ukuran halaman + margin template Word (font/heading tidak ikut) — jangan klaim paritas format penuh.
- Sitasi `apacite` + `\citep`/`\citet`; gambar dari matplotlib `savefig(format="pdf")`.
- Artefak build (`paper/out/`, `*.pdf`) tidak di-commit. `TeX rerun seems needed` jinak; kegagalan nyata ditandai `! `. Compile sukses belum tentu utuh — karakter `% _ & #` tak ter-escape menghapus teks tanpa error.

## Repository & Portfolio Rules
- Confidential: jangan commit PDF, `*KNOWLEDGE*.md`, `Ekstrak/`, dataset sheets. `docs/exp-*/` (README/summary/metrics CSV) di-track untuk portofolio publik. Selalu `uv add <package>` dan `uv run`.

## Docker Commands & Invarian Development-First
- `docker-compose.yml` aktif adalah konfigurasi **development**: `network_mode: host` (bypass UFW WSL2), bind-mount `./src:/app/src:ro`, satu uvicorn tanpa `--workers`, session store SQLite. Endpoint daemon lokal wajib loopback (`127.0.0.1:8080`, `127.0.0.1:11434`).
- Dilarang mengubah compose ke bridge network selama development; jangan hardening parsial (mis. tambah worker tanpa ganti session store). Migrasi production unit terpisah via `docker-compose.prod.yml`; daftar delta ada di `docs/INTEGRATION_FLOW.md` (Kesiapan Production) & kartu Sprint 9.

## Agent skills
### Issue tracker
GitHub Issues `Primarizki21/ftmm-compass-chatbot` via `gh` CLI; lihat `docs/agents/issue-tracker.md`. Trello tidak lagi permukaan rutin; satu item hidup di satu permukaan.
### Triage labels
Lima label kanonik: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`; lihat `docs/agents/triage-labels.md`.
### Domain docs
Single-context: `GLOSSARY.md` + `docs/adr/` (belum dibuat; dibuat lazily oleh `/domain-modeling`); lihat `docs/agents/domain.md`.
