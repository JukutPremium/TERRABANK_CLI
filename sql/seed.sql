USE terrabank;
INSERT INTO users(username, password_hash, nama_lengkap, role, status) VALUES
('admin1', SHA2('password123', 256), 'Shaka Pratama', 'admin', 'aktif'),
('cs1', SHA2('password123', 256), 'Agus Swastian', 'cs', 'aktif'),
('cs2', SHA2('password123', 256), 'Buda Suyosh', 'cs', 'aktif'),
('nasabah1', SHA2('password123', 256), 'Wirata', 'nasabah', 'aktif'),
('nasabah2', SHA2('password123', 256), 'Suwirajana', 'nasabah', 'aktif'),
('nasabah3', SHA2('password123', 256), 'kojer', 'nasabah', 'aktif'),
('nasabah4', SHA2('password123', 256), 'Agusiantok', 'nasabah', 'aktif'),
('nasabah5', SHA2('password123', 256), 'Patris Palma', 'nasabah', 'aktif'),
('nasabah6', SHA2('password123', 256), 'Budi', 'nasabah', 'aktif'),
('nasabah7', SHA2('password123', 256), 'Dermawan', 'nasabah', 'aktif'),
('nasabah8', SHA2('password123', 256), 'Yuli', 'nasabah', 'aktif'),
('nasabah9', SHA2('password123', 256), 'Juli', 'nasabah', 'aktif'),
('nasabah10', SHA2('password123', 256), 'Yakobus', 'nasabah', 'nonaktif');

INSERT INTO nasabah(id_user, nik, no_hp, alamat, tanggal_daftar) VALUES
(4,  '5171010101010001', '081234567801', 'Jl. Sudirman No. 10, Denpasar','2026-01-10'),
(5,  '5171010101010002', '081234567802', 'Jl. Teuku Umar No. 25, Denpasar','2026-01-12'),
(6,  '5171010101010003', '081234567803', 'Jl. Gatot Subroto No. 8, Denpasar','2026-01-15'),
(7,  '5171010101010004', '081234567804', 'Jl. Hayam Wuruk No. 42, Denpasar','2026-01-18'),
(8,  '5171010101010005', '081234567805', 'Jl. Raya Sesetan No. 19, Denpasar','2026-01-20'),
(9,  '5171010101010006', '081234567806', 'Jl. Diponegoro No. 33, Denpasar','2026-01-22'),
(10, '5171010101010007', '081234567807', 'Jl. Imam Bonjol No. 55, Denpasar','2026-01-25'),
(11, '5171010101010008', '081234567808', 'Jl. Raya Kuta No. 12, Badung','2026-01-28'),
(12, '5171010101010009', '081234567809', 'Jl. Sunset Road No. 77, Badung','2026-02-01'),
(13, '5171010101010010', '081234567810', 'Jl. Bypass Ngurah Rai No. 9, Badung','2026-02-03');

INSERT INTO rekening(no_rekening, id_nasabah, jenis, saldo, status, tanggal_buka) VALUES
('1000000001', 1,  'tabungan', 4500000, 'aktif','2026-01-10'),
('1000000002', 1,  'giro',     9000000, 'aktif','2026-01-11'),
('1000000003', 2,  'tabungan', 4000000, 'aktif','2026-01-12'),
('1000000004', 2,  'giro',     6000000, 'aktif','2026-01-13'),
('1000000005', 3,  'tabungan', 3000000, 'aktif','2026-01-15'),
('1000000006', 4,  'tabungan', 5500000, 'aktif','2026-01-18'),
('1000000007', 5,  'giro',     7250000, 'aktif','2026-01-20'),
('1000000008', 6,  'tabungan', 2250000, 'aktif','2026-01-22'),
('1000000009', 7,  'tabungan', 8000000, 'aktif','2026-01-25'),
('1000000010', 8,  'giro',     7000000, 'aktif','2026-01-28'),
('1000000011', 9,  'tabungan', 1000000, 'diblokir','2026-02-01'),
('1000000012', 10, 'tabungan',  500000, 'aktif','2026-02-03');

INSERT INTO transaksi (no_rekening, jenis, jumlah, rekening_lawan, id_petugas, keterangan, waktu) VALUES
('1000000001', 'saldo_awal',  5000000, NULL, 2, 'setoran saldo awal tabungan', '2026-01-10 09:00:00'),
('1000000002', 'saldo_awal', 10000000, NULL, 2, 'Setoran saldo awal giro',     '2026-01-11 09:15:00'),
('1000000003', 'saldo_awal',  3500000, NULL, 2, 'Setoran saldo awal tabungan', '2026-01-12 10:00:00'),
('1000000004', 'saldo_awal',  7500000, NULL, 3, 'Setoran saldo awal giro',     '2026-01-13 10:30:00'),
('1000000005', 'saldo_awal',  2000000, NULL, 3, 'Setoran saldo awal tabungan', '2026-01-15 11:00:00'),
('1000000006', 'saldo_awal',  4000000, NULL, 2, 'Setoran saldo awal tabungan', '2026-01-18 09:45:00'),
('1000000007', 'saldo_awal',  8000000, NULL, 3, 'Setoran saldo awal giro',     '2026-01-20 13:00:00'),
('1000000008', 'saldo_awal',  1500000, NULL, 2, 'Setoran saldo awal tabungan', '2026-01-22 14:00:00'),
('1000000009', 'saldo_awal',  6000000, NULL, 3, 'Setoran saldo awal tabungan', '2026-01-25 10:20:00'),
('1000000010', 'saldo_awal',  9000000, NULL, 2, 'Setoran saldo awal giro',     '2026-01-28 11:10:00'),
('1000000011', 'saldo_awal',  1000000, NULL, 3, 'Setoran saldo awal tabungan', '2026-02-01 09:30:00'),
('1000000012', 'saldo_awal',   500000, NULL, 2, 'Setoran saldo awal tabungan', '2026-02-03 10:00:00'),

-- transfer 1: mandiri oleh nasabah
('1000000001', 'transfer_keluar',  500000, '1000000003', NULL, 'Bayar pesanan barang','2026-02-05 10:00:00'),
('1000000003', 'transfer_masuk',   500000, '1000000001', NULL, 'Bayar pesanan barang','2026-02-05 10:00:00'),

-- transfer 2: dibantu cs
('1000000002', 'transfer_keluar', 1000000, '1000000005', 2,'Transfer operasional via CS','2026-02-06 11:30:00'),
('1000000005', 'transfer_masuk',  1000000, '1000000002', 2,'Transfer operasional via CS','2026-02-06 11:30:00'),

-- transfer 3: mandiri
('1000000004', 'transfer_keluar', 1500000, '1000000006', NULL, 'Bayar sewa tempat', '2026-02-07 14:15:00'),
('1000000006', 'transfer_masuk',  1500000, '1000000004', NULL, 'Bayar sewa tempat', '2026-02-07 14:15:00'),

-- transfer 4: by cs 
('1000000007', 'transfer_keluar',  750000, '1000000008', 3,    'Transfer bantuan via CS',      '2026-02-08 15:40:00'),
('1000000008', 'transfer_masuk',   750000, '1000000007', 3,    'Transfer bantuan via CS',      '2026-02-08 15:40:00'),

-- transfer 5 mandiri
('1000000010', 'transfer_keluar', 2000000, '1000000009', NULL, 'Pelunasan invoice proyek',     '2026-02-09 16:20:00'),
('1000000009', 'transfer_masuk',  2000000, '1000000010', NULL, 'Pelunasan invoice proyek',     '2026-02-09 16:20:00');

INSERT INTO log_aktivitas(id_user, aktivitas, waktu) VALUES
(1,  'Login ke sistem sebagai admin',                                '2026-01-10 08:00:00'),
(1,  'Membuat akun CS: cs1 dan cs2',                                 '2026-01-10 08:15:00'),
(2,  'Login ke sistem sebagai CS',                                   '2026-01-10 08:45:00'),
(2,  'Mendaftarkan nasabah baru: Dewi Lestari',                      '2026-01-10 08:55:00'),
(2,  'Membuka rekening 1000000001 dengan saldo awal Rp5.000.000',    '2026-01-10 09:00:00'),
(3,  'Login ke sistem sebagai CS',                                   '2026-01-13 10:00:00'),
(3,  'Membuka rekening giro 1000000004',                             '2026-01-13 10:30:00'),
(4,  'Login ke sistem sebagai nasabah',                              '2026-02-05 09:55:00'),
(4,  'Transfer Rp500.000 dari 1000000001 ke 1000000003',             '2026-02-05 10:00:00'),
(2,  'Memproses transfer atas nama nasabah 1000000002 -> 1000000005','2026-02-06 11:30:00'),
(3,  'Memblokir rekening 1000000011 atas permintaan nasabah',        '2026-02-08 16:00:00'),
(1,  'Melihat laporan global seluruh rekening dan transaksi',        '2026-02-10 09:00:00');

INSERT INTO pengaduan(
  id_nasabah, no_rekening, alasan, status, 
  id_petugas, tanggapan, waktu_ajuan, waktu_tanggapan
) VALUES

(9, '1000000011', 'Mohon buka blokir rekening tabungan, kartu ATM sudah ditemukan.',
    'menunggu',  NULL, NULL, '2025-02-10 08:30:00', NULL),

(1, '1000000001', 'Transfer ke 1000000003 tercatat ganda di catatan pribadi saya.',
    'disetujui', 2, 'Mutasi sudah diperiksa, transaksi valid 1x dan saldo sesuai.',
    '2025-02-05 11:00:00', '2025-02-05 13:15:00'),

(3, '1000000005', 'Dana masuk dari 1000000002 belum muncul di notifikasi saya.',
    'disetujui', 2, 'Dana sudah masuk ke rekening giro/tabungan pada 06 Feb 11:30.',
    '2025-02-06 12:00:00', '2025-02-06 12:30:00'),

(4, '1000000006', 'Mohon pengecekan limit transaksi harian rekening tabungan.',
    'menunggu',  NULL, NULL, '2025-02-10 09:15:00', NULL),

(5, '1000000007', 'Perubahan alamat domisili dan nomor HP terdaftar.',
    'disetujui', 3, 'Data kontak nasabah sudah diperbarui oleh petugas CS.',
    '2025-02-08 10:00:00', '2025-02-08 11:05:00'),

(6, '1000000008', 'Rekening tidak bisa melakukan transfer di atas nominal tertentu.',
    'menunggu',  NULL, NULL, '2025-02-10 10:40:00', NULL),

(7, '1000000009', 'Permintaan cetak mutasi rekening bulan Januari 2025.',
    'disetujui', 3, 'Rekap mutasi bulan Januari telah dikirimkan ke nasabah.',
    '2025-02-09 09:00:00', '2025-02-09 10:30:00'),

(8, '1000000010', 'Pengajuan penghapusan riwayat transaksi giro bulan lalu.',
    'ditolak',   3, 'Riwayat transaksi resmi tidak dapat dihapus dari sistem.',
    '2025-02-09 17:00:00', '2025-02-09 17:45:00'),

(1,'1000000002', 'Kendala pengecekan saldo rekening giro pada menu utama.',
    'menunggu',  NULL, NULL, '2025-02-10 11:20:00', NULL);

