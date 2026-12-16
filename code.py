# os   : dipakai untuk os.path.exists() -> cek file database sudah ada atau belum
# sqlite3 : modul bawaan Python untuk membuat tabel + isi data awal (sebelum GUI jalan)
# sys  : dipakai untuk sys.argv (argumen ke QApplication) dan sys.exit() (keluar program)
# re   : regex, dipakai untuk membuang spasi dari input (pola w12: re.sub)
import os
import re
import sqlite3
import sys

# QDate : tipe tanggal milik Qt, dipakai untuk mengisi QDateEdit dengan tanggal hari ini
from PyQt6.QtCore import QDate

# QSqlDatabase   : koneksi database versi Qt (dipakai oleh model-model di bawah)
# QSqlQuery      : objek query SQL yang bisa di-prepare + bindValue (parameter aman)
# QSqlQueryModel : model READ-ONLY, isi tabelnya dari hasil query bebas (bisa JOIN)
# QSqlTableModel : model yang terhubung ke SATU tabel, bisa edit/tambah/simpan
from PyQt6.QtSql import QSqlDatabase, QSqlQuery, QSqlQueryModel, QSqlTableModel

# Widget-widget GUI yang dipakai di jendela
from PyQt6.QtWidgets import (
    QApplication,       # objek aplikasi Qt, wajib ada 1 sebelum membuat widget
    QCheckBox,          # kotak centang (dipakai untuk on/off filter tanggal)
    QDataWidgetMapper,  # penghubung 1 baris model -> beberapa QLineEdit (form per record)
    QDateEdit,          # input tanggal, bisa muncul kalender
    QFormLayout,        # layout 2 kolom: label di kiri, input di kanan
    QHBoxLayout,        # layout horizontal (berjajar ke samping)
    QLabel,             # teks statis
    QLineEdit,          # kotak input teks 1 baris
    QMainWindow,        # jendela utama (punya central widget)
    QMdiArea,           # area MDI: wadah banyak sub-jendela di dalam 1 jendela utama
    QMessageBox,        # kotak dialog pesan (warning / error)
    QPushButton,        # tombol
    QTableView,         # tampilan tabel, isinya diambil dari model
    QVBoxLayout,        # layout vertikal (bertumpuk ke bawah)
    QWidget,            # widget kosong, dipakai sebagai wadah layout / sub-jendela MDI
)

# basedir = os.path.dirname(os.path.abspath(__file__))
# nama file database SQLite (dibuat di folder tempat program dijalankan)
DB_PATH = "toko.db"


# ======================================================================
# BAGIAN 1 (MILESTONE 1): MEMBUAT TABEL + DATA AWAL PAKAI sqlite3
# ======================================================================
def setup_database(db):
    # cursor() = objek untuk menjalankan perintah SQL lewat koneksi sqlite3
    query = db.cursor()

    # CREATE TABLE barang
    # INTEGER PRIMARY KEY AUTOINCREMENT -> id otomatis bertambah 1, unik
    # VARCHAR(100) NOT NULL -> teks maks 100 karakter, wajib diisi
    # DEFAULT 0 -> kalau stok tidak diisi, otomatis bernilai 0
    query.execute("""CREATE TABLE barang (
        id_barang INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_barang VARCHAR(100) NOT NULL,
        harga INTEGER NOT NULL,
        satuan VARCHAR(20) NOT NULL,
        stok INTEGER NOT NULL DEFAULT 0)""")

    # INSERT banyak baris sekaligus; id_barang tidak ditulis karena AUTOINCREMENT
    query.execute("""INSERT INTO barang (nama_barang, harga, satuan, stok) VALUES
        ('Indomie', 3500, 'bungkus', 200),
        ('Teh Botol', 5000, 'botol', 100),
        ('Beras 5kg', 70000, 'karung', 40),
        ('Chitato', 11000, 'bungkus', 75),
        ('Sabun', 4500, 'pcs', 80),
        ('Roti Tawar', 15000, 'bungkus', 25),
        ('Aqua 600ml', 3000, 'botol', 150),
        ('Minyak Goreng 1L', 18000, 'botol', 60),
        ('Gula Pasir 1kg', 16000, 'kg', 50),
        ('Kopi Sachet', 1500, 'sachet', 300)""")

    # tabel penjaga (kasir). no_telp & shift boleh kosong (tidak ada NOT NULL)
    query.execute("""CREATE TABLE penjaga (
        id_penjaga INTEGER PRIMARY KEY AUTOINCREMENT,
        nama VARCHAR(100) NOT NULL,
        no_telp VARCHAR(20),
        shift VARCHAR(20))""")

    query.execute("""INSERT INTO penjaga (nama, no_telp, shift) VALUES
        ('Siti Aminah',    '081234500001', 'Pagi'),
        ('Budi Santoso',   '081234500002', 'Siang'),
        ('Rina Wulandari', '081234500003', 'Pagi'),
        ('Agus Salim',     '081234500004', 'Malam'),
        ('Dewi Lestari',   '081234500005', 'Siang')""")

    # tabel transaksi = penghubung barang dan penjaga
    # FOREIGN KEY (id_barang) REFERENCES barang(id_barang)
    #   -> id_barang di sini harus merujuk ke id_barang yang ada di tabel barang
    query.execute("""CREATE TABLE transaksi (
        id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,
        id_barang INTEGER NOT NULL,
        id_penjaga INTEGER NOT NULL,
        tanggal DATE NOT NULL,
        qty INTEGER NOT NULL,
        total_harga INTEGER NOT NULL,
        FOREIGN KEY (id_barang) REFERENCES barang(id_barang),
        FOREIGN KEY (id_penjaga) REFERENCES penjaga(id_penjaga))""")

    # tanggal ditulis 'yyyy-MM-dd' (format standar SQLite), sama dengan format filter
    query.execute("""INSERT INTO transaksi
        (id_barang, id_penjaga, tanggal, qty, total_harga) VALUES
        (1, 1, '2026-11-18', 10, 35000),
        (2, 1, '2026-11-18', 2, 10000),
        (3, 2, '2026-11-18', 1, 70000),
        (4, 2, '2026-11-19', 3, 33000),
        (7, 3, '2026-11-19', 4, 12000),
        (10, 4, '2026-11-20', 10, 15000),
        (8, 5, '2026-11-20', 2, 36000),
        (9, 5, '2026-11-20', 1, 16000)""")

    # commit() = simpan permanen semua perubahan di atas ke file toko.db
    db.commit()


# menampilkan isi ketiga tabel ke terminal (cek data sebelum GUI dibuka)
def tampilkan(db):
    query = db.cursor()

    # SELECT * = ambil semua kolom; fetchall() = ambil semua baris hasilnya (list of tuple)
    query.execute("SELECT * FROM barang")
    print("\n=== DATA BARANG ===")
    print("ID | Nama Barang | Harga | Satuan | Stok")
    print(query.fetchall())

    query.execute("SELECT * FROM penjaga")
    print("\n=== DATA PENJAGA ===")
    print("ID | Nama | No. Telp | Shift")
    print(query.fetchall())

    query.execute("SELECT * FROM transaksi")
    print("\n=== DATA TRANSAKSI ===")
    print("ID Transaksi | ID Barang | ID Penjaga | Tanggal | Qty | Total Harga")
    print(query.fetchall())


# ======================================================================
# BAGIAN 2 & 3 (MILESTONE 2-3): GUI MDI
#   - sub-jendela "Transaksi"  : tabel + filter (QSqlQueryModel)
#   - sub-jendela "Barang"     : form per record (QSqlTableModel + QDataWidgetMapper)
# ======================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        # super().__init__() = jalankan constructor QMainWindow dulu
        super().__init__()
        self.setWindowTitle("Toko Kelontong")  # judul jendela utama
        self.resize(900, 550)                  # ukuran awal jendela (lebar, tinggi)

        # --- KONEKSI DATABASE VERSI QT ---
        # addDatabase("QSQLITE") = pakai driver SQLite milik Qt
        # setDatabaseName(...)   = file database yang dibuka
        # open()                 = buka koneksinya
        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setDatabaseName(DB_PATH)
        self.db.open()

        # QMdiArea = wadah sub-jendela; nanti jadi central widget jendela utama
        self.mdi = QMdiArea()

        # ==============================================================
        # SUB-JENDELA 1: TRANSAKSI (tabel + filter)
        # ==============================================================
        # QSqlQueryModel(self) -> model read-only; "self" = parent (ikut terhapus
        # saat jendela ditutup). Isinya diisi nanti lewat setQuery().
        self.model_transaksi = QSqlQueryModel(self)
        # QTableView menampilkan data, setModel() = sambungkan tabel ke model
        self.table_transaksi = QTableView()
        self.table_transaksi.setModel(self.model_transaksi)

        # FILTER
        # checkbox untuk menyalakan / mematikan filter tanggal
        self.cek_tanggal = QCheckBox("Filter tanggal")
        self.filter_tanggal = QDateEdit()
        self.filter_tanggal.setCalendarPopup(True)          # klik panah -> muncul kalender
        self.filter_tanggal.setDisplayFormat("yyyy-MM-dd")  # tampilan sama dengan format di DB
        self.filter_tanggal.setDate(QDate.currentDate())    # isi awal = tanggal hari ini
        self.filter_tanggal.setEnabled(False)               # awalnya mati (checkbox belum dicentang)
        self.filter_nama_barang = QLineEdit()
        # teks abu-abu petunjuk yang hilang saat user mengetik
        self.filter_nama_barang.setPlaceholderText("Filter nama barang (Indomie)")

        # SIGNAL -> SLOT (event -> fungsi yang dijalankan)
        # stateChanged : checkbox dicentang / dilepas  -> ubah_cek_tanggal()
        # dateChanged  : tanggal di kalender diganti   -> filter_transaksi()
        # textChanged  : setiap huruf diketik / dihapus -> filter_transaksi() (filter langsung/live)
        self.cek_tanggal.stateChanged.connect(self.ubah_cek_tanggal)
        self.filter_tanggal.dateChanged.connect(self.filter_transaksi)
        self.filter_nama_barang.textChanged.connect(self.filter_transaksi)

        # baris atas: checkbox | kalender | kotak nama barang (berjajar horizontal)
        atas = QHBoxLayout()
        atas.addWidget(self.cek_tanggal)
        atas.addWidget(self.filter_tanggal)
        atas.addWidget(self.filter_nama_barang)

        # susun vertikal: baris filter di atas, tabel di bawahnya
        layout_transaksi = QVBoxLayout()
        layout_transaksi.addLayout(atas)      # addLayout = memasukkan layout ke layout
        layout_transaksi.addWidget(self.table_transaksi)

        # --- QUERY FILTER (pola w13: prepare + bindValue) ---
        # QSqlQuery(db=self.db) = query yang jalan di koneksi self.db
        # prepare() = siapkan SQL dengan "placeholder" :nama_barang dan :tanggal,
        #             nilainya diisi belakangan lewat bindValue() (aman dari tanda petik /
        #             SQL injection karena nilai tidak disambung langsung ke teks SQL)
        # "as trx" / "as brg" = nama alias tabel supaya penulisan kolom lebih pendek
        # JOIN ... ON trx.id_barang = brg.id_barang = gabung transaksi dengan barang
        #             supaya yang tampil nama_barang, bukan cuma angka id_barang
        # '%' || :nama_barang || '%' -> || artinya sambung teks di SQLite, jadi hasilnya
        #             '%indomie%' = cari yang MENGANDUNG teks tsb (LIKE tidak beda huruf besar/kecil)
        # kalau parameter berisi "" (kosong) -> '%%' = cocok dengan semua baris (filter mati)
        self.query = QSqlQuery(db=self.db)
        self.query.prepare(
            "select trx.id_transaksi, brg.nama_barang, trx.id_penjaga, trx.tanggal, trx.qty, trx.total_harga "
            "from transaksi as trx join barang as brg on trx.id_barang = brg.id_barang where "
            "brg.nama_barang like '%' || :nama_barang || '%' and "
            "trx.tanggal like '%' || :tanggal || '%'"
        )
        # panggil sekali di awal supaya tabel langsung terisi semua data
        self.filter_transaksi()

        # QWidget kosong jadi wadah layout, lalu dimasukkan ke MDI sebagai sub-jendela
        self.window_transaksi = QWidget()
        self.window_transaksi.setLayout(layout_transaksi)
        self.window_transaksi.setWindowTitle("Transaksi")   # judul sub-jendela
        self.mdi.addSubWindow(self.window_transaksi)        # tambahkan ke area MDI

        # ==============================================================
        # SUB-JENDELA 2: BARANG (form per record)
        # ==============================================================
        # QSqlTableModel(self, self.db) = model yang terhubung langsung ke 1 tabel
        # setTable("barang") = tabel yang dipakai
        # OnManualSubmit = perubahan TIDAK langsung masuk DB; baru tersimpan saat
        #                  submitAll() dipanggil (tombol Simpan), bisa dibatalkan revertAll()
        # select() = ambil data dari DB ke model
        self.model_barang = QSqlTableModel(self, self.db)
        self.model_barang.setTable("barang")
        self.model_barang.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model_barang.select()

        form = QFormLayout()

        # EDIT
        # kotak input untuk tiap kolom tabel barang (id_barang tidak ditampilkan)
        self.nama_barang = QLineEdit()
        self.harga = QLineEdit()
        self.satuan = QLineEdit()
        self.stok = QLineEdit()

        # addRow(label, input) = 1 baris form: label di kiri, input di kanan
        form.addRow(QLabel("Nama Barang"), self.nama_barang)
        form.addRow(QLabel("Harga"), self.harga)
        form.addRow(QLabel("Satuan"), self.satuan)
        form.addRow(QLabel("Stok"), self.stok)

        # textEdited = hanya terpicu saat user mengetik (bukan saat mapper mengisi form)
        # tiap ketikan dicek hapus_spasi() -> spasi langsung dibuang, tidak muncul
        # nama_barang tidak ikut karena nama boleh pakai spasi ("Indomie Goreng")
        self.harga.textEdited.connect(self.hapus_spasi)
        self.satuan.textEdited.connect(self.hapus_spasi)
        self.stok.textEdited.connect(self.hapus_spasi)

        # --- QDataWidgetMapper (pola w13) ---
        # menghubungkan SATU baris model ke beberapa QLineEdit sekaligus
        # addMapping(widget, nomor_kolom): kolom dihitung dari 0
        #   0 = id_barang (tidak dipetakan), 1 = nama_barang, 2 = harga, 3 = satuan, 4 = stok
        # toFirst() = tampilkan record (baris) pertama di form
        self.mapper = QDataWidgetMapper()
        self.mapper.setModel(self.model_barang)
        self.mapper.addMapping(self.nama_barang, 1)
        self.mapper.addMapping(self.harga, 2)
        self.mapper.addMapping(self.satuan, 3)
        self.mapper.addMapping(self.stok, 4)
        self.mapper.toFirst()

        # tombol navigasi
        # clicked.connect(...) langsung ke method bawaan mapper:
        # toFirst = record pertama, toPrevious = mundur 1, toNext = maju 1, toLast = record terakhir
        self.btn_awal = QPushButton("<< Awal")
        self.btn_sebelum = QPushButton("< Sebelumnya")
        self.btn_selanjutnya = QPushButton("Selanjutnya >")
        self.btn_akhir = QPushButton("Akhir >>")
        self.btn_awal.clicked.connect(self.mapper.toFirst)
        self.btn_sebelum.clicked.connect(self.mapper.toPrevious)
        self.btn_selanjutnya.clicked.connect(self.mapper.toNext)
        self.btn_akhir.clicked.connect(self.mapper.toLast)

        nav = QHBoxLayout()
        nav.addWidget(self.btn_awal)
        nav.addWidget(self.btn_sebelum)
        nav.addWidget(self.btn_selanjutnya)
        nav.addWidget(self.btn_akhir)

        # tombol
        # tiap tombol disambungkan ke method buatan sendiri (lihat di bawah)
        self.btn_tambah = QPushButton("Tambah")
        self.btn_simpan = QPushButton("Simpan")
        self.btn_batal = QPushButton("Batal")
        self.btn_tambah.clicked.connect(self.tambah_record)
        self.btn_simpan.clicked.connect(self.simpan_record)
        self.btn_batal.clicked.connect(self.batal_record)

        aksi = QHBoxLayout()
        aksi.addWidget(self.btn_tambah)
        aksi.addWidget(self.btn_simpan)
        aksi.addWidget(self.btn_batal)

        # susunan sub-jendela Barang: form, lalu tombol navigasi, lalu tombol aksi
        layout_record = QVBoxLayout()
        layout_record.addLayout(form)
        layout_record.addLayout(nav)
        layout_record.addLayout(aksi)

        self.record_barang = QWidget()
        self.record_barang.setLayout(layout_record)
        self.record_barang.setWindowTitle("Barang (Per Record)")
        self.mdi.addSubWindow(self.record_barang)

        # setCentralWidget = area MDI jadi isi utama QMainWindow
        self.setCentralWidget(self.mdi)
        self.show()  # tampilkan jendela

    # buang semua spasi dari QLineEdit yang sedang diketik
    # sender() = widget yang mengirim signal (harga / satuan / stok)
    # re.sub(r"\s", "", teks) = ganti semua karakter spasi (\s) dengan "" (dihapus)
    def hapus_spasi(self, teks):
        kotak = self.sender()
        bersih = re.sub(r"\s", "", teks)
        if bersih != teks:
            posisi = kotak.cursorPosition() - (len(teks) - len(bersih))
            kotak.setText(bersih)
            kotak.setCursorPosition(posisi)  # kursor tetap di tempat, tidak loncat ke akhir

    # dipanggil saat checkbox dicentang / dilepas
    # s = nilai state dari signal stateChanged (tidak dipakai, tapi wajib diterima)
    def ubah_cek_tanggal(self, s):
        # isChecked() True -> kalender aktif, False -> kalender mati (abu-abu)
        self.filter_tanggal.setEnabled(self.cek_tanggal.isChecked())
        self.filter_transaksi()  # jalankan ulang filter supaya tabel ikut berubah

    # menjalankan ulang query dengan nilai filter terbaru
    def filter_transaksi(self):
        # default "" -> '%%' di SQL = semua tanggal (filter tanggal mati)
        tanggal = ""
        if self.cek_tanggal.isChecked():
            # date() ambil QDate dari kalender, toString() ubah jadi teks "2026-11-18"
            tanggal = self.filter_tanggal.date().toString("yyyy-MM-dd")

        # bindValue(":placeholder", nilai) = isi placeholder yang ada di prepare()
        # validasi (pola w12): re.sub(r"[\W_]+", "", ...) buang semua yang BUKAN huruf/angka
        # \W = karakter selain huruf, angka, dan _ ; ditambah _ supaya underscore ikut dibuang
        # jadi simbol seperti ' % _ - . dan spasi tidak ikut terbaca oleh query
        nama_barang = re.sub(r"[\W_]+", "", self.filter_nama_barang.text())
        self.query.bindValue(":nama_barang", nama_barang)
        self.query.bindValue(":tanggal", tanggal)
        self.query.exec()                          # jalankan query
        self.model_transaksi.setQuery(self.query)  # hasil query jadi isi tabel

    # tombol Tambah: siapkan baris kosong baru di form
    def tambah_record(self):
        # revertAll() = buang perubahan yang belum disimpan (misal Tambah ditekan 2x)
        self.model_barang.revertAll()
        # insertRow(posisi) = sisipkan baris kosong; rowCount() = jumlah baris -> paling bawah
        self.model_barang.insertRow(self.model_barang.rowCount())
        self.mapper.toLast()        # pindah form ke baris kosong yang baru dibuat
        self.nama_barang.setFocus() # kursor langsung di kotak Nama Barang

    # tombol Batal: batalkan semua perubahan yang belum di-submit
    def batal_record(self):
        self.model_barang.revertAll()  # kembalikan model seperti isi DB
        self.mapper.toFirst()          # form kembali ke record pertama

    # tombol Simpan: validasi input lalu simpan ke database
    def simpan_record(self):
        # validasi 1: nama barang dan satuan tidak boleh kosong
        if self.nama_barang.text() == "" or self.satuan.text() == "":
            # QMessageBox.warning(parent, judul, isi) = dialog peringatan
            QMessageBox.warning(
                self, "Data tidak valid", "Nama barang dan satuan wajib diisi."
            )
            return  # berhenti, tidak lanjut menyimpan
        # validasi 2: harga dan stok harus angka
        # int("abc") akan error ValueError -> ditangkap oleh except
        try:
            int(self.harga.text())
            int(self.stok.text())
        except ValueError:
            QMessageBox.warning(
                self, "Data tidak valid", "Harga dan stok harus berupa angka."
            )
            return

        # ingat posisi record sekarang (submitAll() me-refresh model, posisi bisa hilang)
        baris = self.mapper.currentIndex()
        # mapper.submit() = salin isi QLineEdit ke model (belum ke DB)
        self.mapper.submit()
        # submitAll() = tulis semua perubahan model ke DB; return False kalau gagal
        if not self.model_barang.submitAll():
            # lastError().text() = pesan error dari database
            QMessageBox.critical(
                self, "Gagal menyimpan", self.model_barang.lastError().text()
            )
        # kembalikan form ke record yang tadi sedang diedit
        self.mapper.setCurrentIndex(baris)


# __name__ == "__main__" -> blok ini hanya jalan kalau file dijalankan langsung
# (python code.py), tidak jalan kalau file ini di-import file lain
if __name__ == "__main__":
    # cek file toko.db sudah ada atau belum (True kalau BELUM ada)
    db_is_new = not os.path.exists(DB_PATH)

    # sqlite3.connect() otomatis membuat file toko.db kalau belum ada
    connection = sqlite3.connect(DB_PATH)

    # buat tabel + isi data hanya sekali (saat database baru);
    # kalau dijalankan lagi tidak error "table already exists"
    if db_is_new:
        setup_database(connection)

    tampilkan(connection)  # print isi tabel ke terminal
    connection.close()     # tutup koneksi sqlite3, selanjutnya pakai QSqlDatabase

    # sys.argv = argumen command line, wajib diberikan ke QApplication
    app = QApplication(sys.argv)
    window = MainWindow()

    # app.exec() = jalankan event loop (program menunggu klik/ketikan sampai ditutup)
    # sys.exit(...) = keluar dengan kode status dari event loop
    sys.exit(app.exec())
