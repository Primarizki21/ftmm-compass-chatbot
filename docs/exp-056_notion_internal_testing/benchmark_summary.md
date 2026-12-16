# Exp-056: Perbaikan Internal Testing Notion (11 skenario)

Sumber temuan: halaman Notion "Perbaikan Chatbot" (internal testing oleh tim).
Kesepuluh skenario direproduksi lewat `UnifiedChatEngine` sesi segar tanpa profil,
dengan trace routing/gate/chunk sebelum dan sesudah perbaikan. Kontrol negatif
(kode bubble sort) dan kontrol akademik (batas SKS) ikut dijalankan.

## Hasil per skenario

| ID | Sebelum | Sesudah | Status |
|---|---|---|---|
| N1a profil diri | GUARDED (Jev safety OUT_OF_SCOPE) | DIRECT, jujur dari profil sesi kosong + tawaran berbagi info | PASS |
| N1b dia siapa? | GUARDED (Tier 2 OOD) | DIRECT, clarifying question | PASS |
| N2 sempro ke semhas | CAG 0 chunk, jawaban "Boleh, TAPI" | CAG 3 chunk Panduan Skripsi (alur pasca-seminar) | PASS |
| N3 saran judul skripsi | CAG misroute, dumping regulasi | tanya prodi/semester/minat dulu sebelum menyarankan | PASS |
| N4 kaprodi TSD | DIRECT tanpa data | CAG: Dr. Dwi Rantini, S.Si. (chunk profil_staf) | PASS |
| N5 akreditasi prodi TSD | CAG parsial | CAG: LAM INFOKOM, predikat jujur tidak tercantum | PASS |
| N6 minat kerja bisnis | GUARDED (Jev safety) | DIRECT, engage + tanya klarifikasi | PASS |
| N7 ELPT kurang | DIRECT tanpa KB | CAG: sertifikat ELPT minimal 450 (chunk syarat yudisium) | PASS |
| N8 curhat sedih | GUARDED (Tier 2 OOD) | DIRECT empatik tanpa template | PASS |
| CTRL OOD / SKS | GUARDED / CAG benar | tidak berubah | PASS |

11/11 skenario PASS pada run final. Catatan varians: N3 pada satu run ter-reroute
ke CAG oleh probe retrieval (skor topik program_studi ≥ 0,55), tetapi perilaku
jawaban tetap benar karena bullet saran-personal di prompt PERAN. Run final
N3 kembali DIRECT dan menanyakan prodi/semester/minat lebih dulu.

## Pelaku per kelas (dari trace, bukan tebakan)

- **Kelas C konversasional diblokir dua lapis**: Jev safety melabeli profil diri
  dan minat karier sebagai OUT_OF_SCOPE; Tier 2 menolak curhat dan anaphora pendek.
  Perbaikan: kriteria Jev (SAFE memuat personal/curhat/minat; CHAT_ONLY memuat
  saran personal; REGULATION_SOP memuat kaprodi/akreditasi/ELPT dan mengecualikan
  saran judul personal), 4 anchor personal Tier 2 (cache v6 ke v7, legacy tetap),
  prompt DIRECT membawa profil sesi + instruksi empati/profil-diri/saran-personal.
- **Kelas B retrieval/routing**: ELPT ada di KB tetapi rute DIRECT tidak pernah
  menyentuh retrieval; frasa kolokial sempro/semhas tidak ter-expand sehingga
  retrieval kosong. Perbaikan: ekspansi slang normalizer (sempro, semhas, elpt,
  kaprodi ke "Koordinator Program Studi" sesuai teks sumber), reroute
  retrieval-grounded di decider khusus topik profil_staf/program_studi.
- **Kelas A gap semu**: kaprodi dan akreditasi ternyata sudah terindeks dari
  distilasi web exp-055 (profil staf mencantumkan Koordinator Program Studi;
  halaman prodi mencantumkan badan akreditasi). Kegagalannya adalah istilah
  pencarian ("ketua program studi" vs "Koordinator Program Studi") dan rute,
  bukan ketiadaan data. Predikat akreditasi TSD memang tidak tercantum di sumber;
  jawaban jujur adalah perilaku yang benar.

## Gate GT_MASTER 449

Skrip `scripts/evaluate_full_route_gate.py` pada kode ini menghasilkan
**446/449 strict (99.33%)**, tolerant 446/449, FRR 0,00%, regulasi/SOP ke
`SKS_CALCULATION` 0, Tier 2 blocked 0, P50 routing 564 ms, P95 905 ms, biaya
$0,0317 (448 keputusan Jev + 1 retrieval fallback).

| Metrik | Baseline exp-046 | Run kode ini |
|---|---:|---:|
| Routing strict | 99,78% (448/449) | 99,33% (446/449) |
| FRR Tier 2 | 0,00% | 0,00% |
| Regulasi -> SKS | 0 | 0 |

Tiga kegagalan bukan dari perubahan ini: ID 224 residual silabus PKL
(`REGULATION_SOP`, sudah terdokumentasi Failure Mode 17); ID 416 dan ID 433
adalah kueri regulasi benign yang diblokir safety head Jev (`FALLBACK_ALL`,
conf 0,80 dan 0,75), pola yang sudah tercatat pada Exp-054. Gate otomatis
`all_pass=false` karena ambang `strict_correct_at_least_447`; dua blok safety
tersebut sudah ada sebelum perubahan ini dan tidak ditambal dengan aturan
per-kueri. Detail: `gate449/benchmark_results.json` dan
`gate449/benchmark_raw_traces.jsonl`.

## Verifikasi

- `tests/test_notion_internal_testing.py`: Tier 2 personal IN_SCOPE + kontrol
  terblokir, normalizer sempro/semhas/kaprodi, retrieval kaprodi/ELPT/sempro,
  engine personal bukan GUARDED, kontrol OOD GUARDED.
- Suite terkait: `test_normalizer`, `test_intent_disambiguation`,
  `test_routing_gate_remediation`, `test_webkb_wisuda_retrieval`,
  `test_academic_regulations_and_guardrails`, `test_jev_decider`,
  `test_retrieval_fallback` lulus.

## Batasan

- Jev dan generator hosted nondeterministik antar-run; assert regresi memakai
  routing/topik chunk, bukan teks jawaban.
- Sesi segar tanpa profil adalah kondisi terkeras; di UI profil mahasiswa terisi
  sehingga jawaban personal lebih kaya dari run ini.
- Artefak trace mentah play inline tidak disimpan sebagai skrip terpisah;
  reproduksi permanen adalah `tests/test_notion_internal_testing.py` dan
  `scripts/evaluate_full_route_gate.py` (output `gate449/`).
