# Terrabank
 
Terrabank adalah aplikasi bank berbasis terminal (TUI) yang dibangun dengan **Python 3.10+**, **Rich**, dan **MySQL 8**. Proyek ini merupakan Ujian Capstone mata kuliah Dasar-Dasar Pemrograman dan Konsep Basis Data.
 
## Daftar Isi
 
- [A. Deskripsi Aplikasi dan Studi Kasus](#a-deskripsi-aplikasi-dan-studi-kasus)
- [B. Struktur Basis Data](#b-struktur-basis-data)
- [C. Daftar Fitur](#c-daftar-fitur)
- [D. Pembagian Tugas Anggota](#d-pembagian-tugas-anggota)
- [E. Instalasi dan Cara Menjalankan](#e-instalasi-dan-cara-menjalankan)
 
---
 
## A. Deskripsi Aplikasi dan Studi Kasus
 
### Deskripsi
 
Terrabank (*Digital Banking System*) adalah aplikasi perbankan sederhana yang berjalan di terminal. Aplikasi menyimpan seluruh data di MySQL dan menampilkan antarmuka berwarna menggunakan pustaka Rich. Aplikasi memiliki tiga role dengan hak akses berbeda:
 
| Role | Peran |
| --- | --- |
| **Nasabah** | Pemilik rekening. Mengelola rekening tabungan atau giro miliknya sendiri. |
| **CS** (Customer Service) | Petugas operasional. Mengelola data nasabah dan rekening, serta menanggapi pengaduan. |
| **Admin** | Pengelola sistem. Memiliki seluruh fitur CS, ditambah kelola akun CS, laporan global, reset password, dan log aktivitas. |
 
### Studi Kasus
 
Sebuah bank membutuhkan sistem untuk mencatat nasabah, rekening, dan transaksi secara akurat tanpa kesalahan saldo. Kebutuhan yang diselesaikan oleh Terrabank:
 
1. **Pengelolaan nasabah dan rekening.** Seorang nasabah dapat memiliki satu rekening tabungan dan satu rekening giro yang aktif. CS membuka rekening disertai saldo awal.
2. **Transfer yang konsisten.** Transfer antar rekening harus atomik: saldo pengirim berkurang, saldo penerima bertambah, dan kedua mutasi tercatat, atau tidak ada yang berubah sama sekali bila terjadi kegagalan. Aplikasi memakai transaksi database (`start_transaction`, `FOR UPDATE`, `commit`, `rollback`).
3. **Rekening diblokir dan pengaduan.** Rekening yang diblokir tidak dapat dipakai bertransaksi. Nasabah dapat mengirim pengaduan atas rekening yang diblokir. CS menanggapi dengan *disetujui* atau *ditolak*. Bila disetujui, rekening aktif kembali secara otomatis melalui trigger database. Rekening yang diblokir tidak bisa diaktifkan lewat jalur lain.
4. **Pengawasan.** Setiap aksi penting (login, logout, transfer, perubahan data) dicatat di log aktivitas yang dapat dilihat admin.
5. **Pelaporan.** CS dan admin dapat melihat laporan transaksi harian. Admin dapat melihat laporan global: total saldo, transaksi per jenis, dan saldo per nasabah.
 
### Teknologi
 
| Komponen | Teknologi |
| --- | --- |
| Bahasa | Python 3.10+ |
| Antarmuka terminal | Rich 15.0.0 |
| Basis data | MySQL 8 |
| Driver | mysql-connector-python 26.10.0 |
| Konfigurasi | python-dotenv 1.2.4 (file `.env`) |
 
### Struktur Proyek
 
```
TERRABANK_CLI/
├── main.py                 # alur utama: login, routing role, logout
├── keamanan.py             # hashing password dan cek login
├── requirements.txt
├── README.md
├── database/
│   ├── koneksi.py          # koneksi MySQL dan pencatatan log
│   ├── auth_db.py          # query pencarian username
│   ├── nasabah_db.py       # query untuk menu nasabah
│   ├── cs_db.py            # query untuk menu CS
│   └── admin_db.py         # query untuk menu admin
├── role/
│   ├── menu_nasabah.py
│   ├── menu_cs.py
│   └── menu_admin.py
├── sql/
│   ├── schema.sql          # struktur tabel, constraint, trigger, index
│   ├── seed.sql            # data sampel
│   └── laporan.sql         # query laporan dan verifikasi
└── docs/
    ├── erd.mermaid
    └── screenshots/        # tangkapan layar untuk README
```
 
---
 
## B. Struktur Basis Data
 
Database bernama `terrabank` dengan **6 tabel** (engine InnoDB, charset `utf8mb4`).
 
### Diagram ERD
 
```mermaid
erDiagram
    users ||--o| nasabah : "punya profil"
    nasabah ||--o{ rekening : "memiliki"
    rekening ||--o{ transaksi : "mencatat"
    users |o--o{ transaksi : "petugas"
    nasabah ||--o{ pengaduan : "mengajukan"
    rekening ||--o{ pengaduan : "diadukan"
    users |o--o{ pengaduan : "menanggapi"
    users ||--o{ log_aktivitas : "melakukan"
 
    users {
        INT id_user PK
        VARCHAR(50) username UK
        VARCHAR(255) password_hash
        VARCHAR(100) nama_lengkap
        ENUM role "nasabah, cs, admin"
        ENUM status "aktif, nonaktif"
    }
 
    nasabah {
        INT id_nasabah PK
        INT id_user FK, UK
        CHAR(16) nik UK
        VARCHAR(20) no_hp
        VARCHAR(255) alamat
        DATE tanggal_daftar
    }
 
    rekening {
        CHAR(10) no_rekening PK
        INT id_nasabah FK
        ENUM jenis "tabungan, giro"
        BIGINT saldo
        ENUM status "aktif, diblokir"
        DATE tanggal_buka
        VARCHAR(10) jenis_aktif "generated, UK dengan id_nasabah"
    }
 
    transaksi {
        INT id_transaksi PK
        CHAR(10) no_rekening FK
        ENUM jenis "saldo_awal, transfer_keluar, transfer_masuk"
        BIGINT jumlah
        CHAR(10) rekening_lawan "nullable, tanpa FK"
        INT id_petugas FK "nullable"
        VARCHAR(255) keterangan "nullable"
        DATETIME waktu
    }
 
    pengaduan {
        INT id_pengaduan PK
        INT id_nasabah FK
        CHAR(10) no_rekening FK
        VARCHAR(500) alasan
        ENUM status "menunggu, disetujui, ditolak"
        INT id_petugas FK "nullable"
        VARCHAR(500) tanggapan "nullable"
        DATETIME waktu_ajuan
        DATETIME waktu_tanggapan "nullable"
        CHAR(10) rekening_menunggu UK "generated"
    }
 
    log_aktivitas {
        INT id_log PK
        INT id_user FK
        VARCHAR(255) aktivitas
        DATETIME waktu
    }
```
 
### Daftar Tabel
 
| Tabel | Fungsi | Primary Key | Foreign Key |
| --- | --- | --- | --- |
| `users` | Akun login semua role (nasabah, cs, admin) | `id_user` | - |
| `nasabah` | Profil nasabah: NIK, no. HP, alamat | `id_nasabah` | `id_user` → `users` |
| `rekening` | Rekening tabungan atau giro beserta saldo | `no_rekening` | `id_nasabah` → `nasabah` |
| `transaksi` | Mutasi rekening: saldo awal, transfer keluar, transfer masuk | `id_transaksi` | `no_rekening` → `rekening`, `id_petugas` → `users` |
| `pengaduan` | Pengaduan nasabah atas rekening yang diblokir | `id_pengaduan` | `id_nasabah` → `nasabah`, `no_rekening` → `rekening`, `id_petugas` → `users` |
| `log_aktivitas` | Catatan aktivitas pengguna | `id_log` | `id_user` → `users` |
 
### Relasi Antar Tabel
 
| Relasi | Kardinalitas | Keterangan |
| --- | --- | --- |
| `users` → `nasabah` | 1 : 0..1 | Akun ber-role nasabah memiliki satu profil nasabah. Akun CS dan admin tidak punya profil. |
| `nasabah` → `rekening` | 1 : N | Satu nasabah dapat memiliki beberapa rekening. |
| `rekening` → `transaksi` | 1 : N | Satu rekening mencatat banyak transaksi. |
| `users` → `transaksi` | 1 : N (opsional) | `id_petugas` terisi bila transaksi dilakukan petugas (CS atau admin). |
| `nasabah` → `pengaduan` | 1 : N | Satu nasabah dapat mengajukan banyak pengaduan. |
| `rekening` → `pengaduan` | 1 : N | Satu rekening dapat diadukan beberapa kali. |
| `users` → `pengaduan` | 1 : N (opsional) | Petugas yang menanggapi pengaduan. |
| `users` → `log_aktivitas` | 1 : N | Satu pengguna melakukan banyak aktivitas. |
 
Kolom `transaksi.rekening_lawan` menyimpan nomor rekening pihak lawan tanpa Foreign Key.
 
### Constraint dan Aturan Data
 
| Jenis | Aturan |
| --- | --- |
| `NOT NULL`, `UNIQUE` | `username` unik, `nik` unik, `id_user` pada `nasabah` unik. |
| `CHECK` | NIK harus 16 digit angka. Saldo tidak boleh negatif. Jumlah transaksi harus lebih dari 0. Transfer wajib punya rekening lawan dan tidak boleh ke rekening sendiri. Status dan isi keputusan pada pengaduan harus konsisten. |
| Kolom generated `jenis_aktif` | Bernilai jenis rekening bila rekening aktif, `NULL` bila diblokir. Bersama `id_nasabah` menjadi unique key, sehingga satu nasabah hanya punya satu rekening aktif per jenis. |
| Kolom generated `rekening_menunggu` | Bernilai nomor rekening bila pengaduan berstatus menunggu, `NULL` bila sudah diputuskan. Dengan unique key, satu rekening hanya boleh memiliki satu pengaduan yang menunggu. |
| Index | `idx_transaksi_rekening`, `idx_pengaduan_status`, `idx_log_user`. |
 
### Trigger
 
| Trigger | Fungsi |
| --- | --- |
| `trg_nasabah_role_insert`, `trg_nasabah_role_update` | Memastikan `id_user` pada `nasabah` milik akun ber-role nasabah. |
| `trg_rekening_aktif_kembali` | Rekening diblokir hanya bisa diaktifkan kembali lewat pengaduan yang disetujui. |
| `trg_pengaduan_insert` | Pengaduan hanya bisa diajukan untuk rekening milik sendiri yang berstatus diblokir. |
| `trg_pengaduan_update` | Rekening dan nasabah pada pengaduan tidak boleh diubah, pengaduan yang sudah diputuskan tidak boleh diubah, dan penanggap harus ber-role cs atau admin. |
| `trg_pengaduan_disetujui` | Saat pengaduan disetujui, rekening terkait otomatis diaktifkan kembali. |
 
### Query Laporan (`sql/laporan.sql`)
 
1. **JOIN:** mutasi rekening beserta nama pemilik (`transaksi`, `rekening`, `nasabah`, `users`).
2. **GROUP BY:** total transaksi per jenis dengan `COUNT` dan `SUM`.
3. **Agregasi:** total dan rata-rata saldo per nasabah dengan `SUM`, `AVG`, dan `HAVING`.
4. **Verifikasi:** saldo rekening dibandingkan dengan hasil hitung transaksi, selisihnya harus 0.
 
---
 
## C. Daftar Fitur
 
> Tangkapan layar disimpan di folder `docs/screenshots/`.
 
### Hak Akses per Role
 
| Fitur | Nasabah | CS | Admin |
| --- | :---: | :---: | :---: |
| Cek saldo dan mutasi rekening sendiri | Ya | - | - |
| Transfer dari rekening sendiri | Ya | - | - |
| Kirim pengaduan rekening diblokir | Ya | - | - |
| Kelola data nasabah dan rekening | - | Ya | Ya |
| Transfer atas nama nasabah | - | Ya | Ya |
| Laporan transaksi harian | - | Ya | Ya |
| Tanggapi pengaduan | - | Ya | Ya |
| Kelola akun CS | - | - | Ya |
| Laporan global | - | - | Ya |
| Reset password dan log aktivitas | - | - | Ya |
 
### 1. Login dan Logout
 
Login menggunakan username dan password. Input kosong ditolak, password salah atau username tidak terdaftar menampilkan pesan error, dan akun nonaktif ditolak. Setelah login, pengguna diarahkan ke menu sesuai role. Logout kembali ke halaman login, dan setiap login serta logout tercatat di log aktivitas.
 
| Login admin | Login customer service | Login nasabah |
| --- | --- | --- |
| ![Login admin](docs/screenshots/TC01_login_admin.PNG) | ![Login customer service](docs/screenshots/TC02_login_costumer_service.PNG) | ![Login nasabah](docs/screenshots/TC03_login_nasabah.PNG) |
 
### 2. Fitur Nasabah
 
Setelah login, nasabah memilih rekening **Tabungan** atau **Giro**, lalu memakai submenu rekening: Cek Saldo, Transfer Dana, Lihat Mutasi, Pengaduan, dan Status Pengaduan.
 
**Cek saldo**: menampilkan nomor rekening, jenis, status, dan saldo.
 
| Rekening tabungan | Rekening giro |
| --- | --- |
| ![Cek saldo tabungan](docs/screenshots/TCN01_tabungan_cek_saldo.PNG) | ![Cek saldo giro](docs/screenshots/TCN06_giro_cek_saldo.PNG) |
 
**Transfer dana**: validasi nominal dan rekening tujuan, tampil konfirmasi, lalu bukti transfer.
 
![Transfer dana](docs/screenshots/TCN02_tabungan_transfer.PNG)
 
**Lihat mutasi**: riwayat transaksi (maksimal 50 terbaru), dengan tanda `+` hijau untuk dana masuk dan `-` merah untuk dana keluar.
 
![Lihat mutasi](docs/screenshots/TCN03_tabungan_mutasi.PNG)
 
**Pengaduan**: dikirim untuk rekening yang diblokir. Pengaduan untuk rekening yang masih aktif ditolak oleh sistem.
 
| Pengaduan rekening diblokir | Pengaduan rekening aktif |
| --- | --- |
| ![Pengaduan rekening diblokir](docs/screenshots/TCN05_tabungan_pengaduan_blokir.PNG) | ![Pengaduan rekening aktif](docs/screenshots/TCN04_tabungan_pengaduan_aktif.PNG) |
 
**Status pengaduan**: menampilkan status (menunggu, disetujui, ditolak) beserta tanggapan petugas.
 
### 3. Fitur Customer Service
 
Menu CS terdiri dari enam pilihan: Kelola Data Nasabah, Kelola Rekening, Cek Rekening Nasabah, Transfer Atas Nama Nasabah, Laporan Transaksi Harian, dan Tanggapi Pengaduan.
 
**Kelola data nasabah**: input, tampilkan, update, dan nonaktifkan nasabah.
 
| Input nasabah | Tampilkan nasabah |
| --- | --- |
| ![Input nasabah](docs/screenshots/TCCS01_create_data.PNG) | ![Tampilkan nasabah](docs/screenshots/TCCS02_show_data.PNG) |
 
| Update nasabah | Nonaktifkan nasabah |
| --- | --- |
| ![Update nasabah](docs/screenshots/TCCS03_update_data.PNG) | ![Nonaktifkan nasabah](docs/screenshots/TCCS04_nonaktif_akun.PNG) |
 
**Kelola rekening**: buka rekening dengan saldo awal, blokir, dan aktifkan. Rekening yang diblokir hanya bisa aktif kembali lewat pengaduan yang disetujui (lihat bagian Validasi dan Penanganan Error).
 
| Buka rekening | Blokir rekening |
| --- | --- |
| ![Buka rekening](docs/screenshots/TCCS05_buka_rekening.PNG) | ![Blokir rekening](docs/screenshots/TCCS06_blokir_rekening.PNG) |
 
**Cek rekening nasabah**: pencarian berdasarkan nomor rekening atau NIK, beserta mutasi.
 
![Cek rekening](docs/screenshots/TCCS08_cek_rek.PNG)
 
**Transfer atas nama nasabah**
 
![Transfer atas nama nasabah](docs/screenshots/TCCS09_transfer_nasabah.PNG)
 
**Laporan transaksi harian**: berdasarkan tanggal (kosong berarti hari ini).
 
![Laporan harian](docs/screenshots/TCCS10_laporan_harian.PNG)
 
**Tanggapi pengaduan**: keputusan disetujui atau ditolak disertai tanggapan. Bila disetujui, rekening otomatis aktif kembali.
 
![Tanggapi pengaduan](docs/screenshots/TCCS11_tanggapi_pengaduan.PNG)
 
### 4. Fitur Admin
 
Admin memiliki lima menu: Fitur Operasional CS, Kelola Akun CS, Laporan Global, Reset Password, dan Lihat Log Aktivitas.
 
**Fitur operasional CS**: seluruh fitur CS dapat dipakai admin.
 
![Fitur operasional CS](docs/screenshots/TCADM01_fitur_cs.PNG)
 
**Kelola akun CS**: buat, tampilkan, update, dan nonaktifkan akun CS.
 
| Buat akun CS | Tampilkan akun CS |
| --- | --- |
| ![Buat akun CS](docs/screenshots/TCADM02_create_cs.PNG) | ![Tampilkan akun CS](docs/screenshots/TCADM03_show_cs.PNG) |
 
| Update akun CS | Nonaktifkan akun CS |
| --- | --- |
| ![Update akun CS](docs/screenshots/TCADM04_update_cs.PNG) | ![Nonaktifkan akun CS](docs/screenshots/TCADM05_nonaktif_cs.PNG) |
 
**Laporan global**: total saldo seluruh rekening, total transaksi per jenis, dan total saldo per nasabah (dengan filter saldo minimum).
 
| Total saldo | Transaksi per jenis | Saldo per nasabah |
| --- | --- | --- |
| ![Total saldo](docs/screenshots/TCADM06_laporan_total_saldo_rek.PNG) | ![Transaksi per jenis](docs/screenshots/TCADM07_laporan_total_transaksi.PNG) | ![Saldo per nasabah](docs/screenshots/TCADM08_laporan_saldo_pernasabah.PNG) |
 
**Reset password**
 
![Reset password](docs/screenshots/TCADM09_reset_password.PNG)
 
**Log aktivitas**
 
![Log aktivitas](docs/screenshots/TCADM10_log_aktifitas.PNG)
 
### 5. Validasi dan Penanganan Error
 
| Input berisi tanda kutip (uji SQL injection) | Aktifkan rekening tanpa pengaduan disetujui |
| --- | --- |
| ![Input tanda kutip](docs/screenshots/TC04_kutip.PNG) | ![Aktifkan rekening tanpa pengaduan](docs/screenshots/TCCS07_aktifkan_rek_without_pengaduan.PNG) |
 
Semua query memakai parameter `%s`, sehingga input berisi karakter SQL tidak dapat menembus aplikasi.
 
---
 
## D. Pembagian Tugas Anggota
 
| Anggota (NIM) | Nama | Posisi | Fokus | Output utama |
| --- | --- | --- | --- | --- |
| 1 | *I GEDE SHAKA PRATAMA (2601010001)* Database Designer | Manajemen proyek, desain database, flowchart | `schema.sql`, `erd.mermaid`, flowchart |
| 2 | *I MADE SAMUEL ULUNG PRASTYA (2601010006)* | Database Programmer | Data sampel, query laporan, koneksi, autentikasi | `seed.sql`, `laporan.sql`, `koneksi.py`, `keamanan.py`, `auth_db.py` |
| 3 | *I GUSTI NGURAH AGUNG PRADIVTA ABY PARAMARTHA (2601010005)* | Python Developer | Alur utama aplikasi dan seluruh menu role | `main.py`, `menu_*.py`, `*_db.py` |
| 4 | *PUTU SIWI NOVIANTI (2601010011)* | Documentation & QA Tester | Dokumentasi, pengujian, pencatatan bug | `README.md`, test case, laporan bug, screenshot |
 
Pembagian ini disepakati bersama. Anggota 3 mengambil bagian kode aplikasi atas permintaannya sendiri.
 
### Anggota 1: Project Leader & Database Designer
 
Branch: `feature/database-design`
 
- **Manajemen proyek:** mengoordinasikan anggota, membuat repository GitHub, mengatur aturan branch dan Pull Request, serta me-review Pull Request anggota lain.
- **Analisis kebutuhan:** menentukan kebutuhan sistem bersama anggota, serta 3 role beserta hak aksesnya.
- **Perancangan dan implementasi database:** merancang ERD 6 tabel, menentukan atribut, Primary Key, Foreign Key, dan relasi. Menulis `schema.sql` (tabel, constraint `NOT NULL`, `UNIQUE`, `CHECK`, kolom generated, dan trigger) serta `docs/erd.mermaid`.
- **Perancangan alur sistem:** flowchart login, menu per role, dan alur transfer.
 
### Anggota 2: Database Programmer
 
Branch: `feature/sql-data`
 
- **Data sampel:** menyusun `seed.sql` dengan minimal 10 baris per tabel utama, password tersimpan sebagai hash.
- **Query laporan:** `laporan.sql` berisi JOIN, GROUP BY, agregasi dengan `HAVING`, dan query verifikasi saldo.
- **Koneksi dan autentikasi:** `database/koneksi.py` (konfigurasi `.env`, `getconnection()`, `catat_log()`), `keamanan.py` (hashing password, `cek_login()`), dan `database/auth_db.py`.
- **Pengujian query:** memastikan saldo tidak negatif, Foreign Key valid, dan data transaksi konsisten.
 
### Anggota 3: Python Developer
 
Branch: `feature/python-app`
 
- **Alur utama (`main.py`):** halaman login dengan validasi, routing menu per role, logout, keluar aplikasi, dan pencatatan log.
- **Menu Nasabah:** pilih rekening, cek saldo, mutasi, transfer, dan pengaduan.
- **Menu Customer Service:** kelola nasabah dan rekening, cek rekening, transfer atas nama nasabah, laporan harian, tanggapi pengaduan, serta transfer atomik.
- **Menu Admin:** fitur operasional CS, kelola akun CS, laporan global, reset password, dan log aktivitas.
- **Standar kode:** semua query memakai parameter `%s`; menerapkan function, list, dictionary, percabangan, dan perulangan.
 
### Anggota 4: Documentation & QA Tester
 
Branch: `docs/documentation-qa`
 
- **Dokumentasi:** menyusun `README.md` dan mengambil tangkapan layar fitur serta hasil pengujian.
- **Pengujian:** alur login sampai logout untuk 3 role, hak akses, CRUD nasabah dan rekening, transfer, pengaduan, laporan, log aktivitas, kasus error, dan konsistensi saldo.
- **Pelaporan:** tabel test case (lulus atau gagal), pencatatan bug, pelaporan ke anggota terkait, dan retest.
 
### Ketentuan Repository
 
Setiap anggota memiliki branch sendiri, riwayat commit atas pekerjaannya, dan melakukan merge melalui Pull Request yang di-review anggota lain.
 
---
 
## E. Instalasi dan Cara Menjalankan
 
### Prasyarat
 
- Python 3.10 atau lebih baru
- MySQL Server 8
- Git
 
### 1. Clone repository
 
```bash
git clone https://github.com/JukutPremium/TERRABANK_CLI.git
cd TERRABANK_CLI
```
 
### 2. Buat virtual environment (disarankan)
 
```bash
python -m venv venv
 
# Windows
venv\Scripts\activate
 
# Linux / macOS
source venv/bin/activate
```
 
### 3. Pasang dependensi
 
```bash
pip install -r requirements.txt
```
 
### 4. Siapkan file `.env`
 
Buat file `.env` di folder utama proyek (sejajar dengan `main.py`). Bila tersedia, salin dari `.env.example`. Isi sesuai konfigurasi MySQL di komputer Anda:
 
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=isi_password_mysql_anda
DB_NAME=terrabank
```
 
File `.env` sudah masuk `.gitignore`, sehingga tidak ikut ter-commit.
 
### 5. Buat database dan isi data sampel
 
Jalankan dua file SQL secara berurutan dari folder utama proyek:
 
```bash
mysql -u root -p < sql/schema.sql
mysql -u root -p < sql/seed.sql
```
 
> **Perhatian:** `schema.sql` membuat database `terrabank` dan menjalankan `DROP TABLE` pada keenam tabel. Menjalankannya ulang akan menghapus seluruh data, lalu `seed.sql` mengisinya kembali dengan data sampel.
 
Alternatif lewat MySQL Workbench: buka `sql/schema.sql`, jalankan seluruh isinya, lalu lakukan hal yang sama untuk `sql/seed.sql`.
 
### 6. Jalankan aplikasi
 
Jalankan dari folder utama proyek:
 
```bash
python main.py
```
 
### Akun untuk mencoba
 
Semua akun sampel memakai password **`password123`**.
 
| Role | Username | Keterangan |
| --- | --- | --- |
| Admin | `admin1` | Akses penuh |
| CS | `cs1`, `cs2` | Operasional CS |
| Nasabah | `nasabah1` | Memiliki rekening tabungan (`1000000001`) dan giro (`1000000002`), keduanya aktif |
| Nasabah | `nasabah2` | Memiliki rekening tabungan (`1000000003`) dan giro (`1000000004`), keduanya aktif |
| Nasabah | `nasabah3` sampai `nasabah9` | Nasabah sampel lainnya |
| Nasabah | `nasabah10` | Akun **nonaktif**, untuk menguji penolakan login |
 
Rekening `1000000008` sampai `1000000012` berstatus **diblokir**, cocok untuk menguji fitur pengaduan.
 
### Verifikasi data (opsional)
 
Untuk memeriksa konsistensi saldo dan melihat query laporan, jalankan:
 
```bash
mysql -u root -p < sql/laporan.sql
```
 
Pada query verifikasi (nomor 4), kolom `selisih` harus bernilai 0 untuk semua rekening.
 
### Pemecahan Masalah
 
| Masalah | Penyebab dan solusi |
| --- | --- |
| `Variabel DB_... belum diatur di file .env` | File `.env` belum dibuat atau ada variabel yang kosong. Pastikan `DB_HOST`, `DB_PORT`, `DB_USER`, dan `DB_NAME` terisi. |
| `Access denied for user` | `DB_USER` atau `DB_PASSWORD` di `.env` tidak sesuai dengan MySQL Anda. |
| `Unknown database 'terrabank'` | `sql/schema.sql` belum dijalankan. |
| `ModuleNotFoundError` | Dependensi belum terpasang atau virtual environment belum aktif. Ulangi langkah 2 dan 3. |
 