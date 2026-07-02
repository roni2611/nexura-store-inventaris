from flask_sqlalchemy import SQLAlchemy

# Inisialisasi database
db = SQLAlchemy()

# Class Model untuk Pengguna (Autentikasi)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# Class Model untuk Inventaris Barang (CRUD)
class Barang(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_barang = db.Column(db.String(100), nullable=False)
    kategori = db.Column(db.String(50), nullable=False)
    stok = db.Column(db.Integer, nullable=False)
    harga = db.Column(db.Integer, nullable=False)