# ANSWER

Catatan soal & jawaban.

---

## 1. Kenapa pakai QSql (QSqlDatabase / QSqlTableModel)? Kenapa nggak pakai `sqlite3` bawaan Python aja, kan udah di-import di atas? (code.py)

Di `code.py` keduanya dipakai, tapi untuk tugas yang beda:

| | `sqlite3` (bawaan Python) | `QSqlDatabase` + `QSqlTableModel` (PyQt6) |
|---|---|---|
| Dipakai di | blok `if __name__ == "__main__":` | class `MainWindow` |
| Tugasnya | bikin tabel + isi data awal (`setup_database`), cek isi DB (`tampilkan`) sekali saat program start | menampilkan data ke GUI (`QTableView`) |
| Hasil query | list of tuple biasa | **model** yang langsung nyambung ke widget Qt |

**Alasan pakai QSql untuk GUI:**
1. **`QTableView` butuh model Qt.** `QSqlTableModel` bisa langsung `setModel()`. Kalau pakai `sqlite3`, hasilnya cuma list tuple, jadi kita harus isi tabel manual baris per baris (atau bikin model sendiri).
2. **Filter gampang.** `model.setFilter("tanggal LIKE ...")` otomatis query ulang dan tabel langsung ter-update. Dengan `sqlite3`, harus query ulang lalu isi ulang tabel sendiri.
3. **Edit langsung tersimpan.** Data yang diedit di `QTableView` otomatis disimpan ke database oleh model, tanpa perlu nulis `UPDATE` sendiri.
4. **Bisa dipakai untuk tampilan per record.** `QDataWidgetMapper` (rencana fitur "Buka Record") juga butuh model Qt.

**Kenapa `sqlite3` tetap ada:** untuk setup awal (CREATE TABLE + INSERT data contoh) cukup pakai `sqlite3` karena simpel dan tidak butuh GUI. Koneksi `sqlite3` ditutup (`connection.close()`) sebelum GUI jalan, lalu GUI buka koneksi sendiri lewat `QSqlDatabase("QSQLITE")`. **Driver `QSQLITE` itu tetap SQLite juga**, dan file DB-nya sama (`DB_PATH`), cuma diakses lewat Qt.

**Singkatnya:** `sqlite3` dipakai untuk setup data di belakang layar, QSql dipakai untuk menampilkan data di GUI karena terintegrasi langsung dengan widget Qt.

---

## 2. Apa kegunaan QTableView? Jelasin syntax widget-widget PyQt di code.py (QLineEdit, QTabWidget, dll)

### QTableView
Widget untuk **menampilkan data dalam bentuk tabel** (baris × kolom). QTableView **tidak menyimpan data sendiri**, datanya diambil dari **model** (konsep Model/View).
```python
self.table_transaksi = QTableView()                     # bikin widget tabel
self.table_transaksi.setModel(self.model_transaksi)     # sambungkan ke model (data dari DB)
baris = self.table_transaksi.currentIndex().row()       # nomor baris yang sedang dipilih
```
- Model berubah (misal kena `setFilter`), tabel otomatis ikut berubah.
- Cell bisa di-double-click untuk diedit, lalu model menyimpan perubahannya ke DB.
- `currentIndex().row()` menghasilkan baris yang dipilih, atau `-1` kalau belum ada yang dipilih (makanya di code ada `max(..., 0)`).

### QSqlDatabase: koneksi DB versi Qt
```python
self.db = QSqlDatabase.addDatabase("QSQLITE")   # pilih driver SQLite
self.db.setDatabaseName(DB_PATH)                # file database (toko.db)
self.db.open()                                  # buka koneksi
```

### QSqlTableModel: model yang terhubung ke 1 tabel DB
```python
self.model_transaksi = QSqlTableModel(self, self.db)  # parent, koneksi
self.model_transaksi.setTable("transaksi")            # nama tabel di DB
self.model_transaksi.select()                         # SELECT * FROM transaksi
self.model_transaksi.setFilter("id_barang LIKE '%3%'")  # = WHERE ..., otomatis query ulang
```

### QApplication: wajib ada, mesin utama aplikasi Qt
```python
app = QApplication(sys.argv)   # dibuat SEKALI, sebelum widget apa pun
window = MainWindow()
sys.exit(app.exec())           # jalankan event loop (nunggu klik/ketik user)
```

### QMainWindow: jendela utama
```python
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistem Toko Kelontong")  # judul jendela
        self.resize(900, 550)                         # lebar, tinggi
        self.setCentralWidget(self.tabs)              # widget utama di tengah jendela
        self.show()                                   # tampilkan
```

### QTabWidget: wadah berisi beberapa tab
```python
self.tabs = QTabWidget()
self.tabs.addTab(tab_transaksi, "Transaksi")   # (widget isi tab, judul tab)
```

### QWidget: wadah kosong serbaguna
Dipakai sebagai "halaman" isi tab, karena `addTab` butuh widget, bukan layout.
```python
tab_transaksi = QWidget()
tab_transaksi.setLayout(layout)   # isi wadah dengan layout
```

### QLineEdit: kotak input teks 1 baris
```python
self.filter_tanggal = QLineEdit()
self.filter_tanggal.setPlaceholderText("Filter tanggal (2026-11-18)")  # teks abu-abu petunjuk
self.filter_tanggal.textChanged.connect(self.filter_transaksi)         # tiap ketik → panggil fungsi
teks = self.filter_tanggal.text()                                      # ambil isi teks
```

### QPushButton: tombol
```python
self.btn_record_transaksi = QPushButton("Buka Record")                 # teks tombol
self.btn_record_transaksi.clicked.connect(self.buka_record_transaksi)  # diklik → panggil fungsi
```

### QHBoxLayout / QVBoxLayout: pengatur posisi widget
- `QHBoxLayout` menyusun **H**orizontal (kiri → kanan)
- `QVBoxLayout` menyusun **V**ertikal (atas → bawah)
```python
atas = QHBoxLayout()
atas.addWidget(self.filter_tanggal)     # [tanggal][id barang][tombol] berjajar
atas.addWidget(self.filter_id_barang)
atas.addWidget(self.btn_record_transaksi)

layout = QVBoxLayout()
layout.addLayout(atas)                  # baris filter di atas
layout.addWidget(self.table_transaksi)  # tabel di bawahnya
```

### Signal & Slot (pola `.connect`)
Format: `widget.SIGNAL.connect(FUNGSI)`. Saat event terjadi, fungsinya dipanggil. Fungsi ditulis **tanpa ()**.
- `textChanged`: teks QLineEdit berubah
- `clicked`: tombol diklik

### Struktur tampilan di code.py
```
QMainWindow
└── QTabWidget (centralWidget)
    └── Tab "Transaksi" (QWidget)
        └── QVBoxLayout
            ├── QHBoxLayout: [QLineEdit tanggal][QLineEdit id_barang][QPushButton]
            └── QTableView  ← model: QSqlTableModel("transaksi") ← QSqlDatabase(toko.db)
```

---

## 3. Apa kegunaan QWidget?

**QWidget adalah class dasar (induk) dari SEMUA elemen tampilan di PyQt.** QLineEdit, QPushButton, QTableView, QTabWidget, bahkan QMainWindow, semuanya turunan dari QWidget.

```
QWidget
├── QLineEdit
├── QPushButton (lewat QAbstractButton)
├── QTableView  (lewat QAbstractItemView)
├── QTabWidget
└── QMainWindow
```
Karena itu semua widget punya method yang sama dari QWidget, misalnya `show()`, `resize()`, `setLayout()`, `setEnabled()`, `setVisible()`.

### Kegunaan di code.py: wadah/halaman kosong
```python
tab_transaksi = QWidget()          # bikin wadah kosong
tab_transaksi.setLayout(layout)    # isi dengan layout (filter + tabel)
self.tabs.addTab(tab_transaksi, "Transaksi")
```
**Kenapa perlu?** `addTab()` dan `setCentralWidget()` hanya menerima **widget**, bukan **layout**. Layout (QVBoxLayout/QHBoxLayout) itu cuma aturan posisi dan tidak bisa tampil sendiri. Jadi layout harus "ditempel" dulu ke sebuah QWidget.

```python
self.tabs.addTab(layout, "Transaksi")      # ❌ ERROR: layout bukan widget
self.tabs.addTab(tab_transaksi, "Transaksi")  # ✅ widget yang berisi layout
```

### Kegunaan lain
1. **Jendela sendiri.** QWidget tanpa parent bisa tampil sebagai jendela: `w = QWidget(); w.show()`.
2. **Bikin widget custom.** `class FormBarang(QWidget): ...` untuk menggabungkan beberapa widget jadi satu komponen.

**Singkatnya:** QWidget adalah dasar semua komponen GUI. Di code.py fungsinya sebagai wadah halaman tab supaya layout bisa ditampilkan.

---

## 4. Kenapa fungsi `buka_record_transaksi` (tombol "Buka Record") nggak bisa / nggak ngapa-ngapain?

**Karena fungsinya memang belum dibuat, masih placeholder (TODO).** Isinya cuma `print`:
```python
def buka_record_transaksi(self):
    baris = max(self.table_transaksi.currentIndex().row(), 0)
    # TODO: pindah ke tab Per Record (QDataWidgetMapper)
    print("buka transaksi baris", baris)
```
Jadi saat tombol diklik, **tombolnya sebenarnya jalan** (signal `clicked` sudah tersambung), tapi yang terjadi cuma tulisan `buka transaksi baris 0` di **terminal/console**, bukan di GUI. Kelihatannya seperti tidak bisa karena di jendela aplikasi tidak ada perubahan apa pun.

Yang belum ada:
1. **Tab "Per Record"**, halaman berisi form (QLineEdit per kolom) untuk menampilkan 1 data transaksi.
2. **`QDataWidgetMapper`**, penghubung model ke form, supaya tiap QLineEdit terisi data dari baris yang dipilih.
3. **Perintah pindah tab** ke tab tersebut.

Hal yang sama ada di `helper.py` (`buka_record_transaksi` & `buka_record_barang` juga cuma `print`).

**Singkatnya:** bukan error, tapi fiturnya belum diimplementasi. Fungsi itu cuma kerangka yang nge-print nomor baris ke terminal.

---

## 5. Di `filter_transaksi` kan ada 2 filter, kok query-nya cuma 1? Berarti di kotak filter tanggal bisa input id barang dong?

```python
def filter_transaksi(self):
    tanggal = self.filter_tanggal.text().replace("'", "''")
    id_barang = self.filter_id_barang.text().replace("'", "''")
    self.model_transaksi.setFilter(
        f"tanggal LIKE '%{tanggal}%' AND id_barang LIKE '%{id_barang}%'"
    )
```

### Kenapa cuma 1 query?
Karena **2 kondisi digabung dengan `AND`** dalam satu `WHERE`. Hasil akhirnya:
```sql
SELECT * FROM transaksi
WHERE tanggal LIKE '%<isi kotak tanggal>%'
  AND id_barang LIKE '%<isi kotak id barang>%'
```
- Kondisi 1 hanya mengecek kolom **tanggal**, diisi dari kotak tanggal.
- Kondisi 2 hanya mengecek kolom **id_barang**, diisi dari kotak id barang.
- `AND` artinya baris tampil kalau **dua-duanya cocok**.

Satu query sudah cukup. Kalau dibuat 2 `setFilter` terpisah, yang kedua akan **menimpa** yang pertama, jadi filternya tidak bisa jalan bersamaan.

### Kotak kosong = tidak memfilter
Kalau kotak kosong, jadinya `LIKE '%%'`, yang cocok dengan **semua** isi. Jadi:
| Kotak tanggal | Kotak id barang | Hasil |
|---|---|---|
| kosong | kosong | semua transaksi |
| `2026-11` | kosong | transaksi bulan 11 saja |
| kosong | `3` | transaksi yang id_barang-nya mengandung "3" |
| `2026-11` | `3` | dua syarat sekaligus |

### Kalau ngetik id barang di kotak tanggal?
**Tidak akan memfilter id barang.** Isi kotak tanggal selalu dicocokkan ke kolom `tanggal`. Contoh ketik `3` di kotak tanggal: yang muncul adalah transaksi yang **tanggalnya** mengandung angka 3 (misal `2026-11-03`, `2026-11-13`), bukan id_barang 3. Tidak error, tapi hasilnya salah sasaran.

### Catatan tambahan
- `LIKE '%3%'` itu **mengandung**, bukan sama persis. Jadi id `3`, `13`, `23` ikut muncul. Kalau mau persis, pakai `id_barang = 3`.
- `.replace("'", "''")` untuk escape tanda kutip, supaya input seperti `'` tidak bikin query error (SQL injection sederhana).
- Fungsi ini dipanggil otomatis tiap kali isi salah satu kotak berubah (`textChanged.connect(self.filter_transaksi)`).

---

## 6. Kenapa filter_transaksi pakai `AND`, bukan `OR`?

**Karena kalau pakai `OR`, filternya jadi tidak berfungsi.** Penyebabnya kotak yang kosong.

Ingat, kotak kosong menghasilkan `LIKE '%%'`, yang selalu **TRUE** untuk semua baris.

### Contoh: isi kotak tanggal `2026-11-03`, kotak id barang dibiarkan kosong
**Pakai OR:**
```sql
WHERE tanggal LIKE '%2026-11-03%' OR id_barang LIKE '%%'
--          (cocok/tidak)              (selalu TRUE)
```
`apa saja OR TRUE` hasilnya selalu TRUE, jadi **semua transaksi tetap muncul** dan filter tanggalnya tidak ada efeknya. ❌

**Pakai AND:**
```sql
WHERE tanggal LIKE '%2026-11-03%' AND id_barang LIKE '%%'
```
`X AND TRUE` hasilnya sama dengan X, jadi yang muncul **hanya tanggal 2026-11-03**. ✅

### Perbedaan makna
| | AND | OR |
|---|---|---|
| Arti | harus cocok **dua-duanya** | cocok **salah satu** saja |
| Isi 1 kotak saja | memfilter dengan benar | tidak memfilter (semua muncul) |
| Isi 2 kotak | makin sempit (filter bertumpuk) | makin lebar (gabungan hasil) |

Filter di aplikasi pada umumnya (Tokopedia, Excel, dll.) bersifat **menyaring bertahap**: makin banyak kotak yang diisi, hasilnya makin sedikit. Itu sifat `AND`.

### Kapan OR bisa dipakai?
Kalau cuma ada **1 kotak pencarian** untuk banyak kolom (search umum):
```python
cari = self.input_cari.text()
model.setFilter(f"tanggal LIKE '%{cari}%' OR id_barang LIKE '%{cari}%'")
```
Di code.py ada **2 kotak terpisah** untuk 2 kolom berbeda, jadi yang tepat `AND`.

---

## 7. Kalau baris `baris = max(self.table_transaksi.currentIndex().row(), 0)` dihapus sementara (biar dosen nggak nanya), oke nggak?

**Jangan dihapus satu baris itu saja. Program akan error saat tombol diklik.** Variabel `baris` masih dipakai di baris `print` di bawahnya:
```python
def buka_record_transaksi(self):
    # baris = max(...)   ← dihapus
    print("buka transaksi baris", baris)   # ❌ NameError: name 'baris' is not defined
```
Error ini muncul **saat tombol "Buka Record" diklik**, dan bisa bikin aplikasi crash. Lebih parah kalau terjadi pas demo di depan dosen.

### Kalau mau tetap dihapus, hapus juga print-nya
```python
def buka_record_transaksi(self):
    pass  # TODO: tampilan per record (QDataWidgetMapper)
```
Aman, tidak error, tapi tombolnya jadi tidak melakukan apa-apa.

### Saran: lebih baik dipertahankan, karena gampang dijelaskan
- `self.table_transaksi.currentIndex()`: cell yang sedang dipilih di tabel.
- `.row()`: nomor barisnya (mulai dari 0). Kalau **belum ada yang dipilih**, hasilnya **-1**.
- `max(..., 0)`: kalau hasilnya -1, diganti jadi 0 (baris pertama), supaya nomor barisnya tidak negatif.

Contoh: pilih baris ke-3, hasilnya `max(2, 0) = 2`. Belum pilih apa-apa, hasilnya `max(-1, 0) = 0`.

Kalau ditanya dosen: *"Untuk ambil nomor baris yang dipilih user, dan kalau belum pilih, default ke baris pertama. Nanti nomor baris ini dipakai untuk menampilkan data per record."*

---

## 8. Kenapa `self.setCentralWidget(self.tabs)` dan `self.show()` nggak ada di `table_view.py`?

Karena dua baris itu **cukup sekali** di `code.py` dan sudah ada di sana. Kalau ikut di-copy tiap bikin tabel baru, jadinya duplikat.

- `self.setCentralWidget(self.tabs)`: memasang **seluruh** QTabWidget (yang berisi semua tab) ke jendela. Satu jendela cukup dipasang sekali.
- `self.show()`: menampilkan jendela. Cukup sekali juga.

Karena itu blok tabel baru ditempel **sebelum** dua baris itu, supaya semua tab sudah ditambahkan (`addTab`) sebelum jendela dipasang dan ditampilkan:
```python
        # ===== TABEL TRANSAKSI =====
        ...
        self.tabs.addTab(tab_transaksi, "Transaksi")

        # ===== TABEL BARANG ===== (tempelan baru)
        ...
        self.tabs.addTab(tab_barang, "Barang")

        self.setCentralWidget(self.tabs)   # tetap sekali, di paling bawah
        self.show()
```

---

## 9. Berarti `self.setCentralWidget(self.tabs)` + `self.show()` boleh ditaruh di bawah fungsi (`def filter_transaksi` dll)?

**Tidak boleh.** Dua baris itu harus tetap **di dalam `__init__`** (paling bawah `__init__`).

Alasannya:
1. Kode yang jalan otomatis saat `MainWindow()` dibuat **cuma isi `__init__`**. Fungsi lain (`filter_transaksi`, `buka_record_transaksi`) baru jalan kalau dipanggil, misalnya saat diketik atau tombol diklik.
2. Kalau ditaruh **di luar fungsi** (langsung di badan class), muncul **`NameError: name 'self' is not defined`**, karena `self` hanya ada di dalam method.
3. Kalau ditaruh **di dalam `filter_transaksi`**, jendela baru muncul setelah user mengetik di filter. Padahal filternya belum kelihatan, jadi jendela **tidak pernah tampil**.

```python
class MainWindow(QMainWindow):
    def __init__(self):
        ...
        self.tabs.addTab(tab_transaksi, "Transaksi")
        self.setCentralWidget(self.tabs)   # ✅ di sini, akhir __init__
        self.show()

    def filter_transaksi(self):
        ...

    self.show()   # ❌ NameError: self tidak ada di luar method
```

**Yang boleh (opsional):** `show()` dipindah ke bagian `if __name__ == "__main__":`
```python
window = MainWindow()
window.show()        # sama saja dengan self.show() di __init__
```

---

## 10. Jelasin konsep layout horizontal (QHBoxLayout) & vertikal (QVBoxLayout)

Layout adalah **pengatur posisi widget**. Kita tidak perlu menentukan koordinat x/y manual, cukup bilang "susun berjajar" atau "susun menumpuk", lalu ukurannya otomatis menyesuaikan saat jendela di-resize.

| Layout | Arah | Urutan `addWidget` |
|---|---|---|
| `QHBoxLayout` | **H**orizontal, berjajar ke samping | kiri → kanan |
| `QVBoxLayout` | **V**ertikal, menumpuk ke bawah | atas → bawah |

### Langkah per langkah
**1. Bikin baris atas (horizontal):**
```python
atas = QHBoxLayout()
atas.addWidget(self.filter_tanggal)       # paling kiri
atas.addWidget(self.filter_id_barang)     # tengah
atas.addWidget(self.btn_record_transaksi) # paling kanan
```
Hasilnya: `[ Filter tanggal ][ Filter ID barang ][ Buka Record ]`

**2. Bikin susunan utama (vertikal):**
```python
layout = QVBoxLayout()
layout.addLayout(atas)                  # atas: baris filter (layout di dalam layout)
layout.addWidget(self.table_transaksi)  # bawah: tabel
```
- `addWidget(...)`: memasukkan **widget** (komponen).
- `addLayout(...)`: memasukkan **layout lain** (nested). Di sini baris horizontal `atas` dijadikan 1 bagian dari layout vertikal.

**3. Tempel layout ke wadah, lalu masukkan ke tab:**
```python
tab_transaksi = QWidget()
tab_transaksi.setLayout(layout)
self.tabs.addTab(tab_transaksi, "Transaksi")
```
Layout tidak bisa tampil sendiri, jadi ditempel ke QWidget (lihat soal no. 3).

### Gambaran hasilnya
```
┌─ Tab "Transaksi" (QWidget) ─────────────────────────────┐
│ QVBoxLayout (atas → bawah)                               │
│ ┌─ QHBoxLayout "atas" (kiri → kanan) ──────────────────┐ │
│ │ [Filter tanggal] [Filter ID barang] [Buka Record]   │ │
│ └──────────────────────────────────────────────────────┘ │
│ ┌─ QTableView ─────────────────────────────────────────┐ │
│ │ id_transaksi | id_barang | id_penjaga | tanggal ...  │ │
│ │ ...                                                   │ │
│ └──────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

**Intinya:** horizontal untuk yang **berjajar** (baris filter), vertikal untuk yang **bertumpuk** (filter di atas, tabel di bawah). Keduanya bisa digabung (layout di dalam layout) untuk bikin tampilan yang lebih kompleks.

---

## 11. Berarti QVBoxLayout itu yang nge-"wrap" (membungkus) kontennya ya?

**Iya, QVBoxLayout itu pembungkus paling luar** di tab ini. Dia membungkus 2 bagian lalu menyusunnya atas → bawah:
```
QVBoxLayout (pembungkus luar)
├── QHBoxLayout "atas"  → membungkus 2 filter + tombol
└── QTableView
```
Bungkus-membungkusnya bertingkat: QHBoxLayout membungkus baris filter, lalu QVBoxLayout membungkus QHBoxLayout itu + tabel.

**Catatan:** bedanya dengan istilah *wrap_content* di Android/CSS. Layout Qt **tidak menyusut seukuran isinya**, tapi **mengisi penuh** wadahnya (QWidget tab). Ruang yang ada dibagi ke isinya:
- Baris filter (QLineEdit, QPushButton) tingginya tetap, cuma 1 baris.
- QTableView mengambil **sisa ruang**. Kalau jendela diperbesar, tabelnya ikut membesar.

Jadi lebih tepat disebut: **QVBoxLayout membungkus & mengatur susunan isi**, ukurannya mengikuti wadah, bukan mengikuti isi.

---

## 12. Maksud `self.filter_tanggal.text().replace("'", "''")`: `.text()` buat apa, `.replace` buat apa, kenapa ada 2 inputan?

### 1. `.text()`: ambil isi kotak input
`.text()` **bukan mengubah int jadi teks**. Fungsinya mengambil apa yang diketik user di QLineEdit. Hasilnya **selalu string (str)**, karena QLineEdit memang kotak teks. Ketik `2026-11-18` hasilnya `"2026-11-18"`, ketik `3` hasilnya `"3"` (string, bukan int).

### 2. `.replace(lama, baru)`: ganti karakter
Ini method string bawaan Python, dan **2 inputannya** artinya:
```python
teks.replace(yang_dicari, penggantinya)
```
| Inputan | Isi | Arti |
|---|---|---|
| ke-1 | `"'"` | cari **1 tanda kutip** `'` |
| ke-2 | `"''"` | ganti jadi **2 tanda kutip** `''` |

Contoh: `"Jum'at".replace("'", "''")` hasilnya `"Jum''at"`.

### 3. Kenapa tanda kutip harus diganti?
Isi kotak dimasukkan ke dalam query SQL yang **diapit tanda kutip**:
```python
f"tanggal LIKE '%{tanggal}%' AND ..."
```
Kalau user mengetik `'`, tanpa replace query-nya jadi:
```sql
tanggal LIKE '%'%' AND ...      -- ❌ kutipnya nutup duluan → query ERROR
```
Dengan replace:
```sql
tanggal LIKE '%''%' AND ...     -- ✅ di SQL, '' artinya 1 karakter ' biasa
```
Di SQL, **`''` (2 kutip) adalah cara menulis tanda kutip sebagai teks biasa** (escape), bukan sebagai penutup string.

### Kegunaannya
1. **Mencegah error**: query tidak rusak kalau user mengetik `'`.
2. **Mencegah SQL Injection**: user iseng tidak bisa menyisipkan perintah SQL sendiri lewat kotak filter, misalnya `' OR 1=1 --`.

**Singkatnya:** `.text()` mengambil ketikan user (string), `.replace("'", "''")` membuat tanda kutip di ketikan itu aman dimasukkan ke query SQL.

---

## 13. Apa kegunaan QTabWidget? (ilustrasi box + syntax)

QTabWidget = wadah banyak halaman, yang tampil cuma 1, pindah dengan klik judul tab.

```
┌─ self (QMainWindow) ── self.setWindowTitle("Sistem Toko Kelontong") ─┐
│                                                                       │
│ ┌─ self.tabs = QTabWidget()  ── self.setCentralWidget(self.tabs) ──┐ │
│ │                                                                   │ │
│ │ ┌─────────────┐┌──────────┐                                       │ │
│ │ │ "Transaksi" ││ "Barang" │  ← judul tab (argumen ke-2 addTab)     │ │
│ │ └─────────────┘└──────────┘                                       │ │
│ │  ▲ self.tabs.addTab(tab_transaksi, "Transaksi")   → index 0       │ │
│ │                ▲ self.tabs.addTab(tab_barang, "Barang") → index 1 │ │
│ │ ┌─ tab_transaksi = QWidget()  (argumen ke-1 addTab) ────────────┐ │ │
│ │ │                                                               │ │ │
│ │ │ ┌─ layout = QVBoxLayout() ──────────────────────────────────┐ │ │ │
│ │ │ │ ┌─ atas = QHBoxLayout() ────────────────────────────────┐ │ │ │ │
│ │ │ │ │ [QLineEdit tanggal] [QLineEdit id_barang] [QPushButton]│ │ │ │ │
│ │ │ │ └───────────────────────────────────────────────────────┘ │ │ │ │
│ │ │ │ ┌─ self.table_transaksi = QTableView() ─────────────────┐ │ │ │ │
│ │ │ │ │ id_transaksi | id_barang | tanggal | qty | ...        │ │ │ │ │
│ │ │ │ └───────────────────────────────────────────────────────┘ │ │ │ │
│ │ │ └───────────────────────────────────────────────────────────┘ │ │ │
│ │ └───────────────────────────────────────────────────────────────┘ │ │
│ └───────────────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────────────┘
```
- Yang tampil cuma isi **1 tab**. Klik "Barang" → box `tab_transaksi` diganti box `tab_barang`.
- Pindah tab lewat code: `self.tabs.setCurrentIndex(1)` (0 = Transaksi, 1 = Barang).
- Cek tab aktif: `self.tabs.currentIndex()`.

**Kegunaan:** banyak tabel dalam 1 jendela, tidak bertumpuk, tidak perlu bikin jendela baru.

---

## 14. QTabWidget kan di-`setCentralWidget`, kenapa judul tab-nya tetap di kiri? Emang default?

**Iya, default-nya judul tab rata kiri.** "Central" di `setCentralWidget` **bukan berarti posisi di tengah**, tapi artinya **area utama** jendela QMainWindow:

```
┌─ QMainWindow ──────────────────────────────┐
│  menuBar      (kosong, tidak dipakai)      │
│  toolBar      (kosong, tidak dipakai)      │
│ ┌─ centralWidget = self.tabs ────────────┐ │
│ │ [Transaksi][Barang]  ← rata kiri       │ │  ← area utama, isinya
│ │                         (default)      │ │    memenuhi jendela
│ │  isi tab ...                           │ │
│ └────────────────────────────────────────┘ │
│  statusBar    (kosong, tidak dipakai)      │
└────────────────────────────────────────────┘
```
Jadi `setCentralWidget` artinya "jadikan self.tabs isi utama jendela", dan ukurannya memenuhi jendela. Posisi judul tab di dalamnya diatur terpisah.

### Kalau mau judul tab di tengah
```python
self.tabs.setStyleSheet("QTabWidget::tab-bar { alignment: center; }")
```
```
│ │          [Transaksi][Barang]           │ │
```

### Kalau mau pindah sisi (atas/bawah/kiri/kanan)
```python
self.tabs.setTabPosition(QTabWidget.TabPosition.South)  # North (default), South, West, East
```

---

## 15. Masih bingung: kenapa `'` harus di-replace jadi `''`? (versi pelan-pelan)

### Langkah 1: di SQL, teks ditandai pakai kutip `'`
```sql
WHERE tanggal LIKE '%2026%'
--                 ^      ^
--               buka   tutup
```
Database membaca: **mulai dari `'` pertama sampai `'` berikutnya = teks**.

### Langkah 2: isi kotak filter ditempel di antara kutip itu
```python
f"tanggal LIKE '%{tanggal}%'"
```
Kotak diisi `2026` hasilnya `tanggal LIKE '%2026%'` ✅ normal.

### Langkah 3: masalahnya kalau user ngetik tanda kutip
Misal user ngetik **`Jum'at`** (ada `'` di tengah):
```sql
tanggal LIKE '%Jum'at%'
--           ^    ^
--         buka  TUTUP ← database kira teksnya selesai di sini!
```
Database membaca teksnya cuma `%Jum`, lalu sisanya `at%'` dianggap **perintah SQL**. Karena `at%'` bukan perintah yang valid, hasilnya **ERROR**.

### Langkah 4: solusinya, kasih tahu database "ini kutip biasa, bukan penutup"
Aturan SQL: **tulis kutip 2 kali (`''`) = 1 karakter kutip biasa.**
```python
"Jum'at".replace("'", "''")   # hasil: "Jum''at"
```
```sql
tanggal LIKE '%Jum''at%'
--           ^    ^^    ^
--         buka  kutip  tutup
--               biasa
```
Database membaca teksnya **`%Jum'at%`** ✅ tidak error.

### Mirip dengan Python
Di Python, kalau mau kutip di dalam string yang pakai kutip, pakai `\`:
```python
teks = 'Jum\'at'    # \' = kutip biasa, bukan penutup string
```
Di **SQL** caranya bukan `\'`, tapi **`''`**. Konsepnya sama: menandai bahwa kutip itu **bagian dari teks**.

### Kenapa penting? (SQL Injection)
Tanpa replace, user iseng bisa ngetik:
```
' OR '1'='1
```
query-nya jadi:
```sql
tanggal LIKE '%' OR '1'='1%' ...
```
Kutip dari user **menutup teks**, lalu `OR ...` dibaca sebagai **perintah**. Artinya user bisa mengubah isi query. Dengan replace, semua kutip dari user jadi teks biasa, jadi **tidak bisa keluar dari teks**.

**Singkatnya:** `'` adalah tanda buka/tutup teks di SQL. Kutip dari ketikan user harus diubah jadi `''` supaya dibaca sebagai huruf biasa, bukan penutup teks.

---
