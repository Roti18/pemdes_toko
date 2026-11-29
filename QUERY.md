# Penjelasan Query di `code.py`

Database: SQLite (`toko.db`). Tabel dibuat dan diisi lewat perintah SQL di fungsi `setup_database()`, hanya sekali, yaitu saat file `toko.db` belum ada.

## Relasi antar tabel (RDB)

```
barang (id_barang PK) ──┐
                        ├──< transaksi (id_barang FK, id_penjaga FK)
penjaga (id_penjaga PK) ┘
```

`transaksi` adalah tabel penghubung: satu transaksi mengacu ke satu barang dan satu penjaga.

## 1. CREATE TABLE

### `barang`
```sql
CREATE TABLE barang (
    id_barang INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_barang VARCHAR(100) NOT NULL,
    harga INTEGER NOT NULL,
    satuan VARCHAR(20) NOT NULL,
    stok INTEGER NOT NULL DEFAULT 0)
```
- `PRIMARY KEY AUTOINCREMENT`: ID unik, naik otomatis tiap insert.
- `NOT NULL`: kolom wajib diisi.
- `DEFAULT 0`: kalau stok tidak diisi, nilainya 0.

### `penjaga`
```sql
CREATE TABLE penjaga (
    id_penjaga INTEGER PRIMARY KEY AUTOINCREMENT,
    nama VARCHAR(100) NOT NULL,
    no_telp VARCHAR(20),
    shift VARCHAR(20))
```
`no_telp` dan `shift` boleh kosong (tidak ada `NOT NULL`).

### `transaksi`
```sql
CREATE TABLE transaksi (
    id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,
    id_barang INTEGER NOT NULL,
    id_penjaga INTEGER NOT NULL,
    tanggal DATE NOT NULL,
    qty INTEGER NOT NULL,
    total_harga INTEGER NOT NULL,
    FOREIGN KEY (id_barang) REFERENCES barang(id_barang),
    FOREIGN KEY (id_penjaga) REFERENCES penjaga(id_penjaga))
```
- `FOREIGN KEY ... REFERENCES`: `id_barang` dan `id_penjaga` harus merujuk ke data yang ada di tabel induknya. Inilah relasi Primary Key - Foreign Key.
- `total_harga` = `harga` barang x `qty`.

## 2. INSERT (isi data awal)

```sql
INSERT INTO barang (nama_barang, harga, satuan, stok) VALUES
    ('Indomie', 3500, 'bungkus', 200),
    ('Teh Botol', 5000, 'botol', 100), ...
```
Satu perintah `INSERT` memasukkan banyak baris sekaligus. `id_barang` tidak ditulis karena dibuat otomatis oleh `AUTOINCREMENT`.

Jumlah data awal: `barang` 10 record, `penjaga` 5 record, `transaksi` 8 record. Semuanya memenuhi syarat minimal 5 record.

## 3. SELECT (menampilkan data)

```sql
SELECT * FROM barang
SELECT * FROM penjaga
SELECT * FROM transaksi
```
Dipakai di `tampilkan()` untuk mencetak isi tiap tabel ke terminal. `*` berarti semua kolom.

## 4. Filter di Table View

Tampilan tabel memakai `QSqlTableModel`, jadi `SELECT` dibuat otomatis oleh Qt. Filter tinggal diisi lewat `model.setFilter(...)`, yaitu isi klausa `WHERE`:

```sql
nama_barang LIKE '%<isi filter 1>%' AND satuan LIKE '%<isi filter 2>%'
```
- `LIKE '%kata%'`: cocok kalau kolom **mengandung** kata itu, tidak peduli huruf besar atau kecil.
- `AND`: baris tampil hanya kalau **kedua** filter cocok.
- Kalau filter kosong, `%%` cocok dengan semua baris.
- Tanda `'` di input diganti menjadi `''` di Python, supaya mengetik tanda kutip tidak merusak query.
