# CONTOH TABLE VIEW (sama persis dengan tabel transaksi di code.py)
# Cara pakai: copy, tempel di code.py, lalu ganti:
#   transaksi -> nama tabel (barang / penjaga)
#   tanggal   -> kolom filter 1
#   id_barang -> kolom filter 2

# ===== tempel di dalam __init__ MainWindow, sebelum self.setCentralWidget(...) =====

        # ===== TABEL TRANSAKSI =====
        self.model_transaksi = QSqlTableModel(self, self.db)
        self.model_transaksi.setTable("transaksi")
        self.model_transaksi.select()

        self.table_transaksi = QTableView()
        self.table_transaksi.setModel(self.model_transaksi)

        # 2 input filter
        self.filter_tanggal = QLineEdit()
        self.filter_tanggal.setPlaceholderText("Filter tanggal (2026-11-18)")
        self.filter_id_barang = QLineEdit()
        self.filter_id_barang.setPlaceholderText("Filter ID barang")
        self.filter_tanggal.textChanged.connect(self.filter_transaksi)
        self.filter_id_barang.textChanged.connect(self.filter_transaksi)

        # tombol ke tampilan per-record
        self.btn_record_transaksi = QPushButton("Buka Record")
        self.btn_record_transaksi.clicked.connect(self.buka_record_transaksi)

        atas = QHBoxLayout()
        atas.addWidget(self.filter_tanggal)
        atas.addWidget(self.filter_id_barang)
        atas.addWidget(self.btn_record_transaksi)

        layout = QVBoxLayout()
        layout.addLayout(atas)
        layout.addWidget(self.table_transaksi)
        tab_transaksi = QWidget()
        tab_transaksi.setLayout(layout)
        self.tabs.addTab(tab_transaksi, "Transaksi")
        # ===== akhir tabel transaksi =====

# ===== tempel di dalam class MainWindow (sejajar def __init__) =====

    def filter_transaksi(self):
        tanggal = self.filter_tanggal.text().replace("'", "''")
        id_barang = self.filter_id_barang.text().replace("'", "''")
        self.model_transaksi.setFilter(
            f"tanggal LIKE '%{tanggal}%' AND id_barang LIKE '%{id_barang}%'"
        )

    def buka_record_transaksi(self):
        pass
