import os
import sqlite3
import sys

from PyQt6.QtSql import QSqlDatabase, QSqlQueryModel, QSqlTableModel
from PyQt6.QtWidgets import (
    QApplication,
    QDataWidgetMapper,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMdiArea,
    QTableView,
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
    print(
        "ID Transaksi | ID Barang | ID Penjaga | No Nota | Tanggal | Qty | Total Harga"
    )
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
        # self.model_transaksi.setQuery(
        #     "select brg.nama_barang, trx.* from transaksi as trx join barang as brg on trx.id_barang = brg.id_barang"
        # )
        self.model_transaksi.setQuery(
            "select trx.id_transaksi, brg.nama_barang, trx.id_penjaga, trx.tanggal, trx.qty, trx.total_harga from transaksi as trx join barang as brg on trx.id_barang = brg.id_barang"
        )

        self.table_transaksi = QTableView()
        self.table_transaksi.setModel(self.model_transaksi)
        self.table_transaksi.setWindowTitle("Transaksi")
        self.mdi.addSubWindow(self.table_transaksi)

        # ==============================================

        self.model_barang = QSqlTableModel(self, self.db)
        self.model_barang.setTable("barang")
        self.model_barang.select()

        form = QFormLayout()

        self.id_barang = QLineEdit()
        self.id_barang.setDisabled(True)
        self.nama_barang = QLineEdit()
        self.harga = QLineEdit()
        self.satuan = QLineEdit()
        self.stok = QLineEdit()

        form.addRow(QLabel("ID Barang"), self.id_barang)
        form.addRow(QLabel("Nama Barang"), self.nama_barang)
        form.addRow(QLabel("Harga"), self.harga)
        form.addRow(QLabel("Satuan"), self.satuan)
        form.addRow(QLabel("Stok"), self.stok)

        self.mapper = QDataWidgetMapper()
        self.mapper.setModel(self.model_barang)
        self.mapper.addMapping(self.id_barang, 0)
        self.mapper.addMapping(self.nama_barang, 1)
        self.mapper.addMapping(self.harga, 2)
        self.mapper.addMapping(self.satuan, 3)
        self.mapper.addMapping(self.stok, 4)
        self.mapper.toFirst()

        self.record_barang = QWidget()
        self.record_barang.setLayout(form)
        self.record_barang.setWindowTitle("Barang (Per Record)")
        self.mdi.addSubWindow(self.record_barang)

        self.setCentralWidget(self.mdi)
        self.show()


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
