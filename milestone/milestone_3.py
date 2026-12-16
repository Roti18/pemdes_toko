import os
import re
import sqlite3
import sys

from PyQt6.QtCore import QDate
from PyQt6.QtSql import QSqlDatabase, QSqlQuery, QSqlQueryModel, QSqlTableModel
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDataWidgetMapper,
    QDateEdit,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMdiArea,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)

# basedir = os.path.dirname(os.path.abspath(__file__))
DB_PATH = "toko.db"


def setup_database(db):
    query = db.cursor()

    query.execute("""CREATE TABLE barang (
        id_barang INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_barang VARCHAR(100) NOT NULL,
        harga INTEGER NOT NULL,
        satuan VARCHAR(20) NOT NULL,
        stok INTEGER NOT NULL DEFAULT 0)""")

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

    query.execute("""CREATE TABLE transaksi (
        id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,
        id_barang INTEGER NOT NULL,
        id_penjaga INTEGER NOT NULL,
        tanggal DATE NOT NULL,
        qty INTEGER NOT NULL,
        total_harga INTEGER NOT NULL,
        FOREIGN KEY (id_barang) REFERENCES barang(id_barang),
        FOREIGN KEY (id_penjaga) REFERENCES penjaga(id_penjaga))""")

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

    db.commit()


def tampilkan(db):
    query = db.cursor()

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


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Toko Kelontong")
        self.resize(900, 550)

        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setDatabaseName(DB_PATH)
        self.db.open()

        self.mdi = QMdiArea()

        self.model_transaksi = QSqlQueryModel(self)
        self.table_transaksi = QTableView()
        self.table_transaksi.setModel(self.model_transaksi)

        # FILTER
        self.cek_tanggal = QCheckBox("Filter tanggal")
        self.filter_tanggal = QDateEdit()
        self.filter_tanggal.setCalendarPopup(True)
        self.filter_tanggal.setDisplayFormat("yyyy-MM-dd")
        self.filter_tanggal.setDate(QDate.currentDate())
        self.filter_tanggal.setEnabled(False)
        self.filter_nama_barang = QLineEdit()
        self.filter_nama_barang.setPlaceholderText("Filter nama barang (Indomie)")
        self.cek_tanggal.stateChanged.connect(self.ubah_cek_tanggal)
        self.filter_tanggal.dateChanged.connect(self.filter_transaksi)
        self.filter_nama_barang.textChanged.connect(self.filter_transaksi)

        atas = QHBoxLayout()
        atas.addWidget(self.cek_tanggal)
        atas.addWidget(self.filter_tanggal)
        atas.addWidget(self.filter_nama_barang)

        layout_transaksi = QVBoxLayout()
        layout_transaksi.addLayout(atas)
        layout_transaksi.addWidget(self.table_transaksi)

        self.query = QSqlQuery(db=self.db)
        self.query.prepare(
            "select trx.id_transaksi, brg.nama_barang, trx.id_penjaga, trx.tanggal, trx.qty, trx.total_harga "
            "from transaksi as trx join barang as brg on trx.id_barang = brg.id_barang where "
            "brg.nama_barang like '%' || :nama_barang || '%' and "
            "trx.tanggal like '%' || :tanggal || '%'"
        )
        self.filter_transaksi()

        self.window_transaksi = QWidget()
        self.window_transaksi.setLayout(layout_transaksi)
        self.window_transaksi.setWindowTitle("Transaksi")
        self.mdi.addSubWindow(self.window_transaksi)

        self.model_barang = QSqlTableModel(self, self.db)
        self.model_barang.setTable("barang")
        self.model_barang.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model_barang.select()

        form = QFormLayout()

        # EDIT
        self.nama_barang = QLineEdit()
        self.harga = QLineEdit()
        self.satuan = QLineEdit()
        self.stok = QLineEdit()

        form.addRow(QLabel("Nama Barang"), self.nama_barang)
        form.addRow(QLabel("Harga"), self.harga)
        form.addRow(QLabel("Satuan"), self.satuan)
        form.addRow(QLabel("Stok"), self.stok)

        self.mapper = QDataWidgetMapper()
        self.mapper.setModel(self.model_barang)
        self.mapper.addMapping(self.nama_barang, 1)
        self.mapper.addMapping(self.harga, 2)
        self.mapper.addMapping(self.satuan, 3)
        self.mapper.addMapping(self.stok, 4)
        self.mapper.toFirst()

        # tombol navigasi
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

        layout_record = QVBoxLayout()
        layout_record.addLayout(form)
        layout_record.addLayout(nav)
        layout_record.addLayout(aksi)

        self.record_barang = QWidget()
        self.record_barang.setLayout(layout_record)
        self.record_barang.setWindowTitle("Barang (Per Record)")
        self.mdi.addSubWindow(self.record_barang)

        self.setCentralWidget(self.mdi)
        self.show()

    def ubah_cek_tanggal(self, s):
        self.filter_tanggal.setEnabled(self.cek_tanggal.isChecked())
        self.filter_transaksi()

    def filter_transaksi(self):
        tanggal = ""
        if self.cek_tanggal.isChecked():
            tanggal = self.filter_tanggal.date().toString("yyyy-MM-dd")

        nama_barang = re.sub(r"[\W_]+", "", self.filter_nama_barang.text())
        self.query.bindValue(":nama_barang", nama_barang)
        self.query.bindValue(":tanggal", tanggal)
        self.query.exec()
        self.model_transaksi.setQuery(self.query)

    def tambah_record(self):
        self.model_barang.revertAll()
        self.model_barang.insertRow(self.model_barang.rowCount())
        self.mapper.toLast()
        self.nama_barang.clear()
        self.harga.clear()
        self.satuan.clear()
        self.stok.clear()
        self.nama_barang.setFocus()

    def batal_record(self):
        self.model_barang.revertAll()
        self.mapper.toFirst()

    def simpan_record(self):
        if (
            self.nama_barang.text() == ""
            or self.satuan.text() == ""
            or self.harga.text() == ""
            or self.stok.text() == ""
        ):
            QMessageBox.warning(self, "Data tidak valid", "Semua field wajib diisi.")
            return
        try:
            int(self.harga.text())
            int(self.stok.text())
        except ValueError:
            QMessageBox.warning(
                self, "Data tidak valid", "Harga dan stok harus berupa angka."
            )
            return

        baris = self.mapper.currentIndex()
        self.mapper.submit()
        if not self.model_barang.submitAll():
            QMessageBox.critical(
                self, "Gagal menyimpan", self.model_barang.lastError().text()
            )
        self.mapper.setCurrentIndex(baris)


if __name__ == "__main__":
    db_is_new = not os.path.exists(DB_PATH)

    connection = sqlite3.connect(DB_PATH)

    if db_is_new:
        setup_database(connection)

    tampilkan(connection)
    connection.close()

    app = QApplication(sys.argv)
    window = MainWindow()

    sys.exit(app.exec())
