---
title: "Template Jurnal IJCCS"
source_file: "guntoro2020aiml.pdf"
pages: 10
author: "Paholo Iman Prakoso"
extraction_engine: "PyMuPDF (fitz) + Tesseract OCR Fallback"
---

# Template Jurnal IJCCS

## Executive Metadata & Abstract
- **File Source**: `guntoro2020aiml.pdf`
- **Total Pages**: 10
- **Author(s)**: Paholo Iman Prakoso

### Abstract
Currently, most universities use web-based information systems to provide information on student enrollment, academics, scholarships, fees, and so on. As far as education services are concerned, of course, universities need to offer the best service to ensure that the campus learning community is happy with the services offered. The goal of this research is to build a chatbot application that can use as a campus and academic information service for the general public and the academic community of Universitas Lancang Kuning. The phases in the development of this chatbot framework include gathering needs, designing, creating prototypes, testing and improving. The tool used to learn the chatbot uses the Artificial Markup Language (AIML). Knowledge from the chatbot application is the campus address, registration requirements, registration steps, study program, course path, how many lectures are used and how to register. Based on the results of the tests carried out using the Whitebox and BlackBox methods, the chatbot framework will run 100% . While testing using UAT is 95%. The Chatbot framework can answer the questions that have been posed, based on the information that has been previously given.

## Structural Content (Page-by-Page Extraction)

<!-- Page 1 -->
Guntoro, Aplikasi Chatbox untuk layanan Informasi dan Akademik Kampus Berbasis Artificial Intelligence Markup  
Language (AIML) 
 
Title of manuscript is short and clear, implies research results (First Author) 
291
Aplikasi Chatbot untuk Layanan Informasi dan Akademik 
Kampus Berbasis Artificial Intelligence Markup Language 
(AIML) 
 
Guntoro1, Loneli Costaner2, Lisnawita3 
1,2,3Program Studi Teknik Informatika Fakultas Ilmu Komputer Universitas Lancang Kuning 
1,2,3Jl. Yos Sudarso KM. 8 Rumbai, Pekanbaru, Riau, telp. 0811 753 2015 
e-mail: 1guntoro@unilak.ac.id, 2lonelicostaner@unilak.ac.id, 3lisnawita@unilak.com 
 
Abstrak 
Saat ini sebagian besar universitas menggunakan sistem informasi web untuk 
menyampaikan informasi terkait informasi pendaftaran mahasiswa, akademik, beasiswa, biaya 
pendidikan dan lain-lain. Dalam hal pelayanan pendidikan, tentunya universitas perlu 
memberikan layanan yang terbaik, agar para civitas akademik kampus, masyarakat 
mendapatkan 
kepuasan 
terhadap 
layanan 
yang 
diberikan. 
Penelitian 
ini 
adalah 
mengembangkan aplikasi chatbot yang dapat digunakan sebagai layanan informasi kampus dan 
akademik bagi masyarakat umum maupun bagi civitas akademik kampus Universitas Lancang 
Kuning Adapun tahapan dalam pengembangan aplikasi chatbot ini diantaranya adalah 
pengumpulan kebutuhan, desain, membuat prototype, evaluasi dan perbaikan. Adapun metode 
yang digunakan untuk pembelajaran chatbot menggunakan Artificial Markup Language 
(AIML). Knowledge dari aplikasi chatbot ini adalah alamat kampus, syarat pendaftaran, 
langkah pendaftaran, program studi, jalur kuliah, berapa biasa kuliah dan cara daftar. 
Berdasarkan hasil pengujian yang telah dilakukan dengan metode whitebox dan blackbox, 
bahwa aplikasi chatbot dapat berjalan dengan baik sebesar 100%. Sedangkan pengujian 
menggunakan UAT sebesar 95%. Hal tersebut menunjukkan bahwa aplikasi chatbot mampu 
menjawab pertanyaan-pertanyaan yang diajukan, sesuai dengan pengetahuan yang telah 
diberikan sebelumnya.  
. 
Kata kunci: Akademik, AIML, Chatbot. 
  
Abstract 
 Currently, most universities use web-based information systems to provide information 
on student enrollment, academics, scholarships, fees, and so on.  As far as education services 
are concerned, of course, universities need to offer the best service to ensure that the campus 
learning community is happy with the services offered. The goal of this research is to build a 
chatbot application that can use as a campus and academic information service for the general 
public and the academic community of Universitas Lancang Kuning.  The phases in the 
development of this chatbot framework include gathering needs, designing, creating prototypes, 
testing and improving.  The tool used to learn the chatbot uses the Artificial Markup Language 
(AIML). Knowledge from the chatbot application is the campus address, registration 
requirements, registration steps, study program, course path, how many lectures are used and 
how to register. Based on the results of the tests carried out using the Whitebox and BlackBox 
methods, the chatbot framework will run 100% . While testing using UAT is 95%.  The Chatbot 
framework can answer the questions that have been posed, based on the information that has 
been previously given. 
 
Keywords: Academic, AIML, Chatbot 
 
1. Pendahuluan 
Saat ini, sebagian besar universitas menggunakan sistem informasi web untuk 
menyampaikan informasi terkait informasi pendaftaran mahasiswa, akademik, beasiswa, biaya

---

<!-- Page 2 -->
Digital Zone: Jurnal Teknologi Informasi & Komunikasi, Volume 11, Nomor 2 November  2020: 291-300 
 ISSN: 1978-1520 
eISSN: 2477-3255, pISSN: 2086-4884 
        https://doi.org/10.31849/digitalzone.v11i2.5049ICCS  
x, No. x,  July 201x :  first_page – end_page 
292
pendidikan dan lain-lain. Dalam hal pelayanan pendidikan, tentunya universitas perlu 
memberikan layanan yang terbaik, agar para civitas akademik kampus, masyarakat 
mendapatkan kepuasan terhadap layanan yang diberikan [1]. Untuk mendapatkan kepuasan dari 
masyarakat maupun civitas akademik kampus selain dari kualitas pendidikan dan bangunan, 
universitas juga harus memberikan layanan konsultasi dan informasi bagi masyarakat dan 
civitas akademik kampus. Penggunanaan sistem layanan informasi berbasis web dan media 
sosial adalah salah satu fasilitas yang sering digunakan untuk memenuhi kebutuhan informasi.  
Seiring dengan meningkatnya perkembangan teknologi web, banyak inovasi-inovasi 
terbaru dalam pengembangan website [2]. Ada berbagai jenis layanan yang digunakan untuk 
melayani kebutuhan akademik kampus seperti menggunakan telepon, chating dan lain-lain. 
Semua jenis layanan ini bertujuan untuk berkomunasi antara pihak kampus dengan masyarakat 
luar kampus maupun dalam kampus [3].  
Pesatnya perkembangan teknologi informasi berbasis komputer telah membuat banyak 
perubahan dalam kehidupan manusia, salah satunya adalah teknologi Artificial Intelligence (AI) 
[4]. Dengan teknologi AI, komputer dapat melakukan tugas-tugas tertentu sama seperti yang 
dilakukan oleh manusia, salah satunya adalah chatbot [5]. Chatbot adalah sebuah sistem yang 
mengadopsi pengetahuan seperti sifat manusia [6]. Sehigga komputer dapat memiliki 
kemampuan dalam memahami percakapan dengan pengguna dengan menggunakan bahasa 
alami [7]. Pemanfaatan teknologi chatbot saat ini sudah banyak digunakan diberbagai sektor, 
misalnya pendidikan, e-commerce, pemerintahan, perusahaan maupun public figure. Teknologi 
chatbot sangat bermanfaat ketika diterapkan di dunia pendidikan, khususnya universitas, hal ini 
bertujuan untuk melayani atau menjawab pertanyaan-pertanyaan dari mahasiswa maupun calon 
mahasiswa. Dengan adanya teknologi chatbot ini juga dapat meningkatkan kualitas pelayanan 
maupun menambah daya tarik bagi calon mahasiswa untuk mendaftar di universitas. Salah satu 
metode yang digunakan untuk menerapkan aplikasi chatbot adalah Artificial Intelligence 
Markup Language (AIML) 
Artificial Intelligence Markup Language (AIML) merupakan subset dari Extensible 
Markup Language (XML) [8] [9], yang berfungsi untuk membuat sistem input pertanyaan 
balasan berbasis pengetahuan. Pada AIML tag dapat diartikan berbeda dengan fungsi masing-
masing [10]. Konsep dari AIML berupa template matching yaitu dengan mencocokan inputan 
pengguna dengan pattern yang telah ditentukan sebelumnya [11] .  
Pada penelitian [3], mengembangkan aplikasi chatbot menggunakan pendekatan machine 
learning, yang bertujuan untuk informasi penerimaan calon mahasiswa baru di Universitas Dian 
Nuswantoro (UDINUS). Penelitian [1], mengembangkan aplikasi chatbot dengan menggunakan 
metode Articial Intelligence Markup Language (AIML dan Latent Semantic Analysis (LSA). 
Chatbot yang dikembangkan digunakan untuk menjawab pertanyaan-pertanyaan dari para 
mahasiswa di perguruan tinggi. Dalam penelitian  [12] melakukan penelitian pengembangan 
chatbot menggunakan model Squence-to-Squence yang digunakan untuk informasi penerimaan 
mahasiswa di Telkom University. Penelitian mengembangkan chatbot menggunakan aplikasi 
whatsapp. Penelitian [13], mengembangkan aplikasi chatbot interaktif berbasis web dengan 
mengguankan bahasa pemrograman PHP. Penelitian [5] mengembangkan aplikasi chatbot 
kampus menggunakan Artificial Intelligence Markup Language dalam bahasa myanmar. 
Penelitian [14] mengembangkan aplikasi chabot berbasis mobile yang digunakan untuk 
konseling HIV/AIDS menggunakan metode AIML. Penelitian [15] mengembangkan chatbot 
yang digunakan untuk asisten e-commerce dengan metode AIML.  
Berdasarkan penelitian yang telah dilakukan sebelumnya, ada banyak chatbot yang 
dikembangkan dengan menggunakan bahasa inggris maupun bahasa lainnya dengan metode 
yang sangat modern dan menggunakan aplikasi yang aplikasi seperti Whatsapp, Line, Telegram 
dan lain-lain, tetapi dengan menggunakan bahasa indonesia masih sedikit, khususnya chabot 
untuk melayani informasi kampus dan akademik. Pada penelitian ini kami ingin mengusulkan 
pengembangan aplikasi chatbot yang sederhana, sehingga dapat digunakan sebagai layanan 
informasi kampus dan akademik bagi masyarakat umum maupun bagi civitas akademik kampus 
Universitas Lancang Kuning menggunakan metode Artificial Intelligence Markup Language

---

<!-- Page 3 -->
Guntoro, Aplikasi Chatbox untuk layanan Informasi dan Akademik Kampus Berbasis Artificial Intelligence Markup  
Language (AIML) 
 
Title of manuscript is short and clear, implies research results (First Author) 
293
(AIML) [11]. Adapun bahasa yang digunakan dalam percakapan chatbot ini menggunakan 
bahasa indonesia, yaitu bahasa resmi percakapan sehari-hari. 
2. Metode Penelitian 
Adapun tahapan penelitian yang akan dilakukan yaitu analisis kebutuhan, desain, 
implementasi dan pengujian. Adapun tahapannya terlihat pada Gambar 1.  
Analisis Kebutuhan
Desain
Implementasi
Pengujian
Selesai
 
Gambar1. Metode Penelitian 
 
2.1. Analisis Kebutuhan 
Pada langkah analis kebutuhan merupakan tahap pengumpulan data dan informasi yang 
dibutuhkan dalam penelitian. Adapun pengumpulan kebutuhan dilakukan dengan melibatkan 
bagian akademik penyedia informasi layanan. Pengumpulan kebutuhan juga dilakukan dengan 
mencari literature terkait dengan bagaimana pengembangan chatbot dengan menggunakan 
AIML.  
2.2. Desain 
Sebelum dilakukan pembuatan prototype, tahapan yang dilakukan terlebih dahulu 
adalah dengan melakukan perancangan sistem dengan menggunakan flowchart, use case 
diagram, untuk menggambarkan fungsi-fungsi apa saja yang ada pada aplikasi chatbot. Aplikasi 
yang digunakan untuk merancang prototype chabot adalah Microsoft Visio.  
2.3 Implementasi 
Pada tahap ini dilakukan membuat prototype aplikasi chatbot dari perancangan yang 
sudah rancang sebelumnya. Adapun dalam pengembangan aplikasi chatbot ini menggunakan 
tools yaitu:  
1. Hardware 
a. Laptop Lenovo Thinkpad T430 
b. Prosesor i5 
c. SSD 240GB 
d. Memory: 8GB 
2. Software 
a. Sistem operasi Linux Ubuntu 14.0 
b. Editor Geany 
c. Bahasa Pemrograman Python versi 3.5 
d. Library Flask versi 0.12.3 
e. Library AIML 0.8.6 
2.4 Pengujian  
Setelah prototype apliasi chatbot dibangun, maka langkah selanjutnya adalah 
melakukan evaluasi, apakah aplikasi dapat berjalan dengan baik atau tidak. Metode evaluasi 
yang digunakan adalah metode blackbox dan whitebox. Adapun pertanyaan yang digunakan 
untuk menguji blabox adalah seperti terlihat pada tabel

---

<!-- Page 4 -->
Digital Zone: Jurnal Teknologi Informasi & Komunikasi, Volume 11, Nomor 2 November  2020: 291-300 
 ISSN: 1978-1520 
eISSN: 2477-3255, pISSN: 2086-4884 
        https://doi.org/10.31849/digitalzone.v11i2.5049ICCS  
x, No. x,  July 201x :  first_page – end_page 
294
Tabel 1 Rencangan Pengujian Blackbox 
No 
Pertanyaan 
Hasil yang diharapkan 
Hasil 
1 
Alamat Kampus 
Jl. Yos Sudarso KM. 8 Pekanbaru - Riau 
? 
2 
Syarat Pendaftaran 
https://www.unilak.ac.id/page/detail/syarat-
pendaftaran 
? 
3 
Langkah Pendaftaran 
https://www.unilak.ac.id/page/detail/langkah-
pendaftaran 
? 
4 
Program Studi 
Manajemen, Akuntansi, Ilmu Hukum, Ilmu 
Administrasi Negara, Ilmu Perpustakaan, Sastra 
Indonesia, Sastra Inggris, Sastra Daerah, Pendidikan 
Biologi, Pendidikan Guru, Pendidikan Anak Usia Dini, 
Pendidikan Bahasa Inggris, Teknik Informaka, Sistem 
Informasi, Agribisnis, Agroteknologi, Teknik Elektro, 
Teknik Sipil, Arsitektur, Kehutanan, Manajemen, Ilmu 
Hukum S2 
https://www.unilak.ac.id/page/detail/pilihan-program-
studi 
? 
5 
Jalur Kuliah 
1. Jalur Mandiri, 2. Jalur Prestasi, 3. Jalur Pindahan, 4. 
Jalur Strata-S2 
? 
6 
Berapa Biaya Daftar 
Biaya pendaftaran mahasiswa baru UNILAK Rp. 
300.000, atau kunjungi 
https://unilak.ac.id/page/detail/jalur-mandiri-s1 
? 
7 
Cara Daftar 
https://www.unilak.ac.id/daftar_online 
? 
 
3. Hasil dan Pembahasan 
3.1 Analisa Sistem Lama 
Adapun sistem lama yang sedang berjalan di Universitas Lancang Kuning adalah calon 
mahasiswa, mahasiswa atau masyarakat umum, ketika ingin berkonsultasi terkait dengan 
informasi pendaftaran mahasiswa baru, biaya spp, informasi program studi, serta informasi 
akademik lainnya, maka harus menelpon, e-mail, mengakses website Universitas Lancang 
Kuning, dan chating menggunakan whatsapp. Dengan adanya sistem yang ada sekarang, 
terkadang informasi yang didapatkan membutuhkan waktu yang lama, sehingga menyulitkan 
bagi calon mahasiswa, terutama ketika ingin mendapatkan informasi pendaftaran. Oleh karena 
itu dibutuhkan sistem yang dapat menjawab pertanyaan dari calon mahasiswa dan secara 
otomatis. Adapun alur sistem yang sedang berjalan adalah terlihat pada gambar 2. sedang 
berjalan.  
 
Gambar 2 Sistem Sedang Berjalan 
Mulai
Mencari Informasi melalui 
website, e-mail, media 
sosial, telepon, datang ke 
kampus
Mendapatkan 
Informasi? 
Tidak
Mendapatkan Informasi
Ya
Selesai

---

<!-- Page 5 -->
Guntoro, Aplikasi Chatbox untuk layanan Informasi dan Akademik Kampus Berbasis Artificial Intelligence Markup  
Language (AIML) 
 
Title of manuscript is short and clear, implies research results (First Author) 
295
3.2 Sistem Baru 
Sistem baru yang akan dirancang adalah membuatkan aplikasi chatbot menggunakan 
metode AIML. Aplikasi dirancang dalam bentuk halaman chating yang digunakan untuk 
pengguna dalam mengajukan pertanyaan dan mesin chatbot akan memberikan jawaban sesuai 
dengan pengetahuan yang telah diberikan. Perancangannya adalah alur aplikasi chatbot, 
perancangan tampilan. Adapun alur aplikasi chatbot yang diusulkan seperti terlihat pada gambar 
3.  
 
Gambar 3 Alur Chatbot 
 
 
Pada gambar 3 adalah alur aplikasi chatbot yang akan dikembangkan. Langkah 1 
pengguna melakukan input pertanyaan, langkah 2 pertanyaan akan diproses oleh metode AIML, 
lalu akan di cek apakah sesuai dengan template pengetahuan yang telah diberikan atau tidak, 
langkah 4 jika jawaban ditemukan maka chatbot akan menjawab sesuai dengan pattern, dan jika 
jawaban tidak ditemukan maka chatbot akan menjawab sesuai dengan jawaban default sistem. 
Pengguna
Admin
Melakukan percakapan 
dengan Chatbot
Update Pengetahuan 
Chatbot
 
Gambar 4 Use Case Diagram 
 
Pada gambar 4 adalah use case diagram yang menggambarkan sistem chatbot yang 
akan dibangun. Pengguna dapat melakukan percakapan dengan aplikasi chatbot, sedangkan 
admin dapat melakukan update pengetahuan chatbot. Update pengetahuan langsung ke dalam 
rule program AIML. Adapun rule (pengetahuan) yang digunakan pada aplikasi chatbot adalah 
seperti terlihat pada Tabel 2.  
Tabel 2 Pengetahuan Chatbot 
No 
Pattern 
Template 
1 
* 
 
2 
Alamat 
Jl. Yos Sudarso KM. 8 Pekanbaru - Riau 
3 
Syarat Pendaftaran 
https://www.unilak.ac.id/page/detail/syarat-
pendaftaran 
4 
Langkah Pendaftaran 
https://www.unilak.ac.id/page/detail/langkah-
pendaftaran 
5 
Program Studi 
Manajemen, Akuntansi, Ilmu Hukum, Ilmu 
Administrasi Negara, Ilmu Perpustakaan, Sastra 
Pengguna Input 
Pertanyaan
Cek AIML
Pertanyaan Sesuai 
Template ?
Menjawab Sesuai 
Pattern
Jawaban Default 
Jawaban ditemukan
Jawaban tidak ditemukan

---

<!-- Page 6 -->
Digital Zone: Jurnal Teknologi Informasi & Komunikasi, Volume 11, Nomor 2 November  2020: 291-300 
 ISSN: 1978-1520 
eISSN: 2477-3255, pISSN: 2086-4884 
        https://doi.org/10.31849/digitalzone.v11i2.5049ICCS  
x, No. x,  July 201x :  first_page – end_page 
296
No 
Pattern 
Template 
Indonesia, Sastra Inggris, Sastra Daerah, 
Pendidikan Biologi, Pendidikan Guru, 
Pendidikan Anak Usia Dini, Pendidikan Bahasa 
Inggris, Teknik Informaka, Sistem Informasi, 
Agribisnis, Agroteknologi, Teknik Elektro, 
Teknik Sipil, Arsitektur, Kehutanan, Manajemen, 
Ilmu Hukum S2 
https://www.unilak.ac.id/page/detail/pilihan-
program-studi 
6 
Jalur Kuliah 
1. Jalur Mandiri, 2. Jalur Prestasi, 3. Jalur 
Pindahan, 4. Jalur Strata-S2 
7 
Biaya Kuliah 
https://www.unilak.ac.id/page/detail/jalur-
mandiri-s1 
8 
Daftar Online 
https://www.unilak.ac.id/daftar_online 
 
3.3 Perancangan Antarmuka 
Pada gambar 5 adalah perancangan antarmuka aplikasi chatbot yang dikembangkan. Antar 
muka chatbot yang dikembangkan terdiri dari nama chabot, form input pertanyaan, halaman 
informasi pertanyaan dan jawaban chatbot serta tombol bersihkan chat dan tombol kirim.  
Bersihkan
Kirim
AILABOT
 (Aplikasi UNILAK Chatbot)
Pertanyaan
Jawaban
 
Gambar 5 Perancangan Antarmuka Chatbot 
3.4 Implementasi Sistem 
Setelah tahap perancangan sistem, selanjutnya perancangan dituangkan ke dalam bahasa 
pemrograman dan dibuat antarmuka chatbot. Adapun aplikasi chatbot yang dibangun terlihat 
pada gambar 6.  
 
Gambar 6 Antarmuka Chatbot

---

<!-- Page 7 -->
Guntoro, Aplikasi Chatbox untuk layanan Informasi dan Akademik Kampus Berbasis Artificial Intelligence Markup  
Language (AIML) 
 
Title of manuscript is short and clear, implies research results (First Author) 
297
 3.5 Pengujian  
3.5.1 Pengujian Whitebox dan Blackbox 
Pada tahap ini dilakukan pengujian whitebox dan blackbox. Pengujian whitebox 
menggunakan pengujian unit serta integritas. Sedangkan pengujian blackbox menggunakan 
pengujian validasi dan pengetahuan. Adapun pengujian validasi seperti terlihat pada tabel 3.  
 
Tabel 3 Pengujian Validasi 
No 
Pattern 
Template 
Hasil 
1 
Alamat 
Kampus 
Jl. Yos Sudarso KM. 8 Pekanbaru - Riau 
Valid 
2 
Syarat 
Pendaftaran 
https://www.unilak.ac.id/page/detail/syarat-
pendaftaran 
Valid 
3 
Langkah 
Pendaftaran 
https://www.unilak.ac.id/page/detail/langkah-
pendaftaran 
Valid 
4 
Program 
Studi 
Manajemen, Akuntansi, Ilmu Hukum, Ilmu 
Administrasi Negara, Ilmu Perpustakaan, 
Sastra Indonesia, Sastra Inggris, Sastra 
Daerah, Pendidikan Biologi, Pendidikan 
Guru, Pendidikan Anak Usia Dini, 
Pendidikan Bahasa Inggris, Teknik 
Informaka, Sistem Informasi, Agribisnis, 
Agroteknologi, Teknik Elektro, Teknik Sipil, 
Arsitektur, Kehutanan, Manajemen, Ilmu 
Hukum S2 
https://www.unilak.ac.id/page/detail/pilihan-
program-studi 
Valid 
5 
Jalur 
Kuliah 
1. Jalur Mandiri, 2. Jalur Prestasi, 3. Jalur 
Pindahan, 4. Jalur Strata-S2 
Valid 
6 
Berapa 
Biaya 
Daftar 
Biaya pendaftaran mahasiswa baru UNILAK 
Rp. 300.000, atau kunjungi 
https://unilak.ac.id/page/detail/jalur-mandiri-
s1 
Valid 
7 
Cara Daftar 
https://www.unilak.ac.id/daftar_online 
Valid 
 
Tabel 4 Pengujian Pengetahuan Chatbot 
Prosedur 
Menjalankan sistem 
dengan inputan tertentu 
 
Hasil yang diharapkan 
Sistem dapat merespon 
inputan sesuai dengan 
pengetahuan yang telah 
diberikan 
 
Hasil 
Sistem dapat merespon 
inputan sesuai dengan 
pengetahuan yang telah 
diberikan 
 
Status 
Valid

---

<!-- Page 8 -->
Digital Zone: Jurnal Teknologi Informasi & Komunikasi, Volume 11, Nomor 2 November  2020: 291-300 
 ISSN: 1978-1520 
eISSN: 2477-3255, pISSN: 2086-4884 
        https://doi.org/10.31849/digitalzone.v11i2.5049ICCS  
x, No. x,  July 201x :  first_page – end_page 
298
 
Gambar 7 Hasil Akurasi Pengujian 
Berdasarkan tabel 4 dan gambar 7 bahwa pengujian yang dilakukan menggunakan 
metode whitebox dan blackbox didapat nilai sebesar 100%. Hal tersebut menunjukkan bahwa 
aplikasi chatbot yang dikembangkan menggunakan metode Artificial Intelligence Markup 
Language (AIML) mampu menjawab pertanyaan-pertanyaan, berdasarkan pengetahuan yang 
telah diberikan, semakin banyak pengetahuan yang diberikan maka chatbot dapat menjawab 
pertanyaan-pertanyaan lebih luas. 
 
3.5.2 Pengujian UAT (User Aceptance Test) 
Pengujian UAT adalah suatu proses pengujian oleh pengguna yang dimaksudkan untuk 
menghasilkan dokumen yang dijadikan bukti bahwa sistem yang dikembangkan dapat diterima 
atau tidaknya oleh pengguna, apabila hasil pengujian sudah bisa dianggap memenui kebutuhan 
dari pengguna maka aplikasi dapat diterapkan.  
Pengujian dengan UAT dilakukan dengan 10 responden. Hasil user acceptance test dinilai 
dengan 5 kategori, yaitu SS (Sangat Sesuai), S (Sesuai), KS (Kurang Sesuai), TS (Tidak Sesuai) 
dan TJ (Tidak Jawab). Adapun hasil pengujiannya terlihat pada tabel 2. 
 
Tabel 5 Pengujian UAT (User Aceptance Test) 
No 
Pertanyaan 
SS 
S 
KS 
TS 
TJ 
1 
Apakah aplikasi chatbot dapat 
menjawab pertanyaan ? 
10 
 
- 
- 
- 
2 
Apakah tampilan aplikasi chatbot 
menarik?  
1 
9 
- 
- 
- 
3 
Apakah aplikasi ini dapat membantu 
mencari informasi UNILAK ?  
1 
9 
- 
- 
- 
4 
Apakah aplikasi dapat membersihkan 
chat yang ada ?  
10 
 
- 
- 
- 
5 
Apakah jawaban dari chatbot mudah 
dipahami?  
10 
- 
- 
- 
- 
6 
Apakah aplikasi chatbot efisien dalam 
mencari informasi pendaftaran ? 
1 
9 
- 
- 
- 
 
Berdasarkan pengujian yang telah dilakukan, penelitian ini memiliki tingkat akurasi 
95% dan lebih tinggi dari penelitian [6] yaitu akurasi 88%. Aplikasi chatbot ini dkembangkan 
khusus untuk informasi akademik kampus. Aplikasi ini mampu menjawab pertanyaan-
pertanyaan yang diajukan oleh pengguna, sesuai dengan pengetahuan yang telah diberikan 
sebelumnya.  
 
4. Kesimpulan 
Berdasarkan hasil implementasi dan pengujian yang telah dilakukan pada aplikasi chatbot 
menggunakan metode Artificial Intelligence Markup Language (AIML), maka dapat 
Terjawab 
100% 
Tidak Terjawab 
0% 
Hasil Akurasi Pengujian 
Terjawab
Tidak Terjawab

---

<!-- Page 9 -->
Guntoro, Aplikasi Chatbox untuk layanan Informasi dan Akademik Kampus Berbasis Artificial Intelligence Markup  
Language (AIML) 
 
Title of manuscript is short and clear, implies research results (First Author) 
299
disumpulkan yaitu: Dengan menggunakan metode Artificial Intelligence Markup Language 
(AIML), aplikasi chatbot mampu menjawab pertanyaan yang diajukan, sesuai dengan 
pengetahuan yang telah diberikan, Percakapan chatbot dapat dilakukan secara online, dengan 
menggunakan browser, Aplikasi chatbot yang dikembangkan dapat memberikan informasi 
mengenai informasi pendaftaran mahasiswa di Universitas Lancang Kuning. Adapun knowledge 
dari aplikasi chatbot ini adalah alamat kampus, syarat pendaftaran, langkah pendaftaran, 
program studi, jalur kuliah, berapa biasa kuliah dan cara daftar. Adapun hasil pengujian 
menggunakan whitebox dan blackbox sebesar 100%. Pengujian menggunakan UAT sebesar 
95%. Hal ini menunjukkan bahwa aplikasi yang dikembangkan dapat menjawab pertanyaan-
pertanyaan berdasarkan pengetahuan yang telah diberikan sebelumnya.  
 
Daftar Pustaka 
 
[1] B. R. Ranoliya, N. Raghuwanshi, and S. Singh, “Chatbot for university related FAQs,” 
2017 Int. Conf. Adv. Comput. Commun. Informatics, ICACCI 2017, vol. 2017-Janua, pp. 
1525–1530, 2017. 
[2] D. Toniuc and A. Groza, “Climebot: An argumentative agent for climate change,” Proc. - 
2017 IEEE 13th Int. Conf. Intell. Comput. Commun. Process. ICCP 2017, vol. 2, pp. 63–
70, 2017. 
[3] H. Agus Santoso et al., “Dinus Intelligent Assistance (DINA) Chatbot for University 
Admission Services,” Proc. - 2018 Int. Semin. Appl. Technol. Inf. Commun. Creat. 
Technol. Hum. Life, iSemantic 2018, pp. 417–423, 2018. 
[4] J. Hill, W. Randolph Ford, and I. G. Farreras, “Real conversations with artificial 
intelligence: A comparison between human-human online conversations and human-
chatbot conversations,” Comput. Human Behav., vol. 49, pp. 245–250, 2015. 
[5] N. N. Khin and K. M. Soe, “University Chatbot using Artificial Intelligence Markup 
Language,” 2020 IEEE Conf. Comput. Appl., pp. 1–5. 
[6] B. Rusmarasy, B. Priyambadha, and F. Pradana, “Pengembangan Chat Bot pada CoMa 
untuk memberikan motivasi kepada pengguna menggunakan AIML,” vol. 3, no. 5, pp. 
4484–4490, 2019. 
[7] E. N. S. C. P and I. Afrianto, “Rancang Bangun Aplikasi Chatbot Informasi Objek Wisata 
Kota Bandung Dengan Pendekatan Natural Language Processing,” J. Ilm. Komput. dan 
Inform., vol. 4, no. 1, pp. 49–54, 2015. 
[8] W. Y. Gang, S. Bo, S. M. Chen, Z. C. Yi, and M. P. Zi, “Chinese intelligent chat robot 
based on the AIML language,” Proc. - 2014 6th Int. Conf. Intell. Human-Machine Syst. 
Cybern. IHMSC 2014, vol. 1, pp. 367–370, 2014. 
[9] T. Nt, “Sebuah ChatBot E-bisnis menggunakan AIML dan LSA,” no. September, pp. 
2740–2742, 2016. 
[10] Y. S. Wijaya, Rahmaddeni, and F. Zoromi, “Chatbot Designing Information Service for 
New Student Registration Based on AIML and Machine Learning,” J. Artif. Intell. Appl., 
2020. 
[11] R. Wallace, The Elements of AIML Style. 2003. 
[12] Y. W. Chandra and S. Suyanto, “Indonesian chatbot of university admission using a 
question answering system based on sequence-to-sequence model,” Procedia Comput. Sci., 
vol. 157, pp. 367–374, 2019. 
[13] N. P. Patel, D. R. Parikh, D. A. Patel, and R. R. Patel, “AI and Web-Based Human-Like 
Interactive University Chatbot (UNIBOT),” Proc. 3rd Int. Conf. Electron. Commun. 
Aerosp. Technol. ICECA 2019, pp. 148–150, 2019. 
[14] D. P. Y. Ardiana, I. D. M. A. B. Joni, and I. P. A. E. D. Udayana, “Mobile based chatbot 
application for HIV/AIDS Counseling using Artificial Intelligence Markup Language 
Approach,” J. Phys. Conf. Ser., vol. 1469, no. 1, 2020.

---

<!-- Page 10 -->
Digital Zone: Jurnal Teknologi Informasi & Komunikasi, Volume 11, Nomor 2 November  2020: 291-300 
 ISSN: 1978-1520 
eISSN: 2477-3255, pISSN: 2086-4884 
        https://doi.org/10.31849/digitalzone.v11i2.5049ICCS  
x, No. x,  July 201x :  first_page – end_page 
300
[15] A. Nursetyo, D. R. I. M. Setiadi, and E. R. Subhiyakto, “Smart chatbot system for E-
Commerce assitance based on AIML,” 2018 Int. Semin. Res. Inf. Technol. Intell. Syst. 
ISRITI 2018, pp. 641–645, 2018. 
 
 
Digital Zone: Jurnal Teknologi Informasi dan Komunikasi  is licensed under a 
Creative Commons Attribution International (CC BY-SA 4.0)
