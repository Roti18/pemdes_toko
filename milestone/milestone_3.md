# Penjelasan `milestone/milestone_3.py` per baris

Format: **nomor baris** `kode`: penjelasan. Baris kosong tidak ditulis.

---

## Import

- **1** `import os`: mengimpor modul `os` untuk urusan file. Nanti dipakai untuk mengecek apakah `toko.db` sudah ada.
- **2** `import re`: mengimpor modul regex (pola teks). Nanti dipakai untuk membersihkan input filter.
- **3** `import sqlite3`: mengimpor driver SQLite bawaan Python, dipakai untuk membuat tabel dan mengisi data awal.
- **4** `import sys`: mengimpor modul `sys`, dipakai untuk `sys.argv` dan `sys.exit()`.
- **6** `from PyQt6.QtCore import QDate`: mengimpor `QDate`, tipe tanggal milik Qt.
- **7** `from PyQt6.QtSql import QSqlDatabase, QSqlQuery, QSqlQueryModel, QSqlTableModel`: mengimpor kelas database Qt: koneksi, query, model hasil query (hanya baca), dan model tabel (bisa diedit).
- **8** `from PyQt6.QtWidgets import (`: mulai mengimpor komponen GUI. Daftarnya ditulis per baris di dalam kurung.
- **9** `QApplication,`: objek aplikasi Qt. Wajib ada di setiap program Qt.
- **10** `QCheckBox,`: kotak centang.
- **11** `QDataWidgetMapper,`: penghubung antara satu baris data di model dan widget input.
- **12** `QDateEdit,`: input tanggal.
- **13** `QFormLayout,`: layout form, label di kiri dan input di kanan.
- **14** `QHBoxLayout,`: layout yang menyusun widget secara horizontal (mendatar).
- **15** `QLabel,`: teks label.
- **16** `QLineEdit,`: input teks satu baris.
- **17** `QMainWindow,`: jendela utama.
- **18** `QMdiArea,`: area MDI, wadah untuk beberapa sub-jendela di dalam satu jendela.
- **19** `QMessageBox,`: kotak pesan (peringatan atau error).
- **20** `QPushButton,`: tombol.
- **21** `QTableView,`: widget tabel.
- **22** `QVBoxLayout,`: layout yang menyusun widget secara vertikal (menurun).
- **23** `QWidget,`: widget dasar, dipakai sebagai wadah.
- **24** `)`: penutup daftar import.

## Konstanta

- **26** `# basedir = os.path.dirname(os.path.abspath(__file__))`: baris komentar, jadi tidak dijalankan. Kalau diaktifkan, isinya folder tempat file `.py` ini berada.
- **27** `DB_PATH = "toko.db"`: nama file database. Path-nya relatif, jadi file dibuat di folder tempat program dijalankan.

## Fungsi `setup_database`

- **30** `def setup_database(db):`: membuat fungsi yang menerima koneksi `sqlite3` lewat parameter `db`.
- **31** `query = db.cursor()`: membuat cursor, yaitu objek untuk menjalankan perintah SQL.
- **33** `query.execute("""CREATE TABLE barang (`: mulai membuat tabel `barang`. Tanda `"""` dipakai supaya string SQL bisa ditulis lebih dari satu baris.
- **34** `id_barang INTEGER PRIMARY KEY AUTOINCREMENT,`: kolom ID berupa angka, menjadi kunci utama, dan nilainya bertambah otomatis.
- **35** `nama_barang VARCHAR(100) NOT NULL,`: kolom nama barang, teks maksimal 100 karakter, wajib diisi.
- **36** `harga INTEGER NOT NULL,`: kolom harga berupa angka, wajib diisi.
- **37** `satuan VARCHAR(20) NOT NULL,`: kolom satuan (bungkus, botol, dan sebagainya), wajib diisi.
- **38** `stok INTEGER NOT NULL DEFAULT 0)""")`: kolom stok berupa angka. Kalau tidak diisi, nilainya 0. Baris ini juga menutup perintah SQL.
- **40** `query.execute("""INSERT INTO barang (nama_barang, harga, satuan, stok) VALUES`: mulai mengisi data ke tabel `barang`. Kolom `id_barang` tidak ditulis karena terisi otomatis.
- **41** `('Indomie', 3500, 'bungkus', 200),`: data barang ke-1: nama, harga, satuan, stok.
- **42** `('Teh Botol', 5000, 'botol', 100),`: data barang ke-2.
- **43** `('Beras 5kg', 70000, 'karung', 40),`: data barang ke-3.
- **44** `('Chitato', 11000, 'bungkus', 75),`: data barang ke-4.
- **45** `('Sabun', 4500, 'pcs', 80),`: data barang ke-5.
- **46** `('Roti Tawar', 15000, 'bungkus', 25),`: data barang ke-6.
- **47** `('Aqua 600ml', 3000, 'botol', 150),`: data barang ke-7.
- **48** `('Minyak Goreng 1L', 18000, 'botol', 60),`: data barang ke-8.
- **49** `('Gula Pasir 1kg', 16000, 'kg', 50),`: data barang ke-9.
- **50** `('Kopi Sachet', 1500, 'sachet', 300)""")`: data barang ke-10. Baris ini juga menutup perintah INSERT.
- **52** `query.execute("""CREATE TABLE penjaga (`: mulai membuat tabel `penjaga`.
- **53** `id_penjaga INTEGER PRIMARY KEY AUTOINCREMENT,`: ID penjaga, bertambah otomatis.
- **54** `nama VARCHAR(100) NOT NULL,`: nama penjaga, wajib diisi.
- **55** `no_telp VARCHAR(20),`: nomor telepon. Tidak ada `NOT NULL`, jadi boleh kosong.
- **56** `shift VARCHAR(20))""")`: shift kerja, boleh kosong. Baris ini juga menutup perintah SQL.
- **58** `query.execute("""INSERT INTO penjaga (nama, no_telp, shift) VALUES`: mulai mengisi data penjaga.
- **59** `('Siti Aminah', '081234500001', 'Pagi'),`: penjaga ke-1.
- **60** `('Budi Santoso', '081234500002', 'Siang'),`: penjaga ke-2.
- **61** `('Rina Wulandari', '081234500003', 'Pagi'),`: penjaga ke-3.
- **62** `('Agus Salim', '081234500004', 'Malam'),`: penjaga ke-4.
- **63** `('Dewi Lestari', '081234500005', 'Siang')""")`: penjaga ke-5. Baris ini juga menutup INSERT.
- **65** `query.execute("""CREATE TABLE transaksi (`: mulai membuat tabel `transaksi`.
- **66** `id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,`: ID transaksi, bertambah otomatis.
- **67** `id_barang INTEGER NOT NULL,`: ID barang yang dibeli, wajib diisi.
- **68** `id_penjaga INTEGER NOT NULL,`: ID penjaga yang melayani, wajib diisi.
- **69** `tanggal DATE NOT NULL,`: tanggal transaksi.
- **70** `qty INTEGER NOT NULL,`: jumlah barang yang dibeli.
- **71** `total_harga INTEGER NOT NULL,`: total bayar.
- **72** `FOREIGN KEY (id_barang) REFERENCES barang(id_barang),`: foreign key. `id_barang` harus merujuk ke ID yang ada di tabel `barang`.
- **73** `FOREIGN KEY (id_penjaga) REFERENCES penjaga(id_penjaga))""")`: foreign key ke tabel `penjaga`. Baris ini juga menutup perintah SQL.
- **75** `query.execute("""INSERT INTO transaksi`: mulai mengisi data transaksi.
- **76** `(id_barang, id_penjaga, tanggal, qty, total_harga) VALUES`: daftar kolom yang diisi.
- **77** `(1, 1, '2026-11-18', 10, 35000),`: Indomie, penjaga Siti, 10 bungkus × 3500 = 35000.
- **78** `(2, 1, '2026-11-18', 2, 10000),`: Teh Botol, penjaga Siti, 2 × 5000.
- **79** `(3, 2, '2026-11-18', 1, 70000),`: Beras 5kg, penjaga Budi, 1 × 70000.
- **80** `(4, 2, '2026-11-19', 3, 33000),`: Chitato, penjaga Budi, 3 × 11000.
- **81** `(7, 3, '2026-11-19', 4, 12000),`: Aqua, penjaga Rina, 4 × 3000.
- **82** `(10, 4, '2026-11-20', 10, 15000),`: Kopi Sachet, penjaga Agus, 10 × 1500.
- **83** `(8, 5, '2026-11-20', 2, 36000),`: Minyak Goreng, penjaga Dewi, 2 × 18000.
- **84** `(9, 5, '2026-11-20', 1, 16000)""")`: Gula Pasir, penjaga Dewi, 1 × 16000. Baris ini juga menutup INSERT.
- **86** `db.commit()`: menyimpan semua perubahan ke file database secara permanen.

## Fungsi `tampilkan`

- **89** `def tampilkan(db):`: fungsi untuk mencetak isi semua tabel ke terminal.
- **90** `query = db.cursor()`: membuat cursor.
- **92** `query.execute("SELECT * FROM barang")`: mengambil semua kolom dan baris dari tabel `barang`.
- **93** `print("\n=== DATA BARANG ===")`: mencetak judul. `\n` artinya baris baru.
- **94** `print("ID | Nama Barang | Harga | Satuan | Stok")`: mencetak header kolom.
- **95** `print(query.fetchall())`: mengambil semua hasil query sebagai list of tuple, lalu mencetaknya.
- **97** `query.execute("SELECT * FROM penjaga")`: mengambil semua data penjaga.
- **98** `print("\n=== DATA PENJAGA ===")`: judul.
- **99** `print("ID | Nama | No. Telp | Shift")`: header kolom.
- **100** `print(query.fetchall())`: mencetak hasilnya.
- **102** `query.execute("SELECT * FROM transaksi")`: mengambil semua data transaksi.
- **103** `print("\n=== DATA TRANSAKSI ===")`: judul.
- **104** `print("ID Transaksi | ID Barang | ID Penjaga | Tanggal | Qty | Total Harga")`: header kolom.
- **105** `print(query.fetchall())`: mencetak hasilnya.

## Kelas `MainWindow`

- **108** `class MainWindow(QMainWindow):`: membuat kelas jendela utama, turunan dari `QMainWindow`.
- **109** `def __init__(self):`: konstruktor, dijalankan saat objek `MainWindow()` dibuat.
- **110** `super().__init__()`: menjalankan konstruktor kelas induk (`QMainWindow`).
- **111** `self.setWindowTitle("Toko Kelontong")`: judul jendela.
- **112** `self.resize(900, 550)`: ukuran jendela, lebar 900 dan tinggi 550 piksel.
- **114** `self.db = QSqlDatabase.addDatabase("QSQLITE")`: membuat koneksi database Qt dengan driver SQLite.
- **115** `self.db.setDatabaseName(DB_PATH)`: menentukan file database yang dipakai (`toko.db`).
- **116** `self.db.open()`: membuka koneksi.
- **118** `self.mdi = QMdiArea()`: membuat area MDI untuk menampung sub-jendela.
- **120** `self.model_transaksi = QSqlQueryModel(self)`: model untuk menampung hasil query transaksi. Sifatnya hanya baca.
- **121** `self.table_transaksi = QTableView()`: widget tabel untuk menampilkan transaksi.
- **122** `self.table_transaksi.setModel(self.model_transaksi)`: menghubungkan tabel ke model, jadi isi model tampil di tabel.
- **124** `# FILTER`: komentar penanda bagian filter.
- **125** `self.cek_tanggal = QCheckBox("Filter tanggal")`: checkbox untuk menyalakan atau mematikan filter tanggal.
- **126** `self.filter_tanggal = QDateEdit()`: input tanggal untuk filter.
- **127** `self.filter_tanggal.setCalendarPopup(True)`: saat diklik, muncul kalender.
- **128** `self.filter_tanggal.setDisplayFormat("yyyy-MM-dd")`: format tanggal, disamakan dengan format di database.
- **129** `self.filter_tanggal.setDate(QDate.currentDate())`: nilai awalnya tanggal hari ini.
- **130** `self.filter_tanggal.setEnabled(False)`: input tanggal dimatikan dulu, baru aktif saat checkbox dicentang.
- **131** `self.filter_nama_barang = QLineEdit()`: input teks untuk filter nama barang.
- **132** `self.filter_nama_barang.setPlaceholderText("Filter nama barang (Indomie)")`: teks abu-abu yang tampil saat input masih kosong.
- **133** `self.cek_tanggal.stateChanged.connect(self.ubah_cek_tanggal)`: saat checkbox dicentang atau dilepas, method `ubah_cek_tanggal` dipanggil.
- **134** `self.filter_tanggal.dateChanged.connect(self.filter_transaksi)`: saat tanggal diganti, method `filter_transaksi` dipanggil.
- **135** `self.filter_nama_barang.textChanged.connect(self.filter_transaksi)`: setiap kali teks berubah, method `filter_transaksi` dipanggil. Jadi filternya live.
- **137** `atas = QHBoxLayout()`: layout horizontal untuk baris filter.
- **138** `atas.addWidget(self.cek_tanggal)`: menaruh checkbox di layout.
- **139** `atas.addWidget(self.filter_tanggal)`: menaruh input tanggal di sebelah kanannya.
- **140** `atas.addWidget(self.filter_nama_barang)`: menaruh input nama di sebelah kanannya lagi.
- **142** `layout_transaksi = QVBoxLayout()`: layout vertikal untuk sub-jendela transaksi.
- **143** `layout_transaksi.addLayout(atas)`: baris filter ditaruh di atas.
- **144** `layout_transaksi.addWidget(self.table_transaksi)`: tabel ditaruh di bawahnya.
- **146** `self.query = QSqlQuery(db=self.db)`: membuat objek query yang memakai koneksi `self.db`.
- **147** `self.query.prepare(`: menyiapkan query yang memakai parameter. Query-nya belum dijalankan.
- **148** `"select trx.id_transaksi, brg.nama_barang, trx.id_penjaga, trx.tanggal, trx.qty, trx.total_harga "`: kolom yang diambil. `trx` dan `brg` adalah alias tabel. Yang tampil nama barang, bukan ID barang.
- **149** `"from transaksi as trx join barang as brg on trx.id_barang = brg.id_barang where "`: menggabungkan (JOIN) tabel transaksi dengan barang berdasarkan `id_barang` yang sama.
- **150** `"brg.nama_barang like '%' || :nama_barang || '%' and "`: syarat nama barang mengandung teks filter. `||` adalah operator gabung string di SQLite, jadi hasilnya `%teks%`. `:nama_barang` adalah parameter yang diisi nanti.
- **151** `"trx.tanggal like '%' || :tanggal || '%'"`: syarat tanggal. Kalau `:tanggal` kosong, hasilnya `%%`, yang cocok dengan semua tanggal.
- **152** `)`: penutup `prepare`.
- **153** `self.filter_transaksi()`: `prepare` di atas hanya menyiapkan query tanpa menjalankannya. Biasanya `filter_transaksi` baru dipanggil kalau user mengetik, mengganti tanggal, atau mencentang checkbox. Baris ini memanggilnya sekali secara manual saat aplikasi dibuka. Karena filter masih kosong, kondisinya menjadi `like '%%'` yang cocok dengan semua data, jadi semua transaksi langsung tampil. Tanpa baris ini, tabel kosong sampai user melakukan sesuatu.
- **155** `self.window_transaksi = QWidget()`: membuat widget kosong sebagai wadah sub-jendela.
- **156** `self.window_transaksi.setLayout(layout_transaksi)`: memasang layout transaksi ke wadah itu.
- **157** `self.window_transaksi.setWindowTitle("Transaksi")`: judul sub-jendela.
- **158** `self.mdi.addSubWindow(self.window_transaksi)`: memasukkan wadah ke area MDI sebagai sub-jendela.
- **160** `self.model_barang = QSqlTableModel(self, self.db)`: model yang terhubung langsung ke satu tabel dan bisa diedit.
- **161** `self.model_barang.setTable("barang")`: tabel yang dipakai adalah `barang`.
- **162** `self.model_barang.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)`: perubahan tidak langsung disimpan ke database, tapi menunggu `submitAll()` dipanggil.
- **163** `self.model_barang.select()`: mengambil data dari database ke model.
- **165** `form = QFormLayout()`: layout form untuk input barang.
- **167** `# EDIT`: komentar penanda bagian input edit.
- **168** `self.nama_barang = QLineEdit()`: input nama barang.
- **169** `self.harga = QLineEdit()`: input harga.
- **170** `self.satuan = QLineEdit()`: input satuan.
- **171** `self.stok = QLineEdit()`: input stok.
- **173** `form.addRow(QLabel("Nama Barang"), self.nama_barang)`: menambah satu baris form, label "Nama Barang" dengan inputnya.
- **174** `form.addRow(QLabel("Harga"), self.harga)`: baris form untuk harga.
- **175** `form.addRow(QLabel("Satuan"), self.satuan)`: baris form untuk satuan.
- **176** `form.addRow(QLabel("Stok"), self.stok)`: baris form untuk stok.
- **178** `self.mapper = QDataWidgetMapper()`: membuat mapper untuk menghubungkan input dengan satu baris di model.
- **179** `self.mapper.setModel(self.model_barang)`: mapper memakai data dari `model_barang`.
- **180** `self.mapper.addMapping(self.nama_barang, 1)`: input nama dihubungkan ke kolom 1 (`nama_barang`).
- **181** `self.mapper.addMapping(self.harga, 2)`: input harga ke kolom 2 (`harga`).
- **182** `self.mapper.addMapping(self.satuan, 3)`: input satuan ke kolom 3 (`satuan`).
- **183** `self.mapper.addMapping(self.stok, 4)`: input stok ke kolom 4 (`stok`). Kolom 0 (`id_barang`) sengaja tidak dihubungkan.
- **184** `self.mapper.toFirst()`: menampilkan record pertama di input.
- **186** `# tombol navigasi`: komentar.
- **187** `self.btn_awal = QPushButton("<< Awal")`: tombol ke record pertama.
- **188** `self.btn_sebelum = QPushButton("< Sebelumnya")`: tombol ke record sebelumnya.
- **189** `self.btn_selanjutnya = QPushButton("Selanjutnya >")`: tombol ke record berikutnya.
- **190** `self.btn_akhir = QPushButton("Akhir >>")`: tombol ke record terakhir.
- **191** `self.btn_awal.clicked.connect(self.mapper.toFirst)`: saat diklik, mapper pindah ke record pertama.
- **192** `self.btn_sebelum.clicked.connect(self.mapper.toPrevious)`: saat diklik, mapper mundur satu record.
- **193** `self.btn_selanjutnya.clicked.connect(self.mapper.toNext)`: saat diklik, mapper maju satu record.
- **194** `self.btn_akhir.clicked.connect(self.mapper.toLast)`: saat diklik, mapper pindah ke record terakhir.
- **196** `nav = QHBoxLayout()`: layout horizontal untuk tombol navigasi.
- **197** `nav.addWidget(self.btn_awal)`: menaruh tombol Awal.
- **198** `nav.addWidget(self.btn_sebelum)`: menaruh tombol Sebelumnya.
- **199** `nav.addWidget(self.btn_selanjutnya)`: menaruh tombol Selanjutnya.
- **200** `nav.addWidget(self.btn_akhir)`: menaruh tombol Akhir.
- **202** `# tombol`: komentar.
- **203** `self.btn_tambah = QPushButton("Tambah")`: tombol tambah data.
- **204** `self.btn_simpan = QPushButton("Simpan")`: tombol simpan.
- **205** `self.btn_batal = QPushButton("Batal")`: tombol batal.
- **206** `self.btn_tambah.clicked.connect(self.tambah_record)`: saat diklik, `tambah_record` dipanggil.
- **207** `self.btn_simpan.clicked.connect(self.simpan_record)`: saat diklik, `simpan_record` dipanggil.
- **208** `self.btn_batal.clicked.connect(self.batal_record)`: saat diklik, `batal_record` dipanggil.
- **210** `aksi = QHBoxLayout()`: layout horizontal untuk tombol aksi.
- **211** `aksi.addWidget(self.btn_tambah)`: menaruh tombol Tambah.
- **212** `aksi.addWidget(self.btn_simpan)`: menaruh tombol Simpan.
- **213** `aksi.addWidget(self.btn_batal)`: menaruh tombol Batal.
- **215** `layout_record = QVBoxLayout()`: layout vertikal untuk sub-jendela barang.
- **216** `layout_record.addLayout(form)`: form di paling atas.
- **217** `layout_record.addLayout(nav)`: tombol navigasi di bawah form.
- **218** `layout_record.addLayout(aksi)`: tombol aksi di paling bawah.
- **220** `self.record_barang = QWidget()`: widget wadah sub-jendela barang.
- **221** `self.record_barang.setLayout(layout_record)`: memasang layout ke wadah.
- **222** `self.record_barang.setWindowTitle("Barang (Per Record)")`: judul sub-jendela.
- **223** `self.mdi.addSubWindow(self.record_barang)`: memasukkannya ke area MDI.
- **225** `self.setCentralWidget(self.mdi)`: area MDI menjadi isi utama jendela.
- **226** `self.show()`: menampilkan jendela.

## Method `ubah_cek_tanggal`

- **228** `def ubah_cek_tanggal(self, s):`: dipanggil saat checkbox berubah. `s` adalah nilai state dari signal, tapi tidak dipakai.
- **229** `self.filter_tanggal.setEnabled(self.cek_tanggal.isChecked())`: input tanggal aktif kalau checkbox dicentang, mati kalau tidak.
- **230** `self.filter_transaksi()`: filter dijalankan ulang.

## Method `filter_transaksi`

- **232** `def filter_transaksi(self):`: menjalankan query transaksi dengan nilai filter saat ini.
- **233** `tanggal = ""`: nilai awal tanggal kosong, artinya tidak memfilter tanggal.
- **234** `if self.cek_tanggal.isChecked():`: kalau checkbox dicentang...
- **235** `tanggal = self.filter_tanggal.date().toString("yyyy-MM-dd")`: ...tanggal diambil dari input lalu diubah ke teks, misalnya `"2026-11-18"`.
- **237** `nama_barang = re.sub(r"[\W_]+", "", self.filter_nama_barang.text())`: mengambil teks filter, lalu menghapus semua karakter selain huruf dan angka. Spasi dan `_` juga ikut terhapus.
- **238** `self.query.bindValue(":nama_barang", nama_barang)`: mengisi parameter `:nama_barang` di query. Cara ini aman dari SQL injection.
- **239** `self.query.bindValue(":tanggal", tanggal)`: mengisi parameter `:tanggal`.
- **240** `self.query.exec()`: menjalankan query.
- **241** `self.model_transaksi.setQuery(self.query)`: hasil query dimasukkan ke model, dan tabel otomatis ikut diperbarui.

## Method `tambah_record`

- **243** `def tambah_record(self):`: dipanggil saat tombol Tambah diklik.
- **244** `self.model_barang.revertAll()`: membatalkan perubahan yang belum disimpan, supaya tidak ada sisa baris baru sebelumnya.
- **245** `self.model_barang.insertRow(self.model_barang.rowCount())`: menambah baris kosong di paling bawah model. Baris ini belum masuk database.
- **246** `self.mapper.toLast()`: mapper pindah ke baris baru tersebut.
- **247** `self.nama_barang.clear()`: mengosongkan input nama.
- **248** `self.harga.clear()`: mengosongkan input harga.
- **249** `self.satuan.clear()`: mengosongkan input satuan.
- **250** `self.stok.clear()`: mengosongkan input stok.
- **251** `self.nama_barang.setFocus()`: kursor langsung berada di input nama.

## Method `batal_record`

- **253** `def batal_record(self):`: dipanggil saat tombol Batal diklik.
- **254** `self.model_barang.revertAll()`: membuang semua perubahan yang belum disimpan.
- **255** `self.mapper.toFirst()`: kembali ke record pertama.

## Method `simpan_record`

- **257** `def simpan_record(self):`: dipanggil saat tombol Simpan diklik.
- **258** `if (`: mulai pengecekan field kosong.
- **259** `self.nama_barang.text() == ""`: apakah nama kosong?
- **260** `or self.satuan.text() == ""`: atau satuan kosong?
- **261** `or self.harga.text() == ""`: atau harga kosong?
- **262** `or self.stok.text() == ""`: atau stok kosong?
- **263** `):`: penutup kondisi.
- **264** `QMessageBox.warning(self, "Data tidak valid", "Semua field wajib diisi.")`: kalau ada yang kosong, muncul kotak peringatan.
- **265** `return`: keluar dari fungsi, data tidak disimpan.
- **266** `try:`: mulai blok percobaan.
- **267** `int(self.harga.text())`: mencoba mengubah harga ke angka.
- **268** `int(self.stok.text())`: mencoba mengubah stok ke angka.
- **269** `except ValueError:`: kalau gagal (isinya bukan angka)...
- **270** `QMessageBox.warning(`: ...muncul kotak peringatan.
- **271** `self, "Data tidak valid", "Harga dan stok harus berupa angka."`: parameternya: jendela induk, judul, dan isi pesan.
- **272** `)`: penutup `warning`.
- **273** `return`: keluar dari fungsi.
- **275** `baris = self.mapper.currentIndex()`: menyimpan nomor baris yang sedang ditampilkan.
- **276** `self.mapper.submit()`: memindahkan isi input ke model.
- **277** `if not self.model_barang.submitAll():`: menulis perubahan dari model ke database. Kalau gagal, hasilnya `False`.
- **278** `QMessageBox.critical(`: menampilkan kotak error.
- **279** `self, "Gagal menyimpan", self.model_barang.lastError().text()`: isi pesannya adalah teks error terakhir dari database.
- **280** `)`: penutup `critical`.
- **281** `self.mapper.setCurrentIndex(baris)`: mapper dikembalikan ke baris tadi, karena setelah `submitAll` posisinya bisa ter-reset.

## Program utama

- **284** `if __name__ == "__main__":`: blok ini hanya jalan kalau file dijalankan langsung, bukan saat di-import.
- **285** `db_is_new = not os.path.exists(DB_PATH)`: bernilai `True` kalau file `toko.db` belum ada.
- **287** `connection = sqlite3.connect(DB_PATH)`: membuka koneksi `sqlite3`. Kalau file belum ada, file otomatis dibuat.
- **289** `if db_is_new:`: kalau database masih baru...
- **290** `setup_database(connection)`: ...buat tabel dan isi data awal. Pengecekan ini mencegah error "table already exists" saat program dijalankan kedua kalinya.
- **292** `tampilkan(connection)`: mencetak isi tabel ke terminal.
- **293** `connection.close()`: menutup koneksi `sqlite3`. Setelah ini GUI memakai koneksi Qt sendiri.
- **295** `app = QApplication(sys.argv)`: membuat objek aplikasi Qt. Wajib dibuat sebelum widget apa pun.
- **296** `window = MainWindow()`: membuat jendela utama. Jendela langsung tampil karena konstruktornya memanggil `show()`.
- **298** `sys.exit(app.exec())`: menjalankan event loop (aplikasi menunggu klik dan ketikan) sampai jendela ditutup, lalu keluar dari program.

---

## Catatan: bug di baris 237

Regex `[\W_]+` juga menghapus spasi. Kalau diketik "Teh Botol", yang dicari jadi "TehBotol", padahal di database tertulis "Teh Botol", jadi tidak ada yang cocok. Hal yang sama terjadi pada "Beras 5kg". Perbaikannya, ganti regex menjadi `r"[^\w ]+"` supaya spasi tidak ikut dihapus.
