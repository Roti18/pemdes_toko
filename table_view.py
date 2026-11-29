import sqlite3
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtSql import QSqlDatabase, QSqlQuery, QSqlTableModel
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem
from week10a import Ui_MainWindow


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.show()

        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setDatabaseName("test.sqlite")
        self.db.open()
        self.model = QSqlTableModel(self)
        self.model.setTable("product")
        self.model.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model.select()
        self.tableView.setModel(self.model)
        self.pushButton.clicked.connect(self.FilterRecord)
        self.pushButton_2.clicked.connect(self.UpdateRecord)
        self.pushButton_3.clicked.connect(self.CancelAll)
        self.pushButton_4.clicked.connect(self.InsertRecord)
        self.pushButton_5.clicked.connect(self.DeleteRecord)

    def UpdateRecord(self):
        self.model.submitAll()

    def CancelAll(self):
        self.model.revertAll()

    def InsertRecord(self):
        self.model.insertRow(self.tableView.currentIndex().row())

    def DeleteRecord(self):
        self.model.removeRow(self.tableView.currentIndex().row())
        self.model.submitAll()

    def FilterRecord(self):
        self.model.setFilter("name like'" + self.lineEdit.text() + "%'")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    app.exec()
