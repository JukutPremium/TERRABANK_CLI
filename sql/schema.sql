CREATE DATABASE IF NOT EXISTS terrabank
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE terrabank;

DROP TABLE IF EXISTS log_aktivitas;
DROP TABLE IF EXISTS pengaduan;
DROP TABLE IF EXISTS transaksi;
DROP TABLE IF EXISTS rekening;
DROP TABLE IF EXISTS nasabah;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id_user        INT AUTO_INCREMENT PRIMARY KEY,
    username       VARCHAR(50) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    nama_lengkap   VARCHAR(100) NOT NULL,
    role           ENUM('nasabah', 'cs', 'admin') NOT NULL,
    status         ENUM('aktif', 'nonaktif') NOT NULL DEFAULT 'aktif'
) ENGINE=InnoDB;

CREATE TABLE nasabah (
    id_nasabah      INT AUTO_INCREMENT PRIMARY KEY,
    id_user         INT NOT NULL UNIQUE,
    nik             CHAR(16) NOT NULL UNIQUE,
    no_hp           VARCHAR(20) NOT NULL,
    alamat          VARCHAR(255) NOT NULL,
    tanggal_daftar  DATE NOT NULL DEFAULT (CURDATE()),

    CONSTRAINT chk_nasabah_nik
        CHECK (nik REGEXP '^[0-9]{16}$'),

    CONSTRAINT fk_nasabah_user
        FOREIGN KEY (id_user) REFERENCES users (id_user)
) ENGINE=InnoDB;

CREATE TABLE rekening (
    no_rekening   CHAR(10) PRIMARY KEY,
    id_nasabah    INT NOT NULL,
    jenis         ENUM('tabungan', 'giro') NOT NULL,
    saldo         BIGINT NOT NULL DEFAULT 0,
    status        ENUM('aktif', 'diblokir') NOT NULL DEFAULT 'aktif',
    tanggal_buka  DATE NOT NULL DEFAULT (CURDATE()),

    -- isi jenis kalau aktif, NULL kalau diblokir (dipakai buat unique key)
    jenis_aktif VARCHAR(10)
        GENERATED ALWAYS AS (
            CASE
                WHEN status = 'aktif' THEN jenis
                ELSE NULL
            END
        ) STORED,

    CONSTRAINT chk_rekening_saldo
        CHECK (saldo >= 0),

    CONSTRAINT fk_rekening_nasabah
        FOREIGN KEY (id_nasabah) REFERENCES nasabah (id_nasabah),

    -- 1 tabungan aktif + 1 giro aktif per nasabah
    UNIQUE KEY uq_nasabah_rekening_aktif (id_nasabah, jenis_aktif)
) ENGINE=InnoDB;

CREATE TABLE transaksi (
    id_transaksi    INT AUTO_INCREMENT PRIMARY KEY,
    no_rekening     CHAR(10) NOT NULL,
    jenis           ENUM('saldo_awal', 'transfer_keluar', 'transfer_masuk') NOT NULL,
    jumlah          BIGINT NOT NULL,
    rekening_lawan  CHAR(10) NULL,
    id_petugas      INT NULL,
    keterangan      VARCHAR(255) NULL,
    waktu           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_transaksi_jumlah
        CHECK (jumlah > 0),

    CONSTRAINT chk_transaksi_lawan_wajib
        CHECK (
            jenis NOT IN ('transfer_keluar', 'transfer_masuk')
            OR rekening_lawan IS NOT NULL
        ),

    CONSTRAINT chk_transaksi_bukan_diri_sendiri
        CHECK (rekening_lawan IS NULL OR rekening_lawan <> no_rekening),

    CONSTRAINT fk_transaksi_rekening
        FOREIGN KEY (no_rekening) REFERENCES rekening (no_rekening),

    CONSTRAINT fk_transaksi_petugas
        FOREIGN KEY (id_petugas) REFERENCES users (id_user)
) ENGINE=InnoDB;

CREATE TABLE log_aktivitas (
    id_log     INT AUTO_INCREMENT PRIMARY KEY,
    id_user    INT NOT NULL,
    aktivitas  VARCHAR(255) NOT NULL,
    waktu      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_log_user
        FOREIGN KEY (id_user) REFERENCES users (id_user)
) ENGINE=InnoDB;

DELIMITER //

-- id_user di nasabah harus akun ber-role nasabah
CREATE TRIGGER trg_nasabah_role_insert
BEFORE INSERT ON nasabah
FOR EACH ROW
BEGIN
    IF COALESCE((SELECT role FROM users WHERE id_user = NEW.id_user), '') <> 'nasabah' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'id_user harus milik akun ber-role nasabah';
    END IF;
END//

CREATE TRIGGER trg_nasabah_role_update
BEFORE UPDATE ON nasabah
FOR EACH ROW
BEGIN
    IF NEW.id_user <> OLD.id_user
        AND COALESCE((SELECT role FROM users WHERE id_user = NEW.id_user), '') <> 'nasabah' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'id_user harus milik akun ber-role nasabah';
    END IF;
END//

-- rekening diblokir tidak bisa diaktifkan lagi
CREATE TRIGGER trg_rekening_blokir_permanen
BEFORE UPDATE ON rekening
FOR EACH ROW
BEGIN
    IF OLD.status = 'diblokir' AND NEW.status = 'aktif' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Rekening yang sudah diblokir permanen tidak dapat diaktifkan kembali. Silakan buka rekening baru.';
    END IF;
END//

DELIMITER ;

CREATE INDEX idx_transaksi_rekening ON transaksi (no_rekening, waktu);
CREATE INDEX idx_log_user ON log_aktivitas (id_user, waktu);