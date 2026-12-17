USE terrabank;

-- 1. LAPORAN MUTASI REKENING BESERTA NAMA PEMILIK (JOIN)
--    Menggabungkan 4 tabel: transaksi -> rekening -> nasabah -> users

SELECT
    t.id_transaksi,
    t.waktu,
    t.no_rekening,
    u.nama_lengkap AS pemilik_rekening,
    r.jenis AS jenis_rekening,
    t.jenis AS jenis_transaksi,
    t.jumlah,
    t.rekening_lawan,
    t.keterangan
FROM transaksi t
JOIN rekening r ON r.no_rekening = t.no_rekening
JOIN nasabah n  ON n.id_nasabah = r.id_nasabah
JOIN users u    ON u.id_user = n.id_user
ORDER BY t.waktu DESC;

-- 2. LAPORAN TOTAL TRANSAKSI PER JENIS (GROUP BY + COUNT & SUM)

SELECT
    jenis AS jenis_transaksi,
    COUNT(*) AS jumlah_transaksi,
    SUM(jumlah) AS total_nominal
FROM transaksi
GROUP BY jenis
ORDER BY total_nominal DESC;

-- 3. LAPORAN SALDO PER NASABAH (AGREGASI SUM, AVG + HAVING)
--    Menampilkan nasabah dengan total saldo minimal Rp5.000.000

SELECT
    n.id_nasabah,
    u.nama_lengkap,
    COUNT(r.no_rekening) AS jumlah_rekening,
    SUM(r.saldo) AS total_saldo,
    ROUND(AVG(r.saldo), 0) AS rata_rata_saldo
FROM nasabah n
JOIN users u       ON u.id_user = n.id_user
LEFT JOIN rekening r ON r.id_nasabah = n.id_nasabah
GROUP BY n.id_nasabah, u.nama_lengkap
HAVING SUM(r.saldo) >= 5000000
ORDER BY total_saldo DESC;

-- 4. VERIFIKASI KONSISTENSI SALDO
--    Selisih harus 0 untuk seluruh rekening

SELECT
    r.no_rekening,
    r.saldo AS saldo_rekening,
    COALESCE(SUM(
        CASE
            WHEN t.jenis IN ('saldo_awal', 'transfer_masuk') THEN t.jumlah
            WHEN t.jenis = 'transfer_keluar' THEN -t.jumlah
            ELSE 0
        END
    ), 0) AS hasil_hitung_transaksi,
    r.saldo - COALESCE(SUM(
        CASE
            WHEN t.jenis IN ('saldo_awal', 'transfer_masuk') THEN t.jumlah
            WHEN t.jenis = 'transfer_keluar' THEN -t.jumlah
            ELSE 0
        END
    ), 0) AS selisih
FROM rekening r
LEFT JOIN transaksi t ON t.no_rekening = r.no_rekening
GROUP BY r.no_rekening, r.saldo;