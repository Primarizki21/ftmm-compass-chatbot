# FTMM COMPASS — AI Chatbot Backend

Backend service dan evaluation engine untuk **FTMM COMPASS**, academic advising chatbot Fakultas Teknologi Maju dan Multidisiplin (FTMM), Universitas Airlangga.

Layanan ini menangani konsultasi akademik, pencarian silabus 5 program studi (TSD, TRKB, RN, TI, TE), validasi prasyarat, perencanaan studi, routing intent, dan guardrails. Frontend resmi berada di repositori terpisah `ftmm-compass-ui`.

---

## Daftar Isi

1. [Pengenalan](#1-pengenalan)
2. [Fitur Utama](#2-fitur-utama)
3. [Arsitektur](#3-arsitektur)
4. [Tech Stack](#4-tech-stack)
5. [Requirements](#5-requirements)
6. [Setup](#6-setup)
7. [Cara Pakai](#7-cara-pakai)
8. [Struktur Proyek](#8-struktur-proyek)
9. [API Endpoints](#9-api-endpoints)
10. [Konfigurasi](#10-konfigurasi)
11. [Testing](#11-testing)
12. [Troubleshooting](#12-troubleshooting)
13. [Dokumentasi & Riset](#13-dokumentasi--riset)

---

## 1. Pengenalan

FTMM COMPASS menjawab pertanyaan akademik mahasiswa dengan memadukan:

- **CAG (Cache-Augmented Generation)** untuk regulasi statis: batas SKS, syarat kelulusan, aturan akademik, dan SOP.
- **RAG (Retrieval-Augmented Generation)** untuk data granular: silabus mata kuliah, prasyarat, dan katalog kurikulum.
- **Hybrid orchestration** yang memilih rute CAG, RAG, Hybrid, atau direct response berdasarkan intent.
- **Guardrails berlapis** untuk menolak kueri di luar lingkup akademik dan memvalidasi parameter tool.
- **Degree planner deterministik** berbasis constraint untuk menyusun rencana studi 8 semester.

Generator teks default adalah model hosted **OpenCode Go** (`deepseek-v4.1-flash`). Embedding tetap lokal melalui **Ollama** (`nomic-embed-text-v2-moe`, 768 dimensi) agar vektor query dan index FAISS selalu berasal dari model yang sama.

---

## 2. Fitur Utama

- **Single-Embed Shared Latent Pipeline** — satu vektor query dipakai bersama oleh semantic gate, decider, dan retriever.
- **System-1 Decider** — klasifikasi intent 6 kelas: `CHAT_ONLY`, `PREREQUISITE`, `SKS_CALCULATION`, `DEGREE_PLANNING`, `COURSE_DISCOVERY`, `REGULATION_SOP`.
- **Jev decision model** — keputusan tool di luar generator; generator tidak menerima skema tool.
- **Hybrid retrieval** — FAISS dense + BM25 + Reciprocal Rank Fusion (RRF).
- **Cascaded guardrails** — Tier 1 syntax sanitizer, Tier 2 semantic dual-centroid gate, dan Jev safety head yang menolak dengan template statis tanpa memanggil generator. Tier 3 NeMo dan Tier 4 rail tetap tersedia sebagai ablasi/tool boundary.
- **Degree planner CSP** — validasi prasyarat, paritas semester, batas SKS, dan deduplikasi mata kuliah agama.
- **Session memory** — riwayat percakapan dan profil mahasiswa untuk resolusi anaphora.
- **Evaluation engine** — benchmark retrieval, routing, guardrails, dan perencanaan studi di `docs/exp-*/`.

---

## 3. Arsitektur

Topologi default:

```text
+-----------------------------+        HTTPS         +-----------------------------+
| FastAPI Backend :8000       | <==================> | OpenCode Go (hosted)        |
| routing, guardrails, FAISS  |                      | generator + Jev decider     |
+--------------+--------------+                      +-----------------------------+
               |
               | HTTP /api/embed
               v
+-----------------------------+
| Ollama :11434 (local)       |
| nomic-embed-text-v2-moe     |
+-----------------------------+
```

Alur satu giliran:

1. Kueri masuk ke `/api/v1/chat` atau `/api/v1/chat/stream`.
2. Tier 1 menyaring sintaks berbahaya.
3. Query di-embed satu kali.
4. Tier 2 semantic gate memeriksa out-of-scope/jailbreak.
5. Decider memilih intent dan subset tool.
6. Retriever menjalankan CAG, RAG, atau Hybrid sesuai rute.
7. Tool deterministik mengeksekusi validasi/prasyarat/planner bila diperlukan.
8. Generator hosted menyusun jawaban dari konteks dan hasil tool.
9. Tier 4 memvalidasi argumen tool sebelum eksekusi.

Untuk pengembangan offline, generator dapat diganti ke Ollama atau backend lain melalui `LLM_BACKEND`; embedding tetap lokal.

---

## 4. Tech Stack

| Komponen | Teknologi |
|---|---|
| Runtime | Python >= 3.12 |
| Package manager | `uv` (disarankan) atau `venv` + `pip` |
| API | FastAPI, Uvicorn, Pydantic v2 |
| Retrieval | FAISS (`faiss-cpu`), BM25, NumPy |
| Generator default | OpenCode Go — `deepseek-v4.1-flash` (hosted) |
| Decider default | Jev `jev-1.14` (hosted) + centroid fallback |
| Embedding | Ollama — `nomic-embed-text-v2-moe`, 768d |
| Guardrails | Tier 1 + Tier 2 + Jev safety head; NeMo/Tier 4 ablation |
| Container | Docker, Docker Compose (opsional) |
| Testing | pytest |

---

## 5. Requirements

### Wajib

1. **Python >= 3.12**
2. **`uv`** — instalasi: <https://docs.astral.sh/uv/>
3. **Ollama** — untuk embedding lokal
4. **OpenCode Go API key** — untuk generator dan Jev
5. **Data pack** — `data/`, `KNOWLEDGE_BASE.md`, dan `Ekstrak/` tidak ikut Git

### Opsional

- **Docker + Docker Compose** — untuk menjalankan backend dalam container
- **GPU NVIDIA** — hanya diperlukan jika memakai generator lokal via Ollama/llama-server; generator hosted tidak membutuhkan GPU
- **Cloudflare Tunnel** — untuk membagikan backend ke rekan tim tanpa instalasi lokal

Model embedding tetap harus tersedia di Ollama, bahkan saat generator memakai OpenCode Go.

---

## 6. Setup

### 6.1 Clone Repositori

```bash
git clone https://github.com/Primarizki21/ftmm-compass-chatbot.git
cd ftmm-compass-chatbot
```

### 6.2 Konfigurasi `.env`

```bash
cp .env.example .env
```

Isi `OPENCODE_API_KEY` dengan key pribadi OpenCode Go. Tanpa key, request generator akan dibalas `401`.

Jika memakai **dev pack**, pack sudah membawa `.env`; lewati `cp` agar key tidak tertimpa.

### 6.3 Extract Data Pack (Wajib)

Clone repo tidak membawa file yang gitignored:

- `data/faiss/` — index FAISS dan metadata
- `data/ground_truth/` — GT evaluasi dan literatur
- `data/courses_catalog.json`
- `data/decider_centroids.npz`, `data/dense_gazetteer.npz`, `data/guardrails_centroids_v5.npz`
- `KNOWLEDGE_BASE.md`
- `Ekstrak/` — JSON kurikulum untuk rebuild index

Letakkan archive dev pack di root repo, lalu extract:

```bash
# 7-Zip
7z x ftmm-compass-dev-pack-*.7z -o.

# ZIP
unzip ftmm-compass-dev-pack-*.zip

# RAR (WinRAR/unar)
unar ftmm-compass-dev-pack-*.rar
```

Pastikan file minimum sudah ada:

```bash
ls data/faiss data/ground_truth data/courses_catalog.json KNOWLEDGE_BASE.md
```

Pack tidak berisi PDF paper; Markdown paper sudah di Git, PDF sengaja diabaikan.

### 6.4 Siapkan Ollama dan Model Embedding

```bash
ollama pull nomic-embed-text-v2-moe
```

Opsional, hanya untuk generator lokal/offline:

```bash
ollama pull llama3.2:3b
```

Pastikan daemon Ollama aktif:

```bash
curl -s http://127.0.0.1:11434/api/tags | head
```

### 6.5 Install Dependensi

Dengan `uv`:

```bash
uv sync
```

Dengan `venv` + `pip`:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -e .
```

### 6.6 Jalankan Backend

Urutan nyala: (1) Ollama embedding lokal aktif di `:11434` dengan model `nomic-embed-text-v2-moe`, (2) backend di `:8000`, (3) health check §6.7.

```bash
ollama serve   # atau: make ollama (terminal terpisah, berhenti dengan Ctrl+C)
```

Jalan singkat dengan Makefile (butuh GNU make; di WSL tersedia sama seperti Linux):

```bash
make backend   # uv run --env-file .env uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --reload
make health    # curl health check §6.7
```

Windows native (PowerShell/CMD): PowerShell tidak menjalankan Makefile secara bawaan, jadi pakai perintah panjang yang identik berikut langsung di PowerShell:

```powershell
uv run --env-file .env uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --reload
```

Flag `--env-file .env` wajib: `uv run` biasa tidak memuat `.env`, sehingga `OPENCODE_API_KEY` kosong dan request chat ditolak provider (401). Di WSL/Linux perintah PowerShell di atas sama persis dengan blok bash ini:

```bash
uv run --env-file .env uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --reload
```

Atau dengan virtual environment standar, muat `.env` ke environment shell dulu (Linux/macOS):

```bash
set -a; source .env; set +a
python -m uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --reload
```

Backend tersedia di `http://localhost:8000`; dokumentasi interaktif di `http://localhost:8000/docs`.

### 6.7 Health Check

```bash
curl -s http://localhost:8000/api/v1/health | jq .
```

Contoh respons:

```json
{
  "status": "healthy",
  "service": "FTMM COMPASS Chatbot Backend",
  "active_backend": "opencode",
  "ollama_online": true,
  "generator_model": "deepseek-v4.1-flash",
  "embedding_model": "nomic-embed-text-v2-moe"
}
```

`status` dapat menjadi `degraded` jika Ollama atau provider hosted tidak reachable.

### 6.8 Local Chat Tester

Tester Streamlit non-stream untuk debugging API:

```bash
uv run --with streamlit streamlit run scripts/chat_tester.py
```

Fitur: input bebas, sampel `GT_MASTER`, history multi-turn, profil manual opsional, serta metadata `routing_mode`, `latency_ms`, dan `action_type`. Self-check:

```bash
uv run python scripts/chat_tester.py --self-check
```

### 6.9 Docker (Opsional)

```bash
docker compose up --build -d
```

Compose development memakai `network_mode: host` di Linux/WSL2 agar container dapat menjangkau Ollama di loopback host. Ini bukan konfigurasi production. Detail production ada di [`docs/INTEGRATION_FLOW.md`](docs/INTEGRATION_FLOW.md).

---

## 7. Cara Pakai

### 7.1 Chat Non-Stream

```bash
curl -s http://localhost:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{
    "message": "Apa prasyarat Metodologi Penelitian?",
    "history": [],
    "student_profile": {
      "program_studi": "TSD",
      "semester_saat_ini": 5
    }
  }' | jq .
```

Response utama:

```json
{
  "reply": "...",
  "updated_profile": {},
  "action_type": "GENERAL",
  "plan_payload": null,
  "routing_mode": "HYBRID",
  "latency_ms": 123.4
}
```

### 7.2 Chat Streaming (SSE)

```bash
curl -N -X POST http://localhost:8000/api/v1/chat/stream \
  -H 'Content-Type: application/json' \
  -d '{"message":"Berapa batas SKS jika IPS 3.2?","history":[],"student_profile":{}}'
```

### 7.3 Katalog dan Pencarian Mata Kuliah

```bash
# Katalog dengan filter prodi dan semester
curl -s 'http://localhost:8000/api/v1/courses?program_studi=TSD&semester=3' | jq .

# Pencarian semantik
curl -s 'http://localhost:8000/api/v1/courses/search?q=machine%20learning&top_k=5' | jq .
```

### 7.4 Validasi dan Generate Rencana Studi

```bash
# Validasi prasyarat dan beban SKS
curl -s -X POST http://localhost:8000/api/v1/plans/validations \
  -H 'Content-Type: application/json' \
  -d '{"program_studi":"TSD","riwayat_matkul_lulus":[],"plan":{},"maks_sks_per_semester":24}' | jq .

# Generate rencana studi
curl -s -X POST http://localhost:8000/api/v1/plans \
  -H 'Content-Type: application/json' \
  -d '{"program_studi":"TSD","semester_saat_ini":3}' | jq .
```

Skema request/response lengkap ada di [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md).

### 7.5 Integrasi dengan `ftmm-compass-ui`

UI resmi memiliki frontend dan gateway/auth sendiri. Frontend memanggil gateway UI; gateway meneruskan chat ke service ini. Jadi arahkan **gateway UI**, bukan frontend, ke backend chatbot:

```ini
# Di backend/gateway ftmm-compass-ui
CHATBOT_SERVICE_URL=http://127.0.0.1:8000
```

Untuk UI lokal, jalankan frontend dan gateway UI sesuai README repo UI; backend chatbot cukup aktif di port `8000`.

### 7.6 Berbagi Backend via Cloudflare Tunnel

Jika rekan tim tidak bisa menjalankan Ollama secara lokal:

```bash
# Di mesin host, setelah backend aktif
cloudflared tunnel --url http://localhost:8000
```

Bagikan URL `https://...trycloudflare.com`:

- Untuk tester Streamlit: isi `CHATBOT_API_URL` atau field API URL di sidebar.
- Untuk UI resmi: set `CHATBOT_SERVICE_URL` di gateway UI ke URL tunnel.
- Dokumentasi Swagger: `https://...trycloudflare.com/docs`.

Pastikan `ALLOWED_ORIGINS` di host mengizinkan origin frontend/tester yang dipakai.

---

## 8. Struktur Proyek

```text
ftmm-compass-chatbot/
├── src/
│   ├── api/                 # FastAPI app, routes, Pydantic schemas
│   ├── engine/              # router, decider, Jev, hybrid/pure engines, memory
│   │   └── tools/           # tool akademik deterministik
│   ├── guardrails/          # Tier 1–4, konfigurasi Colang
│   ├── knowledge/           # FAISS, BM25, hybrid retriever, CAG, regulation
│   └── evaluation/          # helper dataset evaluasi
├── scripts/                 # ingest, benchmark, evaluasi, sync, chat_tester.py
├── tests/                   # pytest suite
├── docs/                    # API, integration flow, ledger, laporan eksperimen
├── papers/                  # Markdown literatur (PDF gitignored)
├── data/                    # runtime data gitignored (dev pack)
├── main.py                  # entry point tambahan
├── Dockerfile
├── docker-compose.yml       # development only, host network
├── pyproject.toml
└── uv.lock
```

Direktori penting:

| Path | Fungsi |
|---|---|
| `src/api/server.py` | Definisi route `/api/v1/*` dan alias `/api/*` |
| `src/api/schemas.py` | Kontrak Pydantic request/response |
| `src/engine/` | Orchestration, routing, retrieval, planner, memory |
| `src/guardrails/` | Cascaded defense-in-depth |
| `src/knowledge/` | Index dan retriever |
| `scripts/ingest_faiss.py` | Kompilasi katalog ke FAISS |
| `scripts/evaluate_*.py` | Benchmark dan evaluasi |
| `scripts/chat_tester.py` | Tester Streamlit lokal |
| `docs/exp-*/` | Artefak eksperimen yang di-track |
| `data/` | Data runtime; tidak di-commit |

---

## 9. API Endpoints

Semua endpoint tersedia dalam dua tier: kanonik `/api/v1/*` dan alias kompatibilitas `/api/*`.

| Method | Endpoint | Fungsi |
|---|---|---|
| `GET` | `/api/v1/health` | Status service, Ollama, generator, dan embedding |
| `GET` | `/api/v1/courses` | Katalog 369 mata kuliah; filter prodi, semester, pagination, `q` |
| `GET` | `/api/v1/courses/search` | Pencarian semantik silabus; parameter `q`, `program_studi`, `top_k` |
| `POST` | `/api/v1/chat` | Chat multi-turn; mengembalikan reply, profile, routing, latency |
| `POST` | `/api/v1/chat/stream` | Chat SSE streaming |
| `POST` | `/api/v1/plans/validations` | Validasi prasyarat, SKS, paritas semester |
| `POST` | `/api/v1/plans` | Generate rencana studi deterministik |
| `GET` | `/docs` | Swagger UI |
| `GET` | `/openapi.json` | OpenAPI schema |

Catatan:

- `POST /api/v1/chat` menerima `message`, `history`, `student_profile`, dan `session_id` opsional.
- `history` maksimal 50 pesan; `message` maksimal 4.000 karakter.
- `student_profile` mengikuti schema `StudentProfile` di `src/api/schemas.py`.
- Endpoint chat publik tidak memakai JWT; autentikasi dan profile enrichment ditangani gateway `ftmm-compass-ui` jika dipakai.

---

## 10. Konfigurasi

Semua variabel dibaca dari `.env`. Template lengkap ada di `.env.example`.

### Generator

| Variabel | Default | Fungsi |
|---|---|---|
| `LLM_BACKEND` | `opencode` | `opencode` \| `ollama` \| `bonsai` \| `nine_router` (legacy) |
| `LLM_MODEL_NAME` | `deepseek-v4.1-flash` | ID model generator |
| `OPENCODE_BASE_URL` | `https://opencode.ai/inference/go/openai/v1` | Base URL OpenCode Go |
| `OPENCODE_MODELS_URL` | `https://opencode.ai/inference/go/v1/models` | Health check model |
| `OPENCODE_API_KEY` | *(kosong)* | Key pribadi OpenCode Go |
| `OPENCODE_TIMEOUT_SECONDS` | `60` | Timeout request generator |
| `OPENCODE_SESSION_ID` | *(kosong)* | Header `x-opencode-session`; kosong = hash pesan pertama |
| `OPENCODE_DISABLE_REASONING` | `true` | `reasoning_effort: none` untuk DeepSeek |

### Decider

| Variabel | Default | Fungsi |
|---|---|---|
| `DECIDER_BACKEND` | `jev` | `jev` \| `centroid` |
| `JEV_BASE_URL` | `https://opencode.ai/inference/go/systemone/v1` | Base URL Jev |
| `JEV_MODEL_NAME` | `jev-1.14` | Model decision |
| `JEV_TIMEOUT_SECONDS` | `3.0` | Timeout; lewat batas → centroid fallback |
| `JEV_API_KEY` | *(kosong)* | Kosong = memakai `OPENCODE_API_KEY` |
| `ENABLE_CENTROID_FALLBACK` | `true` | Fallback centroid saat Jev gagal |
| `DETERMINISTIC_TOOL_EXECUTION` | `true` | Tool dieksekusi kode, bukan generator |

### Embedding dan Ollama

| Variabel | Default | Fungsi |
|---|---|---|
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Endpoint Ollama |
| `EMBED_MODEL_NAME` | `nomic-embed-text-v2-moe` | Model embedding |
| `EMBED_DIMENSION` | `768` | Dimensi vektor; harus sama dengan index FAISS |
| `OLLAMA_NUM_CTX` | `2048` | Context window |
| `OLLAMA_NUM_PREDICT` | `256` | Batas output generator lokal |

### Session, HTTP, dan Threading

| Variabel | Default | Fungsi |
|---|---|---|
| `SESSION_STORE_BACKEND` | `sqlite` | Backend session store |
| `SESSION_DB_PATH` | `data/sessions/sessions.db` | Lokasi SQLite |
| `MAX_CONCURRENT_INFERENCE` | `1` | Batas inferensi paralel |
| `MAX_QUEUE_WAIT_SECONDS` | `10.0` | Batas antre sebelum `429` |
| `ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:8001,http://localhost:3000` | CORS |
| `OMP_NUM_THREADS` | `2` | Pinning OpenMP |
| `OPENBLAS_NUM_THREADS` | `2` | Pinning BLAS |
| `MKL_NUM_THREADS` | `2` | Pinning MKL |
| `TOKENIZERS_PARALLELISM` | `false` | Mencegah thread thrashing |

**Legacy/opsional**: `BONSAI_HOST`, `BONSAI_PORT`, `LLAMA_SERVER_BIN`, `MODEL_PATH`, `CUDA_LIB_DIR`, `OPENAI_*`, `NINE_ROUTER_*`.

---

## 11. Testing

```bash
uv run pytest tests/
```

Test mencakup API, retrieval, decider, guardrails, memory, degree planner, streaming, dan production readiness. Untuk satu file:

```bash
uv run pytest tests/test_api.py -q
```

Self-check tester:

```bash
uv run python scripts/chat_tester.py --self-check
```

---

## 12. Troubleshooting

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| `401` saat chat | `OPENCODE_API_KEY` kosong/invalid | Isi key di `.env`, restart backend |
| `ollama_online: false` | Ollama tidak aktif | Jalankan `ollama serve`; cek `OLLAMA_HOST` |
| `FileNotFoundError` FAISS/GT | Data pack belum diextract | Extract pack ke root repo; cek `data/faiss/` |
| `degraded` di health | Provider/Ollama tidak reachable | Cek koneksi dan key; lihat log backend |
| Docker tidak bisa akses Ollama | Bridge network + UFW WSL2 | Gunakan compose development `network_mode: host`; jangan ubah ke bridge |
| CORS error dari UI | Origin tidak diizinkan | Tambahkan origin ke `ALLOWED_ORIGINS` |
| Streaming terpotong | Reverse proxy buffering | Set `proxy_buffering off` di production |
| `429 rate_limit_exceeded` | Antrean inferensi penuh | Naikkan `MAX_QUEUE_WAIT_SECONDS` atau kurangi konkurensi |

Log backend:

```bash
uv run uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --log-level debug
```

---

## 13. Dokumentasi & Riset

| Dokumen | Isi |
|---|---|
| [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md) | Kontrak API lengkap |
| [`docs/INTEGRATION_FLOW.md`](docs/INTEGRATION_FLOW.md) | Arsitektur integrasi, gateway, database, production readiness |
| [`docs/EXPERIMENT_LEDGER.md`](docs/EXPERIMENT_LEDGER.md) | Buku induk eksperimen dan metrik |
| [`docs/exp-*/`](docs/) | Laporan benchmark per eksperimen |
| [`papers/LITERATURE_INDEX.md`](papers/LITERATURE_INDEX.md) | Index literatur dan pemetaan teori |
| [`AGENTS.md`](AGENTS.md) | Panduan kontribusi agent dan konvensi repo |
| [`docs/VISUAL_TERMINOLOGY_GUIDE.md`](docs/VISUAL_TERMINOLOGY_GUIDE.md) | Istilah teknis untuk diagram dan dokumen publik |

### Ruang Lingkup Riset

Fokus evaluasi repo ini adalah **retrieval, routing, dan guardrails**: `Hit@k`, `Recall@k`, `MRR`, `nDCG@k`, akurasi decider, latensi, dan token per giliran. Kualitas teks generator hosted bukan variabel utama; generator diperlakukan sebagai renderer tetap.

### Catatan Model

- Default produksi: `LLM_BACKEND=opencode`, `deepseek-v4.1-flash`, Jev `jev-1.14`.
- Embedding selalu lokal: `nomic-embed-text-v2-moe` 768d.
- Backend `ollama` dan `bonsai` tetap tersedia untuk eksperimen offline.
- Model eksperimental Bonsai/ternary tidak menjadi default produksi.
