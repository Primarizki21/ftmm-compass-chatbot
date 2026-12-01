# FTMM COMPASS — AI Chatbot Backend

Backend service dan evaluation engine untuk academic advising chatbot **FTMM COMPASS** di Fakultas Teknologi Maju dan Multidisiplin (FTMM), Universitas Airlangga.

Microservice ini menyediakan layanan konsultasi akademik cerdas, pencarian mata kuliah kurikulum 5 program studi (TSD, TRKB, RN, TI, TE), validasi prasyarat (*prerequisite DAG*), dan sintesis rencana studi otomatis (*degree planner*). Layanan ini terhubung langsung ke antarmuka frontend di repositori `ftmm-compass-ui`.

---

## Arsitektur Inti (Core Architecture)

1. **Hybrid RAG-CAG (Retrieval-Augmented Generation + Cache-Augmented Generation)**:
   - **CAG (Cache-Augmented Generation)**: In-memory pre-warmed context untuk regulasi statis fakultas, batas beban SKS berdasarkan IPS, syarat kelulusan, dan SOP akademik (latensi retrieval 0 ms).
   - **RAG (Retrieval-Augmented Generation)**: Dense FAISS vector indexing dipadukan dengan BM25 Okapi dan Reciprocal Rank Fusion (RRF) untuk penelusuran silabus mata kuliah dan prasyarat kurikulum yang dinamis.
2. **System-1 Decider (Single-Embed Shared Latent Pipeline & 6-Class BLAS Dispatch)**:
   - Gating berbasis centroid semantik kontinu (<0.1 ms dot-product matrix) menggunakan 1 vektor laten per kueri untuk mengklasifikasikan intent (`CHAT_ONLY`, `PREREQUISITE`, `SKS_CALCULATION`, `DEGREE_PLANNING`, `COURSE_DISCOVERY`, `REGULATION_SOP`), memangkas skema tools yang tidak relevan, dan mengeliminasi halusinasi pemanggilan fungsi.
3. **Cascaded Defense-in-Depth Guardrails**:
   - **Tier 1 (0 ms)**: Deterministic Syntax Sanitizer untuk menangkal injeksi SQL diskrit dan tampering parameter kurikulum tanpa kerapuhan regex semantik.
   - **Tier 2 (~30 ms)**: Semantic Dual-Centroid Gate dengan kalibrasi margin cosine similarity untuk menolak kueri di luar lingkup akademik (OOD) dan adversarial prompt injection.
   - **Tier 3**: NeMo Colang safety flow untuk kepatuhan dialog institusi.
   - **Tier 4**: Physical Parameter Rail untuk memvalidasi batas legal argumen (semester 1–8, batas SKS 0–24).

---

## Tech Stack

- **Runtime & Package Manager**: Python >= 3.12, [`uv`](https://github.com/astral-sh/uv) (atau standar Python `venv` + `pip`)
- **Web Framework**: FastAPI, Uvicorn, Pydantic v2
- **Vector Search & Retrieval**: FAISS (`faiss-cpu`), Scikit-learn, NumPy
- **Generator LLM Produksi**: Ollama native `llama3.2:3b` (Port 11434)
- **Embedding Model Dense**: Ollama native `nomic-embed-text-v2-moe` (768 dimensi MRL)
- **Containerization**: Docker, Docker Compose

---

## Panduan Instalasi & Menjalankan (Cross-Platform Setup)

Sistem ini dirancang menggunakan **Topologi 2-Service Ringkas (FastAPI + Ollama)** yang dapat berjalan di **Windows, macOS (Apple Silicon M-Series / Intel), dan Linux / WSL2** tanpa memerlukan GPU NVIDIA khusus dan tanpa setup driver CUDA yang rumit.

```
+---------------------------+       HTTP REST / SSE       +-------------------------------+
|     FastAPI Backend       | <=========================> |         Ollama Daemon         |
|   `http://localhost:8000` |                             |    `http://localhost:11434`   |
| (Logika, Routing, FAISS)  |                             | (Llama 3.2 3B + Nomic Embed)  |
+---------------------------+                             +-------------------------------+
```

---

### Prasyarat Sistem (Prerequisites)

1. **Python**: Versi >= 3.12 terpasang di sistem.
2. **Ollama**: Runtime model embedding lokal (wajib untuk FAISS, decider, dan retrieval).
3. **Data pack**: `data/`, `KNOWLEDGE_BASE.md`, dan `Ekstrak/` tidak ikut Git; extract pack dev sebelum menjalankan backend.
4. **Docker**: opsional. Jalur native di bawah ini tidak membutuhkan Docker.

---

### Langkah 1: Pasang Ollama & Unduh Model (Semua OS)

1. Unduh dan pasang Ollama dari situs resmi: **[https://ollama.com/download](https://ollama.com/download)**
   - **Windows**: Jalankan `OllamaSetup.exe`.
   - **macOS**: Unduh dan jalankan aplikasi Ollama (*otomatis mendukung akselerasi Apple Silicon Metal GPU*).
   - **Linux / WSL2**: Jalankan perintah `curl -fsSL https://ollama.com/install.sh | sh`.
2. Pastikan Ollama berjalan, lalu buka Terminal / Command Prompt / PowerShell dan unduh model yang dibutuhkan:
   ```bash
   # Wajib: embedding untuk FAISS, decider, dan retrieval
   ollama pull nomic-embed-text-v2-moe

   # Opsional: generator lokal/offline
   ollama pull llama3.2:3b
   ```

   > Generator default adalah **OpenCode Go** (hosted), jadi `llama3.2:3b` hanya diperlukan jika `LLM_BACKEND=ollama`.

---

### Langkah 2: Clone Repositori & Setup Konfigurasi (.env)

Buka terminal pada direktori kerja Anda:

```bash
git clone https://github.com/Primarizki21/ftmm-compass-chatbot.git
cd ftmm-compass-chatbot
```

Salin berkas konfigurasi lingkungan:
- **macOS / Linux / WSL2**:
  ```bash
  cp .env.example .env
  ```
- **Windows (PowerShell)**:
  ```powershell
  Copy-Item .env.example .env
  ```
- **Windows (Command Prompt / CMD)**:
  ```cmd
  copy .env.example .env
  ```

> **Catatan**: `.env.example` dan `.env` memakai daftar variabel yang identik. Backend default memakai **OpenCode Go** (`LLM_BACKEND=opencode`). Isi `OPENCODE_API_KEY` dengan key pribadi OpenCode Go; tanpa key, request dibalas `401`.

> **Jika memakai dev pack**: pack sudah membawa `.env`; lewati `cp .env.example .env` agar key tidak tertimpa.

### Langkah 2b: Extract Data Pack (Wajib)

Clone repo tidak membawa `data/faiss/`, `data/ground_truth/`, `data/courses_catalog.json`, `KNOWLEDGE_BASE.md`, dan `Ekstrak/` karena gitignored. Extract pack dev di root repo:

```bash
7z x ftmm-compass-dev-pack-*.7z -o.
# atau, jika pack berupa zip:
unzip ftmm-compass-dev-pack-*.zip
```

Pastikan file berikut ada sebelum lanjut:

```bash
ls data/faiss data/ground_truth data/courses_catalog.json KNOWLEDGE_BASE.md
```

### Variabel `.env`

| Variabel | Default | Fungsi |
|---|---|---|
| `LLM_BACKEND` | `opencode` | Pemilih generator: `opencode` \| `ollama` \| `bonsai` \| `nine_router` (legacy). |
| `LLM_MODEL_NAME` | `deepseek-v4.1-flash` | ID model OpenCode Go. |
| `OPENCODE_BASE_URL` | `https://opencode.ai/inference/go/openai/v1` | Base URL OpenAI-compatible OpenCode Go. Request dikirim ke `<base>/chat/completions`. |
| `OPENCODE_MODELS_URL` | `https://opencode.ai/inference/go/v1/models` | Endpoint health check model. |
| `OPENCODE_API_KEY` | *(kosong)* | Key pribadi OpenCode Go (`Authorization: Bearer`). |
| `OPENCODE_TIMEOUT_SECONDS` | `60` | Timeout request generator. |
| `OPENCODE_SESSION_ID` | *(kosong)* | Header `x-opencode-session`; kosong = hash pesan pertama. |
| `OPENCODE_DISABLE_REASONING` | `true` | `reasoning_effort: none` agar DeepSeek hanya generate. |
| `DECIDER_BACKEND` | `jev` | Pemilih router: `jev` \| `centroid`. |
| `JEV_BASE_URL` | `https://opencode.ai/inference/go/systemone/v1` | Base URL System One. Request dikirim ke `<base>/systemone`. |
| `JEV_MODEL_NAME` | `jev-1.14` | Model decision Jev. |
| `JEV_TIMEOUT_SECONDS` | `1.5` | Timeout keputusan; lewat batas → centroid fallback. |
| `JEV_API_KEY` | *(kosong)* | Kosong = memakai `OPENCODE_API_KEY`. |
| `ENABLE_CENTROID_FALLBACK` | `true` | Centroid hanya dipakai saat Jev gagal. |
| `DETERMINISTIC_TOOL_EXECUTION` | `true` | Tool dieksekusi kode; generator tidak menerima skema tool. |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Endpoint daemon Ollama untuk embedding (`/api/embed`). |
| `EMBED_MODEL_NAME` | `nomic-embed-text-v2-moe` | Model embedding native Ollama. |
| `EMBED_DIMENSION` | `768` | Dimensi vektor embedding; harus sama dengan indeks FAISS. |
| `OLLAMA_NUM_CTX` | `2048` | Batas context window Ollama. |
| `OLLAMA_NUM_PREDICT` | `256` | Batas token output generator (jalur Ollama). |
| `SESSION_STORE_BACKEND` | `sqlite` | Penyimpanan sesi percakapan. |
| `SESSION_DB_PATH` | `data/sessions/sessions.db` | Lokasi database sesi (container memakai `/app/sessions/sessions.db`). |
| `MAX_CONCURRENT_INFERENCE` | `1` | Jumlah inferensi paralel; kelebihan antre. |
| `MAX_QUEUE_WAIT_SECONDS` | `10.0` | Batas antre sebelum `429 rate_limit_exceeded`. |
| `ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:8001,http://localhost:3000` | Origin CORS yang diizinkan (pisahkan dengan koma, `*` untuk semua). |
| `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `TOKENIZERS_PARALLELISM` | `2`, `2`, `2`, `false` | Pinning thread CPU/BLAS agar tidak thrashing di WSL2. |

**Opsional (backend Bonsai, dikomentari di `.env.example`)**: `BONSAI_HOST`, `BONSAI_PORT`, `LLAMA_SERVER_BIN`, `MODEL_PATH`, `CUDA_LIB_DIR`.

**Bukan variabel `.env`**: port service tetap `8000` (di-hardcode `main.py` dan `Dockerfile`), dan endpoint chat tetap `/v1/chat/completions`.

---

### Langkah 3: Install Dependensi Python

Pilih salah satu metode instalasi berikut:

#### Opsi A: Menggunakan `uv` (Sangat Cepat & Direkomendasikan)

Jika Anda ingin instalasi dependensi selesai dalam hitungan detik:

- **Windows (PowerShell)**:
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  uv sync
  ```
- **macOS (Terminal)**:
  ```bash
  brew install uv   # atau: curl -LsSf https://astral.sh/uv/install.sh | sh
  uv sync
  ```
- **Linux / WSL2 (Bash)**:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  uv sync
  ```

#### Opsi B: Menggunakan Standar Python `venv` + `pip` (Tanpa Tool Tambahan)

Jika Anda tidak ingin memasang `uv`, Anda bisa menggunakan bawaan Python:

- **Windows (PowerShell)**:
  ```powershell
  # 1. Buat virtual environment
  python -m venv .venv

  # 2. Aktifkan virtual environment
  .venv\Scripts\Activate.ps1

  # 3. Pasang paket proyek
  pip install -e .
  ```
  *(Jika muncul error execution policy di PowerShell, jalankan: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` lalu ulangi aktivasi).*

- **macOS / Linux / WSL2 (Terminal)**:
  ```bash
  # 1. Buat virtual environment
  python3 -m venv .venv

  # 2. Aktifkan virtual environment
  source .venv/bin/activate

  # 3. Pasang paket proyek
  pip install -e .
  ```

---

### Langkah 4: Jalankan Backend FastAPI

Pastikan daemon Ollama aktif di latar belakang, lalu jalankan server:

- **Jika menggunakan `uv`**:
  ```bash
  uv run uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --reload
  ```
- **Jika menggunakan virtual environment standar**:
  ```bash
  python -m uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --reload
  ```

Backend kini aktif dan siap melayani permintaan di `http://localhost:8000`.

---

### Langkah 5: Verifikasi Status Layanan (Health Check)

Buka terminal baru untuk memverifikasi konektivitas dual-service:

- **macOS / Linux / WSL2**:
  ```bash
  curl -s http://localhost:8000/api/v1/health | jq .
  ```
- **Windows (PowerShell)**:
  ```powershell
  Invoke-RestMethod -Uri http://localhost:8000/api/v1/health | ConvertTo-Json
  ```

Contoh respon sukses:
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


## Berbagi Akses Backend via Cloudflare Tunnel (Solusi Tim & Perangkat Ringan)

Tidak semua rekan tim (misal developer Frontend UI, QA, atau peneliti penulisan naskah) memiliki laptop dengan RAM atau GPU yang memadai untuk menjalankan Ollama secara lokal.

Anda dapat menggunakan **Cloudflare Tunnel (`cloudflared`)** agar 1 orang (Host) yang memiliki mesin berkemampuan baik membagikan backend lokal ke seluruh rekan tim melalui URL publik HTTPS yang aman dan gratis tanpa perlu konfigurasi port forwarding router:

```
+-----------------------------------+                           +--------------------------------------+
|            HOST PC                |                           |         CLIENT / REKAN DEV           |
| (Menjalankan FastAPI & Ollama)    |                           | (Laptop Frontend / Spek Ringan / HP) |
|   FastAPI Port 8000               |                           |                                      |
|          |                        |                           |                                      |
|          v                        |                           |   Frontend `ftmm-compass-ui`         |
|  `cloudflared tunnel`             | === HTTPS Cloudflare ===> |   `.env`:                            |
|  `http://localhost:8000`          |                           |   `VITE_API_BASE_URL=https://...`    |
|  -> https://xxxx.trycloudflare.com|                           |                                      |
|                                   |                           |   (NOL instalasi Python/Ollama/RAM!) |
+-----------------------------------+                           +--------------------------------------+
```

---

### Peran 1: Untuk Host (Pemilik PC / Server yang Menjalankan Backend)

1. **Pasang `cloudflared` di mesin Anda**:
   - **Windows (PowerShell / Winget)**:
     ```powershell
     winget install --id Cloudflare.cloudflared
     ```
   - **macOS (Homebrew)**:
     ```bash
     brew install cloudflared
     ```
   - **Linux / WSL2 (Ubuntu / Debian)**:
     ```bash
     curl -L --output cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
     sudo dpkg -i cloudflared.deb
     ```

2. **Jalankan Tunnel 1 Baris (Quick Tunnel)**:
   Setelah backend FastAPI aktif di port 8000, buka terminal baru dan jalankan:
   ```bash
   cloudflared tunnel --url http://localhost:8000
   ```

3. **Salin & Bagikan URL Publik**:
   Cloudflare akan menampilkan URL publik acak pada log terminal, contohnya:
   ```text
   2026-10-23 INF +--------------------------------------------------------------------------------------------+
   2026-10-23 INF |  Your quick Tunnel has been created! Visit it at:                                         |
   2026-10-23 INF |  https://rapidly-academic-compass.trycloudflare.com                                       |
   2026-10-23 INF +--------------------------------------------------------------------------------------------+
   ```
   Bagikan URL tersebut (`https://...trycloudflare.com`) kepada rekan tim Anda!

> **Tips CORS untuk Host**: Jika rekan tim mengakses dari origin/domain berbeda, pastikan pada file `.env` di mesin Host variabel `ALLOWED_ORIGINS` disetel mengizinkan akses (misal `ALLOWED_ORIGINS=*` atau mencantumkan domain frontend rekan tim).

---

### Peran 2: Untuk Client / Rekan Tim (Developer Frontend / Tester)

Rekan tim yang menerima URL tunnel **TIDAK PERLU** memasang Python, dependensi AI, maupun Ollama di laptop mereka:

1. **Hubungkan Frontend UI (`ftmm-compass-ui`)**:
   Buka repositori frontend di laptop rekan tim, edit file `.env`:
   ```ini
   VITE_API_BASE_URL=https://rapidly-academic-compass.trycloudflare.com
   ```
2. **Jalankan Frontend**:
   ```bash
   pnpm install
   pnpm dev
   ```
   Komponen Chatbot, Degree Planner, dan Course Finder di UI akan langsung terhubung ke backend AI milik Host secara *real-time* dengan latensi rendah.

3. **Akses Swagger Docs Interaktif**:
   Rekan tim juga dapat langsung membuka dokumentasi API interaktif di browser tanpa aplikasi tambahan:
   ```text
   https://rapidly-academic-compass.trycloudflare.com/docs
   ```
---

### Berbagi via 9router (Tunnel Port `20128`)

Jika yang dibagikan adalah **tunnel 9router**, rekan tim terhubung lewat kontrak OpenAI-compatible (bukan endpoint Google):

| Item | Nilai |
|---|---|
| Base URL | `https://<tunnel-9router>` — request ke `/v1/chat/completions` |
| Auth | Header `Authorization: Bearer <NINE_ROUTER_API_KEY>` |
| Model | Wajib prefix provider, mis. `ag/gemini-3.8-flash-low` |
| Key | Terbitan dashboard 9router (`sk-...`), **bukan** key Google Gemini |

Gejala salah konfigurasi: client Gemini-native / SDK `google-genai` yang tidak diarahkan ke 9router memanggil `generativelanguage.googleapis.com` secara langsung, lalu mengembalikan `400 API key not valid. Please pass a valid API key.` — pesan itu berasal dari Google, bukan dari 9router, dan tidak akan muncul pada request yang benar-benar melewati 9router.

---

## Pengujian & Regresi (Testing)

Jalankan test suite untuk memastikan seluruh logika guardrail, retrieval, planning, dan healthcheck berfungsi 100%:

- **Menggunakan `uv`**:
  ```bash
  uv run pytest tests/
  ```
- **Menggunakan virtual environment standar**:
  ```bash
  pytest tests/
  ```

---

## Local Chat Tester (Dev, Non-Stream)

Tester Streamlit untuk memanggil `POST /api/v1/chat` langsung tanpa auth dan tanpa mengubah dependency produksi:

```bash
# Backend harus aktif di port 8000
uv run --with streamlit streamlit run scripts/chat_tester.py
```

Fitur: input bebas, sampel pertanyaan dari `data/ground_truth/gt_master.json`, history multi-turn, panel `student_profile` opsional, serta tampilan `routing_mode`, `latency_ms`, `action_type`, dan response JSON. Self-check helper:

```bash
uv run python scripts/chat_tester.py --self-check
```

---

## Docker Deployment (Opsional)

Docker bukan syarat development. Untuk laptop ringan, gunakan Langkah 1–5 native; generator default hosted, jadi GPU tidak wajib.

### Mode Development Linux / WSL2 (`network_mode: host`)

```bash
docker compose up --build -d
```

Compose ini memakai `network_mode: host` agar container dapat menjangkau Ollama di loopback host dan menghindari filter UFW WSL2. Mode ini **bukan** konfigurasi production.

### Production Belum Disiapkan di Repo Ini

Jangan mengubah `docker-compose.yml` development menjadi bridge network. Stack production adalah unit terpisah (`docker-compose.prod.yml`) dengan bridge network, reverse proxy `proxy_buffering off` untuk SSE, worker/replika, PostgreSQL/Redis, dan image immutable tanpa bind mount. Delta lengkap ada di [`docs/INTEGRATION_FLOW.md`](docs/INTEGRATION_FLOW.md) bagian *Kesiapan Production*.

---

## Daftar Endpoint REST API (Dual-Tier Kanonik)

Layanan menyediakan endpoint RESTful kanonik (`/api/v1/*`) dan alias kompatibilitas (`/api/*`):

| HTTP Method | Endpoint | Deskripsi Fungsi |
|---|---|---|
| `GET` | `/api/v1/health` | Status probe kesehatan microservice dan konektivitas Ollama. |
| `GET` | `/api/v1/courses` | Katalog kurikulum 369 mata kuliah 5 prodi FTMM dengan filter paginasi. |
| `GET` | `/api/v1/courses/search` | Pencarian cerdas silabus berbasis FAISS Dense + BM25 RRF. |
| `POST` | `/api/v1/chat` | Endpoint percakapan akademik interaktif multi-turn. |
| `POST` | `/api/v1/chat/stream` | Server-Sent Events (SSE) streaming respons token langsung. |
| `POST` | `/api/v1/plans/validations` | Validasi aturan prasyarat kurikulum (DAG), beban batas SKS, dan paritas semester. |
| `POST` | `/api/v1/plans` | Sintesis rencana studi deterministik 144 SKS (8 semester) berbasis Neuro-Symbolic CSP. |

Dokumentasi skema request/response JSON selengkapnya dapat dilihat di [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md).

---

## Catatan Deprecasi Model (Bonsai 1.58-bit Ternary)

Model eksperimental **Ternary-Bonsai-2-4B (1.58-bit PQ2_0)** via `llama-server` CUDA C++ sebelumnya digunakan pada fase ablasi riset (Exp-019 dan Exp-025). 

Per 21 Oktober 2026 (Exp-031), generator backend resmi **distandardisasi ke `llama3.2:3b` via Ollama native**:
1. **Zero-Friction Cross-Platform**: Dapat berjalan langsung di macOS (Apple Silicon Metal), Windows (CPU/GPU), dan Linux tanpa kompilasi C++ binary atau ketergantungan driver CUDA `libcudart.so.12`.
2. **Stabilitas Memori WSL2**: Mengeliminasi risiko disk thrashing dan swapping memori ke `.vhdx` pada lingkungan terbatas.
3. **Kinerja Penalaran Profil Tinggi**: Mencatatkan akurasi penalaran kohor (*cohort reasoning*) sebesar **92.50%** dan pemulihan konteks multi-turn sebesar **100.0%**.

Kode adapter untuk backend alternatif tetap tersimpan secara modular di `src/engine/llm_client.py` untuk kebutuhan riset akademik lanjutan.

---

## Buku Induk Eksperimen & Portofolio Riset

Seluruh riwayat eksperimen, metrik kuantitatif, log latensi, dan studi ablasi ilmiah (Exp-001 hingga Exp-031) didokumentasikan secara rinci di:
- **Buku Induk Eksperimen**: [`docs/EXPERIMENT_LEDGER.md`](docs/EXPERIMENT_LEDGER.md)
- **Folder Laporan Eksperimen**: [`docs/exp-*/`](docs/)
