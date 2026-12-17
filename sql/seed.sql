USE terrabank;

-- Password default semua akun: password123

-- 1. Data users 
INSERT INTO users(username, password_hash, nama_lengkap, role, status) VALUES
('admin1', SHA2('password123', 256), 'Shaka Pratama', 'admin', 'aktif'),
('cs1', SHA2('password123', 256), 'Agus Swastian', 'cs', 'aktif'),
('cs2', SHA2('password123', 256), 'Budi Suyosh', 'cs', 'aktif'),
('nasabah1', SHA2('password123', 256), 'Wirata', 'nasabah', 'aktif'),
('nasabah2', SHA2('password123', 256), 'Suwirajana', 'nasabah', 'aktif'),
('nasabah3', SHA2('password123', 256), 'Kojer', 'nasabah', 'aktif'),
('nasabah4', SHA2('password123', 256), 'Agusiantok', 'nasabah', 'aktif'),
('nasabah5', SHA2('password123', 256), 'Patris Palma', 'nasabah', 'aktif'),
('nasabah6', SHA2('password123', 256), 'Budi', 'nasabah', 'aktif'),
('nasabah7', SHA2('password123', 256), 'Dermawan', 'nasabah', 'aktif'),
('nasabah8', SHA2('password123', 256), 'Yuli', 'nasabah', 'aktif'),
('nasabah9', SHA2('password123', 256), 'Juli', 'nasabah', 'aktif'),
('nasabah10', SHA2('password123', 256), 'Yakobus', 'nasabah', 'nonaktif');

-- 2. Data nasabah 
INSERT INTO nasabah(id_user, nik, no_hp, alamat, tanggal_daftar) VALUES
(4,  '5171010101010001', '081234567801', 'Jl. Sudirman No. 10, Denpasar', '2026-01-10'),
(5,  '5171010101010002', '081234567802', 'Jl. Teuku Umar No. 25, Denpasar', '2026-01-12'),
(6,  '5171010101010003', '081234567803', 'Jl. Gatot Subroto No. 8, Denpasar', '2026-01-15'),
(7,  '5171010101010004', '081234567804', 'Jl. Hayam Wuruk No. 42, Denpasar', '2026-01-18'),
(8,  '5171010101010005', '081234567805', 'Jl. Raya Sesetan No. 19, Denpasar', '2026-01-20'),
(9,  '5171010101010006', '081234567806', 'Jl. Diponegoro No. 33, Denpasar', '2026-01-22'),
(10, '5171010101010007', '081234567807', 'Jl. Imam Bonjol No. 55, Denpasar', '2026-01-25'),
(11, '5171010101010008', '081234567808', 'Jl. Raya Kuta No. 12, Badung', '2026-01-28'),
(12, '5171010101010009', '081234567809', 'Jl. Sunset Road No. 77, Badung', '2026-02-01'),
(13, '5171010101010010', '081234567810', 'Jl. Bypass Ngurah Rai No. 9, Badung', '2026-02-03');

-- 3. Data rekening 
INSERT INTO rekening(no_rekening, id_nasabah, jenis, saldo, status, tanggal_buka) VALUES
('1000000001', 1, 'tabungan', 4500000, 'aktif', '2026-01-10'),
('1000000002', 1, 'giro',     9000000, 'aktif', '2026-01-11'),
('1000000003', 2, 'tabungan', 4000000, 'aktif', '2026-01-12'),
('1000000004', 2, 'giro',     6000000, 'aktif', '2026-01-13'),
('1000000005', 3, 'tabungan', 3000000, 'aktif', '2026-01-15'),
('1000000006', 4, 'tabungan', 5500000, 'aktif', '2026-01-18'),
('1000000007', 5, 'giro',     7250000, 'aktif', '2026-01-20'),
('1000000008', 6, 'tabungan', 2250000, 'diblokir', '2026-01-22'),
('1000000009', 7, 'tabungan', 8000000, 'diblokir', '2026-01-25'),
('1000000010', 8, 'giro',     7000000, 'diblokir', '2026-01-28'),
('1000000011', 9, 'tabungan', 1000000, 'diblokir', '2026-02-01'),
('1000000012', 10, 'tabungan', 500000, 'diblokir', '2026-02-03');

-- 4. Data transaksi 
INSERT INTO transaksi
(no_rekening, jenis, jumlah, rekening_lawan, id_petugas, keterangan, waktu)
VALUES
-- Saldo awal
('1000000001', 'saldo_awal', 5000000, NULL, 2, 'Setoran saldo awal tabungan', '2026-01-10 09:00:00'),
('1000000002', 'saldo_awal', 10000000, NULL, 2, 'Setoran saldo awal giro', '2026-01-11 09:15:00'),
('1000000003', 'saldo_awal', 3500000, NULL, 2, 'Setoran saldo awal tabungan', '2026-01-12 10:00:00'),
('1000000004', 'saldo_awal', 7500000, NULL, 3, 'Setoran saldo awal giro', '2026-01-13 10:30:00'),
('1000000005', 'saldo_awal', 2000000, NULL, 3, 'Setoran saldo awal tabungan', '2026-01-15 11:00:00'),
('1000000006', 'saldo_awal', 4000000, NULL, 2, 'Setoran saldo awal tabungan', '2026-01-18 09:45:00'),
('1000000007', 'saldo_awal', 8000000, NULL, 3, 'Setoran saldo awal giro', '2026-01-20 13:00:00'),
('1000000008', 'saldo_awal', 1500000, NULL, 2, 'Setoran saldo awal tabungan', '2026-01-22 14:00:00'),
('1000000009', 'saldo_awal', 6000000, NULL, 3, 'Setoran saldo awal tabungan', '2026-01-25 10:20:00'),
('1000000010', 'saldo_awal', 9000000, NULL, 2, 'Setoran saldo awal giro', '2026-01-28 11:10:00'),
('1000000011', 'saldo_awal', 1000000, NULL, 3, 'Setoran saldo awal tabungan', '2026-02-01 09:30:00'),
('1000000012', 'saldo_awal', 500000, NULL, 2, 'Setoran saldo awal tabungan', '2026-02-03 10:00:00'),

-- Transfer mandiri
('1000000001', 'transfer_keluar', 500000, '1000000003', NULL, 'Bayar pesanan barang', '2026-02-05 10:00:00'),
('1000000003', 'transfer_masuk', 500000, '1000000001', NULL, 'Bayar pesanan barang', '2026-02-05 10:00:00'),

-- Transfer via CS
('1000000002', 'transfer_keluar', 1000000, '1000000005', 2, 'Transfer operasional via CS', '2026-02-06 11:30:00'),
('1000000005', 'transfer_masuk', 1000000, '1000000002', 2, 'Transfer operasional via CS', '2026-02-06 11:30:00'),

-- Transfer mandiri
('1000000004', 'transfer_keluar', 1500000, '1000000006', NULL, 'Bayar sewa tempat', '2026-02-07 14:15:00'),
('1000000006', 'transfer_masuk', 1500000, '1000000004', NULL, 'Bayar sewa tempat', '2026-02-07 14:15:00'),

-- Transfer via CS
('1000000007', 'transfer_keluar', 750000, '1000000008', 3, 'Transfer bantuan via CS', '2026-02-08 15:40:00'),
('1000000008', 'transfer_masuk', 750000, '1000000007', 3, 'Transfer bantuan via CS', '2026-02-08 15:40:00'),

-- Transfer mandiri
('1000000010', 'transfer_keluar', 2000000, '1000000009', NULL, 'Pelunasan invoice proyek', '2026-02-09 16:20:00'),
('1000000009', 'transfer_masuk', 2000000, '1000000010', NULL, 'Pelunasan invoice proyek', '2026-02-09 16:20:00');

-- 5. Log aktivitas 
INSERT INTO log_aktivitas(id_user, aktivitas, waktu) VALUES
(1, 'Login ke sistem sebagai admin', '2026-01-10 08:00:00'),
(1, 'Membuat akun CS: cs1 dan cs2', '2026-01-10 08:15:00'),
(2, 'Login ke sistem sebagai CS', '2026-01-10 08:45:00'),
(2, 'Mendaftarkan nasabah baru: Wirata', '2026-01-10 08:55:00'),
(2, 'Membuka rekening 1000000001 dengan saldo awal Rp5.000.000', '2026-01-10 09:00:00'),
(3, 'Login ke sistem sebagai CS', '2026-01-13 10:00:00'),
(3, 'Membuka rekening giro 1000000004', '2026-01-13 10:30:00'),
(4, 'Login ke sistem sebagai nasabah', '2026-02-05 09:55:00'),
(4, 'Transfer Rp500.000 dari 1000000001 ke 1000000003', '2026-02-05 10:00:00'),
(2, 'Memproses transfer 1000000002 ke 1000000005 melalui CS', '2026-02-06 11:30:00'),
(3, 'Memblokir rekening 1000000008 atas permintaan nasabah', '2026-02-10 08:00:00'),
(3, 'Memblokir rekening 1000000009 atas permintaan nasabah', '2026-02-10 08:10:00'),
(3, 'Memblokir rekening 1000000010 atas permintaan nasabah', '2026-02-10 08:20:00'),
(3, 'Memblokir rekening 1000000011 atas permintaan nasabah', '2026-02-10 08:30:00'),
(1, 'Memblokir rekening 1000000012 karena akun nasabah nonaktif', '2026-02-10 08:40:00'),
(1, 'Melihat laporan global seluruh rekening dan transaksi', '2026-02-10 09:00:00');

-- 6. Data pengaduan (khusus rekening diblokir)
INSERT INTO pengaduan(
    id_nasabah, no_rekening, alasan, status,
    id_petugas, tanggapan, waktu_ajuan, waktu_tanggapan
) VALUES
-- Budi (1000000008)
(6, '1000000008',
  'Mohon pembukaan blokir rekening karena kartu ATM yang sebelumnya hilang sudah ditemukan.',
  'ditolak', 3,
  'Permohonan sebelumnya ditolak karena identitas belum berhasil diverifikasi.',
  '2026-02-11 08:00:00',
  '2026-02-11 10:00:00'),

(6, '1000000008',
  'Saya mengajukan kembali pembukaan blokir rekening setelah melengkapi dokumen identitas.',
  'ditolak', 2,
  'Dokumen pendukung masih belum memenuhi persyaratan verifikasi.',
  '2026-02-12 08:30:00',
  '2026-02-12 10:30:00'),

(6, '1000000008',
  'Saya sudah melengkapi seluruh dokumen dan memohon agar rekening dapat digunakan kembali.',
  'menunggu', NULL, NULL,
  '2026-02-13 09:00:00', NULL),

-- Dermawan (1000000009)
(7, '1000000009',
  'Mohon pembukaan blokir rekening karena kendala keamanan sudah diselesaikan.',
  'ditolak', 2,
  'Permohonan ditolak karena data pendukung belum lengkap.',
  '2026-02-11 09:00:00',
  '2026-02-11 11:00:00'),

(7, '1000000009',
  'Saya mengajukan ulang permohonan pembukaan blokir rekening dengan dokumen yang sudah diperbaiki.',
  'menunggu', NULL, NULL,
  '2026-02-13 10:00:00', NULL),

-- Yuli (1000000010)
(8, '1000000010',
  'Mohon pembukaan blokir rekening giro karena kendala keamanan sudah diselesaikan.',
  'ditolak', 3,
  'Permohonan ditolak karena verifikasi identitas belum lengkap.',
  '2026-02-11 10:00:00',
  '2026-02-11 12:00:00'),

(8, '1000000010',
  'Saya sudah melengkapi dokumen yang diminta dan ingin mengajukan pembukaan blokir kembali.',
  'menunggu', NULL, NULL,
  '2026-02-13 11:00:00', NULL),

-- Juli (1000000011)
(9, '1000000011',
  'Mohon pembukaan blokir rekening tabungan karena kartu ATM sudah ditemukan.',
  'ditolak', 2,
  'Permohonan ditolak karena dokumen identitas yang diserahkan tidak lengkap.',
  '2026-02-11 13:00:00',
  '2026-02-11 15:00:00'),

(9, '1000000011',
  'Saya mengajukan kembali pembukaan blokir setelah melengkapi dokumen persya ratan.',
  'ditolak', 3,
  'Dokumen tambahan masih belum sesuai dengan data nasabah yang terdaftar.',
  '2026-02-12 09:00:00',
  '2026-02-12 11:00:00'),

(9, '1000000011',
  'Saya telah melengkapi persyaratan dan memohon pembukaan blokir rekening.',
  'menunggu', NULL, NULL,
  '2026-02-13 13:00:00', NULL);

-- 7. Update status pengaduan jadi disetujui (rekening otomatis aktif)
UPDATE pengaduan
SET
    status = 'disetujui',
    id_petugas = 2,
    tanggapan = 'Identitas nasabah berhasil diverifikasi. Permohonan pembukaan blokir disetujui.',
    waktu_tanggapan = '2026-02-13 10:00:00'
WHERE no_rekening = '1000000008'
  AND status = 'menunggu';

UPDATE pengaduan
SET
    status = 'disetujui',
    id_petugas = 3,
    tanggapan = 'Dokumen persyaratan telah lengkap dan identitas berhasil diverifikasi. Rekening berhasil dibuka blokirnya.',
    waktu_tanggapan = '2026-02-13 11:00:00'
WHERE no_rekening = '1000000009'
  AND status = 'menunggu';