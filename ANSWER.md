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

## 16. Sebenarnya `.replace("'", "''")` nggak perlu kan, kalau nggak ada yang ngetik `'` berarti aman?

**Secara teknis iya.** Kalau tidak ada yang mengetik `'`, filternya jalan normal walaupun tanpa replace.

**Tapi tetap lebih baik dipakai**, karena:
1. **Kita tidak bisa mengatur apa yang diketik user.** Salah ketik saja (`2026'11`) sudah bikin query error.
2. **Rawan dites dosen.** Mengetik `'` di kotak input itu cara klasik untuk ngetes aplikasi tahan error atau tidak.
3. **Biayanya cuma 1 method per input**, jauh lebih murah daripada aplikasi error pas demo.

Aturan umum: **input dari user tidak boleh langsung dipercaya**, harus diamankan dulu sebelum masuk ke query SQL.

Kalau ditanya dosen: *"Untuk escape tanda kutip, supaya kalau user mengetik `'` query-nya tidak error dan aman dari SQL injection."*

---

## 17. Tugas: tampilkan per-record di sub window (MDI) dengan 2 tabel berbeda, query berbeda (`code_mdi.py`)

File baru `code_mdi.py` = salinan `code.py`, tapi table view + filter dihapus. Isi jendela utama langsung `QMdiArea` (w14) dengan 2 sub window **preview** (baca saja, tanpa tambah/edit):

| Sub window | Tabel | Query | Model |
|---|---|---|---|
| Record Transaksi | `transaksi` | `SELECT * FROM transaksi` | `self.model_transaksi` |
| Record Barang | `barang` | `SELECT * FROM barang` | `self.model_barang` |

Tiap sub window: `QFormLayout` + `QDataWidgetMapper` (w13) + tombol **Previous** / **Next**.

```python
self.mdi = QMdiArea()                                  # w14: wadah sub window
self.model_barang = QSqlTableModel(self, self.db)      # w12
self.model_barang.setTable("barang")                   # query: SELECT * FROM barang
self.model_barang.select()
self.mapper_barang = QDataWidgetMapper()               # w13
self.mapper_barang.setModel(self.model_barang)
self.mapper_barang.addMapping(self.b_nama, 1)          # kotak b_nama <- kolom 1 (nama_barang)
self.mapper_barang.toFirst()                           # tampilkan record pertama
prev_b.clicked.connect(self.mapper_barang.toPrevious)  # tombol navigasi
next_b.clicked.connect(self.mapper_barang.toNext)
self.mdi.addSubWindow(sub_barang)                      # w14: widget jadi sub window
self.setCentralWidget(self.mdi)                        # MDI jadi isi jendela utama
```

---

## 18. Yakin nggak ada query/fungsi di `code_mdi.py` yang di luar materi (w1 to w14)?

Awalnya **ada**, sudah diganti semua:

| Sebelumnya (di luar materi) | Diganti dengan (ada di materi) |
|---|---|
| `fieldIndex("kolom")` | nomor kolom langsung, `addMapping(widget, 1)` (w13) |
| `mapper.setSubmitPolicy(ManualSubmit)` | `model.setEditStrategy(OnManualSubmit)` (w11) |
| `mapper.toLast()`, `mapper.setCurrentIndex()` | `insertRow(0)` + `toFirst()` (w11, w13) |
| `currentIndexChanged` + `index().data()` (label ID) | ID tidak ditampilkan |
| `setAttribute(WA_DeleteOnClose)`, `setActiveSubWindow` | dihapus (sama seperti w14) |
| `lambda` + fungsi helper `buat_sub_window` | method biasa per tabel (`tambah_barang`, `simpan_barang`, dst) |

Yang dipakai sekarang: `QSqlTableModel` + `setTable/select/setEditStrategy/insertRow/submitAll/revertAll` (w11, w12), `QDataWidgetMapper` + `addMapping/toFirst/toPrevious/toNext/submit` + `QFormLayout/QSpinBox/QLabel` (w13), `QMdiArea` + `addSubWindow/cascadeSubWindows/tileSubWindows` (w14).

---

## 19. Nggak usah CRUD, fokus ke preview aja

Tombol Tambah/Simpan beserta `setEditStrategy`, `insertRow`, `submitAll`, `revertAll`, `mapper.submit` dihapus dari `code_mdi.py`. Sekarang tiap sub window cuma:
- form berisi `QLineEdit` yang di-`setReadOnly(True)` (w3/week03e.py), jadi data hanya bisa dilihat;
- tombol **Previous** / **Next** untuk pindah record.

Karena tidak ada tambah data lagi, ID (kolom 0) ditampilkan lagi di form.

---

## 20. Nggak usah tombol Cascade/Tile dan loop `setReadOnly`, cukup QLineEdit biasa

Sudah dihapus. Sekarang `self.setCentralWidget(self.mdi)` langsung, isinya 2 sub window, tiap sub window cuma form `QLineEdit` + tombol **Previous** / **Next**.

Catatan: tanpa `setReadOnly`, kotak **bisa diketik**. Kalau diketik lalu pindah record, perubahannya ikut tersimpan ke database (default `QDataWidgetMapper` = AutoSubmit, default `QSqlTableModel` = OnRowChange). Jadi saat demo, jangan ketik di kotak kalau tidak mau datanya berubah.

---

## 21. Kan sudah ada QLineEdit, terus gunanya QFormLayout apa? QLineEdit bukannya bisa nerima input?

Betul, **QLineEdit** itu kotak isian 1 baris. Kotak ini bisa **menampilkan** teks dan juga **menerima input** dari user. Di `code_mdi.py`, `QDataWidgetMapper` mengisi kotak ini dengan data record yang sedang aktif (`addMapping(self.b_nama, 1)`).

**QFormLayout** bukan widget, tapi **layout** (pengatur posisi). Tugasnya menyusun pasangan **label + kotak** jadi 2 kolom rapi: label di kiri, kotak di kanan, 1 pasangan per baris.

```python
form_b = QFormLayout()
form_b.addRow(QLabel("Nama Barang"), self.b_nama)   # 1 baris: label kiri, QLineEdit kanan
form_b.addRow(QLabel("Harga"), self.b_harga)
```
Hasilnya:
```
Nama Barang  [ Indomie   ]
Harga        [ 3500      ]
Satuan       [ bungkus   ]
```

| | QLineEdit | QFormLayout |
|---|---|---|
| Jenis | widget (kelihatan di layar) | layout (tidak kelihatan, cuma mengatur posisi) |
| Tugas | tempat teks: tampil & input | menyusun label + widget jadi baris-baris rapi |
| Analogi | kotak formulir | kertas formulir bergaris yang menata kotak-kotaknya |

**Kalau tanpa QFormLayout**, tiap baris harus dibuat manual pakai `QHBoxLayout` (label + kotak) lalu semua baris ditumpuk pakai `QVBoxLayout`. Hasilnya sama tapi kodenya lebih panjang, dan labelnya belum tentu sejajar.

Jadi keduanya dipakai bersama: QLineEdit = **isinya**, QFormLayout = **susunannya**.

---

## 22. `self.mapper_barang.toFirst()` buat apa? Apakah nge-set ke data awal dulu?

**Iya.** `toFirst()` = pindahkan mapper ke **record pertama** (baris ke-0), lalu isi semua kotak dengan data baris itu.

Kenapa perlu: setelah `setModel()` + `addMapping()`, mapper **belum menunjuk ke baris mana pun** (posisinya `-1`). Akibatnya semua kotak masih **kosong** saat aplikasi dibuka.

Hasil tes (tabel `barang`):
```
tanpa toFirst : posisi -1  -> kotak Nama Barang = ''         (kosong)
toFirst()     : posisi  0  -> kotak Nama Barang = 'Indomie'  (record pertama)
```

```python
self.mapper_barang.setModel(self.model_barang)   # sambungkan ke data
self.mapper_barang.addMapping(self.b_nama, 1)    # kotak <- kolom
self.mapper_barang.toFirst()                     # tampilkan record pertama
```

Navigasi lain di `QDataWidgetMapper` (w13):

| Method | Pindah ke |
|---|---|
| `toFirst()` | record pertama |
| `toPrevious()` | record sebelumnya (tombol Previous) |
| `toNext()` | record berikutnya (tombol Next) |

Kalau `toFirst()` dihapus, form kosong sampai user klik **Next** (dari -1 jadi 0, baru muncul Indomie). Jadi `toFirst()` dipakai supaya begitu aplikasi dibuka, form langsung menampilkan data.

---

## 23. Berarti setiap run, dia selalu pindah ke indeks awal?

**Iya.** `toFirst()` ada di dalam `__init__`, dan `__init__` jalan **1 kali setiap aplikasi dibuka** (`window = MainWindow()`). Jadi setiap run, form selalu mulai dari record pertama (indeks 0).

- Posisi record **tidak diingat** antar run. Misalnya terakhir di record ke-5 lalu aplikasi ditutup, saat dibuka lagi tetap mulai dari record pertama.
- Selama aplikasi berjalan, `toFirst()` **tidak dipanggil lagi**. Pindah record setelah itu cuma lewat tombol Previous/Next.
- Kalau datanya berubah (misal ada record baru), yang tampil pertama tetap baris ke-0 dari hasil `SELECT * FROM barang`.

---

## 24. `toPrevious` dapet dari mana?

`toPrevious` adalah **method bawaan** class `QDataWidgetMapper` dari PyQt6. Kita **tidak membuatnya sendiri**, makanya tidak ada `def toPrevious` di `code_mdi.py`.

```python
from PyQt6.QtWidgets import QDataWidgetMapper    # class-nya di-import di sini

self.mapper_barang = QDataWidgetMapper()         # bikin objek mapper
prev_b.clicked.connect(self.mapper_barang.toPrevious)   # pakai method bawaannya
```

Method bawaan `QDataWidgetMapper` yang dipakai: `setModel`, `addMapping`, `toFirst`, `toPrevious`, `toNext`. Semuanya sudah disediakan Qt, sama seperti `setText` di QLineEdit. Di materi dipakai persis sama di `w13/widget_mapper_controls.py`:
```python
prev_rec.clicked.connect(self.mapper.toPrevious)
```

**Kenapa ditulis tanpa kurung `()`?**
- `toPrevious` (tanpa kurung) = **memberikan fungsinya** ke tombol, nanti dijalankan **saat tombol diklik**.
- `toPrevious()` (pakai kurung) = **langsung dijalankan sekarang** (saat `__init__`), lalu yang dikirim ke `connect` adalah hasilnya (`None`). Aplikasi langsung error: `TypeError: argument 1 has unexpected type 'NoneType'`.

Kalau sudah di record pertama lalu klik Previous, tidak terjadi apa-apa (tidak error), karena tidak ada record sebelumnya.

---

## 25. `toPrevious` ada di file mana?

**1. Dipakai di project (`code_mdi.py`):**
- `code_mdi.py:146` → `prev_t.clicked.connect(self.mapper_transaksi.toPrevious)`
- `code_mdi.py:191` → `prev_b.clicked.connect(self.mapper_barang.toPrevious)`

**2. Contoh di materi kuliah:**
- `w13/widget_mapper_controls.py:90` → `prev_rec.clicked.connect(self.mapper.toPrevious)`

**3. Asalnya (library PyQt6, ikut ter-install di `.venv`):**
- `.venv/Lib/site-packages/PyQt6/QtWidgets.pyd` = kode aslinya (sudah dikompilasi dari C++ Qt, tidak bisa dibaca sebagai teks).
- `.venv/Lib/site-packages/PyQt6/QtWidgets.pyi` = "daftar isi" untuk dibaca, baris 2350 dan 2359:
```python
class QDataWidgetMapper(QtCore.QObject):
    ...
    def toPrevious(self) -> None: ...
    def toNext(self) -> None: ...
    def toLast(self) -> None: ...
    def toFirst(self) -> None: ...
```
`...` artinya isinya tidak ditulis di situ, karena kode aslinya ada di `.pyd`. File `.pyi` cuma memberi tahu nama method dan parameternya (dipakai juga oleh VS Code untuk autocomplete).

Masuk ke kode kita lewat: `from PyQt6.QtWidgets import QDataWidgetMapper`.

---

## 26. Hapus tombol Previous/Next dan form, cukup tabelnya saja (preview MDI)

`code_mdi.py` sekarang: `QMdiArea` berisi 2 sub window, **isinya langsung `QTableView`** (tanpa form, tanpa tombol, tanpa `QDataWidgetMapper`).

```python
self.mdi = QMdiArea()                                   # w14: wadah sub window

self.model_transaksi = QSqlTableModel(self, self.db)    # w12
self.model_transaksi.setTable("transaksi")              # query 1: SELECT * FROM transaksi
self.model_transaksi.select()
self.table_transaksi = QTableView()                     # w12: widget tabel
self.table_transaksi.setModel(self.model_transaksi)
self.table_transaksi.setWindowTitle("Transaksi")        # judul sub window
self.mdi.addSubWindow(self.table_transaksi)             # w14: tabel jadi sub window

# sama untuk barang: query 2: SELECT * FROM barang

self.setCentralWidget(self.mdi)
```

| Sub window | Query | Jumlah baris (DB baru dari `code.py`) |
|---|---|---|
| Transaksi | `SELECT * FROM transaksi` | 8 |
| Barang | `SELECT * FROM barang` | 10 |

Import yang tersisa: `QApplication`, `QMainWindow`, `QMdiArea`, `QTableView` (+ `QSqlDatabase`, `QSqlTableModel`).

Catatan: cell di `QTableView` bisa di-double-click lalu diedit, dan perubahannya tersimpan ke database (default `QSqlTableModel` = OnRowChange). Saat demo, jangan edit cell kalau tidak mau datanya berubah.

---

## 27. `self.setCentralWidget(self.mdi)` buat apa? Buat menggabungkan tab utamanya kan?

**Bukan.** Di `code_mdi.py` sekarang **sudah tidak ada tab** (`QTabWidget` sudah dihapus). Baris ini tugasnya: menjadikan `self.mdi` (`QMdiArea`) **isi utama jendela** (`QMainWindow`).

`QMainWindow` punya 1 area tengah ("central widget"). Area itu harus diisi 1 widget, dan widget itu otomatis memenuhi jendela:
```
┌─ Sistem Toko Kelontong (QMainWindow) ─────┐
│ ┌─ central widget = self.mdi (QMdiArea) ─┐│
│ │ ┌─ Transaksi ─┐   ┌─ Barang ─┐         ││
│ │ │ QTableView  │   │QTableView│         ││
│ │ └─────────────┘   └──────────┘         ││
│ └────────────────────────────────────────┘│
└───────────────────────────────────────────┘
```

Yang "menggabungkan" 2 tabel itu justru `QMdiArea` lewat `self.mdi.addSubWindow(...)`. `setCentralWidget` cuma menaruh `QMdiArea` itu ke dalam jendela.

**Kalau baris ini dihapus:** `QMdiArea` beserta kedua tabelnya tidak ditempel ke jendela, jadi yang tampil **jendela kosong**.

(Di `code.py` yang lama, isinya `self.setCentralWidget(self.tabs)`, yaitu QTabWidget yang jadi isi utama. Konsepnya sama, cuma widgetnya beda.)

---

## 28. Kenapa `connection` (sqlite3) di-`close()`?

```python
connection = sqlite3.connect(DB_PATH)   # koneksi 1: sqlite3
if db_is_new:
    setup_database(connection)          # CREATE TABLE + INSERT, lalu db.commit()
tampilkan(connection)                   # print isi tabel ke terminal
connection.close()                      # <- tutup koneksi 1

app = QApplication(sys.argv)
window = MainWindow()                   # di dalamnya: koneksi 2, QSqlDatabase("QSQLITE")
```

Ada **2 koneksi** ke file yang sama (`toko.db`):
1. `sqlite3`: cuma untuk setup awal + print ke terminal.
2. `QSqlDatabase`: untuk menampilkan tabel di GUI.

Koneksi 1 di-close karena **tugasnya sudah selesai** sebelum GUI jalan:
- **Tidak dipakai lagi.** Setelah `tampilkan()`, semua pekerjaan `sqlite3` selesai. Kalau tidak ditutup, koneksi itu tetap terbuka sia-sia sampai aplikasi ditutup.
- **Supaya tidak bentrok dengan koneksi GUI.** SQLite mengunci file saat ada yang menulis. Kalau koneksi `sqlite3` masih terbuka dengan perubahan yang belum selesai, koneksi Qt bisa kena error `database is locked` saat menyimpan.
- **Kebiasaan yang benar:** buka koneksi, pakai, lalu tutup.

Data **tidak hilang** saat di-close, karena sudah disimpan permanen lewat `db.commit()` di akhir `setup_database()`.

Kalau baris `connection.close()` dihapus, aplikasi tetap jalan (karena sudah commit), tapi koneksinya dibiarkan terbuka tanpa guna.

---

## 29. Ada referensi di dokumentasi/materi untuk `connection.close()`?

**Ada.**

**1. Materi kuliah w10 (Praktek DB 1):**

`w10/week09a.py`:
```python
import sqlite3  # Library bawaan python

connection = sqlite3.connect("test.sqlite")  # connect ke file sqlite
cursor = connection.cursor()  # koneksi
cursor.execute("""SELECT DATE('NOW')""")  # query
print(cursor.fetchall())
connection.commit()  # jika non select harus ada commit ...
connection.close()  # harus di close
```

`w10/week09b.py` (paling mirip dengan `setup_database` kita):
```python
cursor.execute("""CREATE TABLE product (...)""")
cursor.execute("INSERT INTO product (name, price) VALUES ('Printer' , 1000)")
connection.commit()  # commit setelah merubah
cursor.execute("SELECT * from product")
print(cursor.fetchall())
connection.close()
```
Polanya sama dengan `code_mdi.py`: **connect → CREATE/INSERT → commit → SELECT + print → close**.

**2. Dokumentasi resmi Python (`sqlite3.Connection.close`):**
> Close the database connection. Any pending transaction is not committed implicitly.

Artinya: `close()` menutup koneksi, dan perubahan yang **belum di-commit akan hilang**. Makanya urutannya harus `commit()` dulu (ada di akhir `setup_database()`), baru `close()`.

Link: https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.close

---

## 30. Apa itu MDI secara simple?

**MDI = Multiple Document Interface** = **1 jendela utama yang di dalamnya berisi banyak jendela kecil (sub window).**

Sub window itu bisa digeser, diperbesar/diperkecil, di-minimize, dan ditutup, tapi **tetap berada di dalam jendela utama** (tidak bisa keluar).

```
┌─ Jendela utama ──────────────────────────┐
│  ┌─ Transaksi ──────┐                    │
│  │ tabel transaksi  │  ┌─ Barang ──────┐ │
│  │                  │  │ tabel barang  │ │
│  └──────────────────┘  └───────────────┘ │
└──────────────────────────────────────────┘
```

**Contoh sehari-hari:** Excel versi lama atau Photoshop, di mana beberapa file terbuka sebagai jendela kecil di dalam 1 aplikasi.

**Di PyQt6:**
```python
self.mdi = QMdiArea()                         # wadahnya (area MDI)
self.mdi.addSubWindow(self.table_transaksi)   # tambah sub window 1
self.mdi.addSubWindow(self.table_barang)      # tambah sub window 2
self.setCentralWidget(self.mdi)               # wadah jadi isi jendela utama
```

**Bedanya dengan tab (`QTabWidget`):**

| | Tab | MDI |
|---|---|---|
| Yang kelihatan | 1 halaman sekaligus | banyak sub window **sekaligus** |
| Pindah isi | klik judul tab | klik / geser sub window |

Catatan w14: *"bisa menggunakan mdi atau tab widget"*.

---

## 31. Ganti tabel transaksi di code_mdi.py jadi query manual (id_barang → nama_barang)

`QSqlTableModel` cuma bisa 1 tabel, jadi ganti ke **`QSqlQueryModel`** + `setQuery("...")`, sama seperti `w11/wk10b-main.py` dan `w13/tableview_querymodel_search.py` (`INNER JOIN`).

Query kamu kurang **koma** setelah `trx.*`. Kolom ditulis satu-satu supaya `id_barang` tidak ikut tampil:

```python
self.model_transaksi = QSqlQueryModel(self)
self.model_transaksi.setQuery(
    "SELECT trx.id_transaksi, brg.nama_barang, trx.id_penjaga, "
    "trx.tanggal, trx.qty, trx.total_harga "
    "FROM transaksi AS trx "
    "INNER JOIN barang AS brg ON trx.id_barang = brg.id_barang"
)
```

Catatan: `QSqlQueryModel` **read-only** (tidak bisa edit langsung di tabel).

---

## 32. Beda LEFT JOIN vs INNER JOIN di tabel transaksi

- **INNER JOIN** → cuma tampil transaksi yang `id_barang`-nya **ada** di tabel `barang`.
- **LEFT JOIN** → **semua** transaksi tetap tampil; kalau barangnya tidak ketemu (misal sudah dihapus), `nama_barang` jadi **NULL / kosong**.

Contoh: transaksi id_barang = 99, tapi barang 99 sudah dihapus → INNER JOIN: baris hilang. LEFT JOIN: baris tetap ada, nama_barang kosong.

Kalau data rapi (semua id_barang valid), hasil keduanya **sama**.

---

## 33. Alasan pakai INNER JOIN (bukan LEFT JOIN)

1. **Setiap transaksi pasti punya barang.** Tidak mungkin ada transaksi tanpa barang, jadi tidak ada data yang "hilang" pakai INNER JOIN.
2. **Yang ditampilkan cuma data yang lengkap.** Kalau ada transaksi yang barangnya tidak ada (data rusak), lebih baik tidak tampil daripada muncul dengan nama barang kosong.
3. **Sesuai materi kuliah:** `w13/tableview_querymodel_search.py` juga pakai `INNER JOIN`.

Kalimat simpel buat jawab: *"Karena setiap transaksi pasti punya barang, jadi cukup INNER JOIN. LEFT JOIN baru perlu kalau mau tetap menampilkan transaksi yang barangnya sudah tidak ada."*

---

## 34. Kalau dosen tetap ngotot soal LEFT JOIN, jawaban paling oke

**Kartu as: FOREIGN KEY.** Di tabel `transaksi` ada `FOREIGN KEY (id_barang) REFERENCES barang(id_barang)` (lihat `dabtase.txt`). Jadi secara desain database, transaksi **wajib** menunjuk ke barang yang ada → hasil INNER JOIN dan LEFT JOIN **pasti sama**.

Jawaban:
> "Di tabel transaksi, id_barang sudah saya buat FOREIGN KEY ke tabel barang, jadi tidak mungkin ada transaksi yang barangnya tidak ada. Karena itu hasil INNER JOIN dan LEFT JOIN sama, dan saya pilih INNER JOIN karena memang hanya data transaksi yang lengkap yang ingin ditampilkan."

Kalau masih ngotot → **akui poinnya + tunjukkan fleksibel**:
> "Betul Pak/Bu, LEFT JOIN lebih aman kalau misalnya data barang terhapus, supaya transaksinya tidak hilang dari laporan. Kalau mau, cukup ganti `INNER JOIN` jadi `LEFT JOIN`, kodenya yang lain tidak berubah."

Catatan: di SQLite foreign key baru benar-benar dicek kalau `PRAGMA foreign_keys = ON`. Jangan bahas ini kecuali ditanya.

---

## 35. Tampilan per record untuk tabel barang (code_mdi.py)

Pola diambil dari `w13/widget_mapper_controls.py` (`QDataWidgetMapper`). MDI cuma 2 subwindow: **"Transaksi"** (table view) dan **"Barang (Per Record)"**. Table view barang dihapus; `model_barang` tetap ada karena dipakai mapper.

```python
self.mapper = QDataWidgetMapper()
self.mapper.setModel(self.model_barang)      # QSqlTableModel tabel barang
self.mapper.addMapping(self.id_barang, 0)    # QLineEdit (disabled, PK)
self.mapper.addMapping(self.nama_barang, 1)  # QLineEdit
self.mapper.addMapping(self.harga, 2)        # QLineEdit
self.mapper.addMapping(self.satuan, 3)       # QLineEdit
self.mapper.addMapping(self.stok, 4)         # QLineEdit
self.mapper.toFirst()
```
- Angka di `addMapping` = nomor kolom tabel `barang` (0 id_barang, 1 nama_barang, 2 harga, 3 satuan, 4 stok).
- Tidak ada tombol maupun fungsi CRUD (lihat #38). Form hanya menampilkan record lewat `mapper.toFirst()`.
- Tidak pakai `lambda` (tidak diajarkan di w1–w14).

---

## 36. `setRange` di code_mdi.py untuk apa? Bukannya belum dipelajari?

Sudah ada di materi:
- **w3** (`week03f.py`, `week03g.py`): `widget.setMinimum(-10)`, `widget.setMaximum(3)`, dengan komentar `# widget.setRange(-10,3)`. `setRange(min, max)` = `setMinimum` + `setMaximum` sekaligus.
- **w13** (`widget_mapper_controls.py`): `self.track_id.setRange(0, 2147483647)`. Pola ini yang dicontoh.

**Kenapa wajib:** batas bawaan `QSpinBox` cuma **0–99**. Tanpa `setRange`, harga Indomie 3500 tampil **99** dan stok 200 juga jadi **99**. Kalau lalu diklik Save Changes, angka 99 itu yang tersimpan ke database.

`2147483647` = batas maksimal integer 32-bit, nilai terbesar yang bisa ditampung `QSpinBox` (sama seperti di w13).

Kalau mau gaya w3: `self.harga.setMinimum(0)` + `self.harga.setMaximum(2147483647)`, hasilnya sama.

---

## 37. `setRange` dan `setPrefix` nggak terlalu kepake, hapus aja

Sudah dihapus. Tapi `setRange` **tidak bisa dihapus sendirian** selama masih pakai `QSpinBox`, karena batas bawaannya 0–99 (lihat #36). Jadi semua `QSpinBox` di form per record diganti jadi `QLineEdit`:

```python
self.id_barang = QLineEdit()
self.id_barang.setDisabled(True)
self.nama_barang = QLineEdit()
self.harga = QLineEdit()
self.satuan = QLineEdit()
self.stok = QLineEdit()
```
- Polanya dari **w11** (`wk10b-main.py`): id, name, price ditampilkan di `lineEdit` biasa.
- `QLineEdit` tidak punya batas angka, jadi 3500, 70000, dll. tampil utuh.
- Sudah dites: edit stok jadi 199 lalu Save Changes, di database tersimpan `199` bertipe integer (SQLite otomatis ubah teks angka jadi INTEGER karena kolomnya `INTEGER`).
- Import `QSpinBox` ikut dihapus.

---

## 38. Tidak ada tombol apapun maupun fungsi untuk CRUD

Tombol **Previous, Next, Save Changes** di form "Barang (Per Record)" dihapus semua. Form sekarang langsung pakai `QFormLayout`:

```python
self.mapper.toFirst()

self.record_barang = QWidget()
self.record_barang.setLayout(form)
```
- `QHBoxLayout`, `QVBoxLayout`, `QPushButton` tidak dipakai lagi, jadi import-nya ikut dihapus.
- Akibatnya form cuma menampilkan **record pertama** (Indomie), tidak bisa pindah record dan tidak bisa simpan.
- Catatan: notulensi w14 menyebut syarat "tampilan per record **tombol navigasi**". Kalau dosen minta navigasi, tinggal tambah lagi tombol Previous/Next yang di-connect ke `self.mapper.toPrevious` / `self.mapper.toNext` (pola w13).

---

## 39. Apa kegunaan QDataWidgetMapper?

`QDataWidgetMapper` (materi **w13**, `widget_mapper_controls.py`) = penghubung antara **model** (data dari database) dan **widget biasa** (`QLineEdit`, `QSpinBox`, dll.), supaya data bisa ditampilkan **satu record (satu baris) per tampilan** dalam bentuk form, bukan tabel.

Bedanya dengan `QTableView`:

| | `QTableView` | `QDataWidgetMapper` |
|---|---|---|
| Tampilan | banyak baris sekaligus (tabel) | 1 baris saja, tiap kolom di widget sendiri (form) |
| Di code_mdi.py | subwindow "Transaksi" | subwindow "Barang (Per Record)" |

Cara pakainya di `code_mdi.py`:
```python
self.mapper = QDataWidgetMapper()
self.mapper.setModel(self.model_barang)      # 1. ambil data dari model (QSqlTableModel barang)
self.mapper.addMapping(self.id_barang, 0)    # 2. kolom 0 (id_barang)   -> QLineEdit id_barang
self.mapper.addMapping(self.nama_barang, 1)  #    kolom 1 (nama_barang) -> QLineEdit nama_barang
self.mapper.addMapping(self.harga, 2)        #    kolom 2 (harga)       -> QLineEdit harga
self.mapper.addMapping(self.satuan, 3)       #    kolom 3 (satuan)      -> QLineEdit satuan
self.mapper.addMapping(self.stok, 4)         #    kolom 4 (stok)        -> QLineEdit stok
self.mapper.toFirst()                        # 3. tampilkan record pertama
```

**Kenapa pakai ini, bukan isi manual?** Di **w11** (`wk10b-main.py`) record diisi manual:
```python
self.record = self.model.record(MainWindow.recno)
self.lineEdit.setText(str(self.record.value("id")))
```
Harus `setText` tiap widget setiap pindah record, dan simpan perubahan juga manual. Dengan `QDataWidgetMapper` cukup `addMapping` sekali, sisanya otomatis.

Method lain yang ada di materi w13 (sekarang tidak dipakai karena tombol dihapus, lihat #38):
- `toNext()` / `toPrevious()`: pindah ke record berikut / sebelumnya.
- `submit()`: simpan isi form kembali ke model/database.

---

## 40. QFormLayout buat apa?

`QFormLayout` (materi **w13**, `widget_mapper_controls.py`) = layout khusus untuk **form**: tiap baris berisi **label di kiri** dan **widget input di kanan**, otomatis rapi sejajar.

Di `code_mdi.py`:
```python
form = QFormLayout()
form.addRow(QLabel("ID Barang"), self.id_barang)      # baris 1: label | QLineEdit
form.addRow(QLabel("Nama Barang"), self.nama_barang)  # baris 2
form.addRow(QLabel("Harga"), self.harga)              # baris 3
form.addRow(QLabel("Satuan"), self.satuan)            # baris 4
form.addRow(QLabel("Stok"), self.stok)                # baris 5

self.record_barang = QWidget()
self.record_barang.setLayout(form)                    # form jadi isi subwindow "Barang (Per Record)"
```

Hasilnya:
```
ID Barang    [ 1         ]
Nama Barang  [ Indomie   ]
Harga        [ 3500      ]
Satuan       [ bungkus   ]
Stok         [ 200       ]
```

**Kenapa bukan QVBoxLayout / QHBoxLayout?** Kalau pakai `QVBoxLayout`, tiap baris label + input harus dibungkus `QHBoxLayout` sendiri, dan kotak input belum tentu sejajar. `QFormLayout` cukup satu `addRow(label, widget)` per baris, kolom label dan kolom input otomatis lurus.

Cocok dipakai bersama `QDataWidgetMapper` (#39): mapper yang mengisi datanya, `QFormLayout` yang mengatur tampilannya.

---

## 41. Foreign key di tabel transaksi itu CASCADE atau RESTRICT?

**Dua-duanya bukan.** Di `setup_database`:
```sql
FOREIGN KEY (id_barang) REFERENCES barang(id_barang),
FOREIGN KEY (id_penjaga) REFERENCES penjaga(id_penjaga)
```
Tidak ada `ON DELETE ...` / `ON UPDATE ...`, jadi SQLite pakai default **NO ACTION**. Perilakunya mirip RESTRICT: barang yang masih dipakai di transaksi **tidak boleh dihapus** (bedanya, NO ACTION dicek di akhir statement, RESTRICT langsung).

**Tapi:** di SQLite, foreign key baru dicek kalau `PRAGMA foreign_keys = ON` (ada di materi **w13**, `widget_mapper.py`). Di `code_mdi.py` PRAGMA ini **tidak dipasang**, jadi FK sekarang **tidak dicek sama sekali**.

Sudah dites di salinan `toko.db`, hapus barang id 1 (Indomie, dipakai transaksi):
- Tanpa PRAGMA: hapus **berhasil**, transaksinya tetap ada tapi barangnya hilang (data "yatim").
- Dengan `PRAGMA foreign_keys = ON`: **ditolak**, `FOREIGN KEY constraint failed`.

Kalau ditanya dosen, jawaban singkat:
> "Default-nya NO ACTION, mirip RESTRICT: barang yang sudah ada di transaksi tidak bisa dihapus, asalkan `PRAGMA foreign_keys = ON`. Kalau mau CASCADE, tambahkan `ON DELETE CASCADE` di belakang `REFERENCES barang(id_barang)`, tapi itu berbahaya karena hapus 1 barang akan ikut menghapus semua transaksinya."

---

## 42. Berarti default-nya CASCADE?

**Bukan.** Default di SQLite (dan SQL standar) adalah **NO ACTION**, bukan CASCADE. CASCADE **harus ditulis sendiri** (`ON DELETE CASCADE`).

| Aturan | Hapus barang yang masih dipakai transaksi | Perlu ditulis? |
|---|---|---|
| NO ACTION (default) | **ditolak** | tidak, otomatis |
| RESTRICT | **ditolak** | ya, `ON DELETE RESTRICT` |
| CASCADE | barang terhapus **+ semua transaksinya ikut terhapus** | ya, `ON DELETE CASCADE` |

Yang bikin bingung: di `code_mdi.py` hapus barang memang **berhasil**. Tapi itu **bukan CASCADE**. Itu karena `PRAGMA foreign_keys = ON` tidak dipasang, jadi FK diabaikan. Buktinya (tes #41): setelah barang id 1 dihapus, transaksinya **masih ada**. Kalau CASCADE, transaksinya ikut **hilang**.

Jadi:
- Tanpa PRAGMA → FK tidak dicek sama sekali (bukan cascade, bukan restrict).
- Dengan PRAGMA → NO ACTION (mirip restrict, hapus ditolak).

---

## 43. Berarti bisa ngehapus salah satu tabel yang di-FK?

**Iya, selama `PRAGMA foreign_keys = ON` tidak dipasang** (kondisi `code_mdi.py` sekarang). Dites di salinan `toko.db`:

| Perintah | Tanpa PRAGMA (sekarang) | Dengan `PRAGMA foreign_keys = ON` |
|---|---|---|
| `DELETE FROM barang WHERE id_barang=1` | berhasil | **ditolak** |
| `DELETE FROM penjaga WHERE id_penjaga=1` | berhasil | **ditolak** |
| `DROP TABLE barang` (hapus seluruh tabel) | berhasil | **ditolak** |

Pesan ditolaknya: `FOREIGN KEY constraint failed`.

Akibat kalau berhasil: tabel `transaksi` masih menyimpan `id_barang` / `id_penjaga` yang barang/penjaganya sudah tidak ada. Query JOIN di subwindow "Transaksi" (`INNER JOIN barang`) jadi **tidak menampilkan** transaksi tersebut.

Kalau mau FK benar-benar dicek, tambahkan `PRAGMA foreign_keys = ON` (pola **w13** `widget_mapper.py`). Catatan: PRAGMA ini harus dijalankan **setiap kali buka koneksi**, tidak tersimpan di file database.

---

## 44. Baca semua dokumen perkuliahan (../../)

Oke, sudah dibaca semua: kode + notulensi w1–w14, slide/modul PDF (w1–w7, w10–w13), kontrak kuliah, soal UTS, dan soal UAS.

---

## 45. Cek code.py: syntax-nya sudah sesuai dokumentasi kuliah?

**Sebagian besar sudah, tapi ada beberapa yang tidak ada di materi w1–w14** (dicek dengan grep ke semua kode + PDF).

### Sudah sesuai materi
| Di code.py | Sumber materi |
|---|---|
| `sqlite3.connect` / `cursor` / `execute` / `commit` / `close`, `print(fetchall())` | w10 `week09a.py`, `week09b.py` |
| `QSqlDatabase.addDatabase("QSQLITE")`, `setDatabaseName`, `open` | w10 `wk09d-Main.py`, w11 |
| `QSqlTableModel` + `setTable` + `setEditStrategy(OnManualSubmit)` + `select` | w10/w11 `wk10a-main.py` |
| `submitAll`, `revertAll`, `lastError().text()` | w11 `wk10a-main.py`, w13 `widget_mapper.py` |
| `QSqlQueryModel` + `setQuery` + JOIN | w11 `wk10b-main.py`, w13 `tableview_querymodel_search.py` |
| `QDataWidgetMapper` + `addMapping` + `toFirst/toPrevious/toNext` + `QFormLayout` | w13 `widget_mapper_controls.py` |
| `QMdiArea` + `addSubWindow` | w14 `wk13mdi_main.py` |
| `QLineEdit`, `setPlaceholderText`, `textChanged`, `QCheckBox`, `setEnabled/setDisabled` | w3, w4, w13 |
| `QHBoxLayout`/`QVBoxLayout` + `QWidget().setLayout` | w5 |
| `re.sub(...)` untuk buang karakter | w12 `tableview_tablemodel_filter.py` |
| `try/except ValueError` validasi angka | w4 `modifySegitiga.py`, w7 `segitiga.py` |
| f-string | w7 `segitiga.py`, w13 `widget_mapper.py` |

### TIDAK ada di materi
| Di code.py | Baris | Alternatif dari materi |
|---|---|---|
| `QDate`, `QDateEdit` (kalender filter) | 6, 13, 140–143 | `QLineEdit` biasa (w12/w13) |
| `QRegularExpression`, `QRegularExpressionValidator` | 6–7, 148–150 | cukup `re.sub` (w12), sudah ada di `filter_transaksi` |
| `QMessageBox` | 20, 301–340 | tampilkan pesan di `QLabel` (pola w4/w7 "Input tidak valid") atau `statusBar` (w6) |
| signal `.toggled` | 151–152 | `stateChanged` (w3 `week03b.py`) |
| `mapper.setSubmitPolicy(...)` | 196 | tidak dipakai di materi |
| `mapper.toLast`, `mapper.currentIndex`, `mapper.setCurrentIndex`, `mapper.revert` | 213, 272, 279, 331, 347–350 | materi cuma `toFirst/toPrevious/toNext/submit` |
| `lambda` | 210–213 | connect langsung ke method (`clicked.connect(self.mapper.toNext)`, w13) |
| `record.setGenerated`, `insertRecord`, `setRecord`, `model.record()` kosong | 321–337 | `model.insertRow(...)` + `submitAll()` (w11), atau `mapper.submit` (w13) |
| `.clear()`, `.setFocus()`, `.strip()`, `" AND ".join(...)` | 285–289, 298–299, 265 | Python/Qt dasar, tidak muncul di materi |
| filter `setQuery(f"... where ...")` (string disambung) | 266 | w13 pakai `QSqlQuery.prepare` + `bindValue` (lebih aman) |

### Catatan kecil
- `tampilkan()` baris 106: header menyebut kolom `No Nota`, padahal tabel `transaksi` tidak punya kolom itu.
- Baris 328: ada spasi berlebih di akhir baris (`target = None  `).

Syarat UAS (2+ tabel, 5+ record, SQL, PK–FK, 1 file, Table View 2 filter, per-record + navigasi + edit/tambah) **sudah terpenuhi semua**.

---

## 46. Yang paling "sus" (kelihatan bukan dari materi) yang mana?

Setuju: **QDateEdit/kalender aman** (memang dibutuhkan untuk tanggal). **lambda sus.** Selain itu, urut dari paling sus:

**Sus banget**
1. `record.setGenerated` / `model_barang.record()` / `insertRecord` / `setRecord` (baris 321–337): API yang jarang dipakai, tidak ada di materi. Materi w11 cuma `insertRow` + `submitAll`.
2. `mapper.setSubmitPolicy(ManualSubmit)` + `mapper.revert()` + `mapper.setCurrentIndex(...)` (196, 279, 294, 349–350): materi w13 cuma `toFirst/toPrevious/toNext/submit`.
3. `QRegularExpressionValidator` + `re.sub` sekaligus (148–150, 255): proteksi dobel + komentar "cadangan kalau ada teks yang lolos (misalnya hasil paste)" kelihatan kayak hasil AI. Cukup `re.sub` saja (persis w12).
4. `lambda` (210–213).

**Agak sus**
5. `REPLACE(brg.nama_barang, ' ', '')` di SQL (258): trik pencarian tanpa spasi, tidak ada di materi.
6. `kondisi = [...]`, `kondisi.insert(0, ...)`, `" AND ".join(kondisi)` (258–265): bangun query pakai list. Materi w13 langsung satu query dengan `AND`.
7. `cek_tanggal.toggled.connect(self.filter_tanggal.setEnabled)` (151): connect signal langsung ke setter widget lain; materi pakai `stateChanged` ke method sendiri (w3).
8. Flag `mode_tambah` + `perbarui_label` + label "Record x dari y": logikanya lumayan rumit dibanding materi.
9. Komentar panjang yang menjelaskan alasan (147, 253–257, 260): gaya komentar materi pendek-pendek.

**Aman / wajar**
- `QDate`, `QDateEdit` (kalender), `toLast` (pasangan alami `toFirst`; w11 juga punya tombol Last).
- `QMessageBox`: umum, dan kontrak kuliah memang menyebut "konfirmasi" dan "penanganan error".
- `.strip()`, `.clear()`, `.setFocus()`: Python/Qt dasar.

---

## 47. Ganti bagian yang sus di code.py

Sudah diganti di `code.py` (40 baris ditambah, 121 dihapus):

| Sebelum (sus) | Sesudah (pola materi) |
|---|---|
| `QRegularExpressionValidator` + `re.sub` + `REPLACE(...)` + list `kondisi` + `" AND ".join` + `setQuery(f"...")` | `QSqlQuery.prepare` + `'%' \|\| :nama_barang \|\| '%'` + `bindValue` + `exec` + `setQuery(self.query)` (w13 `tableview_querymodel_search.py`). Tanggal tidak dicentang: isi `""` sehingga cocok dengan semua tanggal. Aman dari tanda petik, dan spasi tetap bisa dipakai ("minyak goreng"). |
| `cek_tanggal.toggled.connect(filter_tanggal.setEnabled)` | `stateChanged.connect(self.ubah_cek_tanggal)` (w3) |
| `lambda: self.pindah(self.mapper.toNext)` dll. | `clicked.connect(self.mapper.toNext)` langsung (w13) |
| `mode_tambah`, `perbarui_label`, label "Record x dari y", `pindah`, `ambil_input` | dihapus |
| `record.setGenerated` / `insertRecord` / `setRecord` | Tambah: `model.insertRow(rowCount())` + `mapper.toLast()` (w11). Simpan: `mapper.submit()` + `model.submitAll()` (w13 + w11). Batal: `model.revertAll()` (w11). |
| `mapper.setSubmitPolicy`, `mapper.revert()` | dihapus |
| Header `No Nota` di `tampilkan()` | dihapus (kolomnya memang tidak ada) |

**Yang masih dipakai walaupun tidak ada di materi:**
- `QDateEdit` (kalender): disengaja.
- `QMessageBox`: untuk pesan validasi/error.
- `mapper.currentIndex()` + `mapper.setCurrentIndex(baris)` di `simpan_record`: kalau tidak dipakai, form jadi **kosong** setelah Simpan, karena `submitAll()` me-reload model dan mapper kehilangan posisi.

**Perubahan tampilan:** field **ID Barang dihapus dari form per-record**. Kalau tetap dipetakan ke mapper, ID lama ikut tersimpan saat Tambah (`UNIQUE constraint failed`). Kalau dikosongkan, muncul `datatype mismatch`. Itulah alasan kode lama memakai `setGenerated`. ID tetap dibuat otomatis oleh database.

**Sudah dites** (di salinan `toko.db`): filter nama, filter tanggal, gabungan keduanya, input dengan tanda petik, edit, tambah (ID otomatis 11), validasi kosong/bukan angka, batal tambah, batal edit, dan buat database baru dari nol.

---

## 48. Kenapa bagian `self.query.prepare(...)` tidak pakai `select()`?

**Karena `select()` hanya ada di `QSqlTableModel`, sedangkan tabel Transaksi pakai `QSqlQueryModel`.**

- `QSqlTableModel` + `setTable` + `select()` (w10–w12) cuma bisa **satu tabel**, tanpa JOIN. Kalau dipakai untuk `transaksi`, yang tampil hanya `id_barang` (angka), bukan nama barangnya. Filter nama barang juga jadi tidak bisa, karena kolom `nama_barang` ada di tabel `barang`.
- Tabel Transaksi butuh **JOIN** ke `barang` supaya nama barang tampil. Untuk JOIN materi pakai `QSqlQueryModel`. Model ini **tidak punya `select()`**; datanya dimuat lewat `setQuery(...)`.

Di kode ini, query-nya **memang dijalankan**, hanya tidak di baris `prepare`:

| Langkah | Baris | Fungsi |
|---|---|---|
| `self.query.prepare(...)` | `__init__` | menyimpan SQL dengan "lubang" `:nama_barang` dan `:tanggal` (belum jalan) |
| `self.filter_transaksi()` | akhir blok itu | memanggil fungsi filter pertama kali, supaya tabel langsung terisi |
| `bindValue(...)` | `filter_transaksi` | mengisi lubang dengan teks filter |
| `self.query.exec()` | `filter_transaksi` | **di sini query-nya jalan** |
| `self.model_transaksi.setQuery(self.query)` | `filter_transaksi` | hasil query dimasukkan ke tabel (pengganti `select()`) |

Polanya persis w13 `tableview_querymodel_search.py`: `prepare` di `__init__`, lalu `self.update_query()` dipanggil sekali, dan di dalamnya `bindValue` + `exec` + `setQuery`.

Saat pertama kali jalan kedua filter masih kosong, jadi `like '%' || '' || '%'` = `like '%%'`, yang cocok dengan semua baris. Hasilnya semua transaksi tampil.

**Kenapa tidak `setQuery("... like '" + teks + "%'")` biasa (gaya w11)?** Karena teks disambung langsung ke SQL. Kalau user mengetik tanda petik `'`, query-nya rusak (slide w12 menyebut ini SQL injection). Dengan `bindValue`, teks dikirim terpisah dari SQL, jadi aman tanpa perlu `re.sub`.

---

## 49. Validasi `if not self.model_barang.submitAll(): QMessageBox.critical(...)` ada di dokumentasi?

**Sebagian.** Hasil grep ke semua kode + PDF materi:

| Bagian | Ada di materi? |
|---|---|
| Pola `if not ...:` + `lastError().text()` | **Ada**, w13 `widget_mapper.py` baris 55–56: `if not db.open(): raise RuntimeError(f"Gagal membuka database: {db.lastError().text()}")`. Tapi dipakai untuk `db.open()`, bukan `submitAll()`. |
| Cek hasil `submitAll()` | **Tidak ada.** w11 `wk10a-main.py` cuma memanggil `self.model.submitAll()` tanpa dicek. |
| `QMessageBox.critical` | **Tidak ada** di kode materi. Kontrak kuliah cuma menyebut topik "Penanganan error" tanpa contoh kode. |
| `mapper.setCurrentIndex(baris)` | **Tidak ada** (lihat no. 47: dipakai supaya form tidak kosong setelah Simpan). |

Jadi intinya: gaya `if not ... lastError().text()` diambil dari w13, tapi penerapannya ke `submitAll()` + `QMessageBox` adalah tambahan.

**Kalau mau 100% seperti w11**, cukup:
```python
self.mapper.submit()
self.model_barang.submitAll()
self.mapper.setCurrentIndex(baris)
```
Risikonya, kalau simpan gagal, data tidak tersimpan tanpa ada pesan apa pun. Tapi validasi input sebelumnya (wajib isi, harga/stok angka) sudah mencegah hampir semua penyebab gagal.

---
