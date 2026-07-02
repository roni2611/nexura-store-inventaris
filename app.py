from flask import Flask, render_template, request, redirect, url_for, session, flash
from models.database import db, User, Barang

app = Flask(__name__)

# Konfigurasi Aplikasi
app.config['SECRET_KEY'] = 'kunci_rahasia_inventaris_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventaris.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Hubungkan Database dengan App
db.init_app(app)

# Custom Filter untuk Format Rupiah
@app.template_filter('rupiah')
def rupiah_format(value):
    if value is None:
        return "Rp 0,00"
    # Format angka dengan pemisah ribuan (koma) dan 2 desimal (titik)
    formatted = "{:,.2f}".format(value)
    # Tukar koma menjadi titik (untuk ribuan) dan titik menjadi koma (untuk desimal)
    return "Rp. " + formatted.replace(',', 'X').replace('.', ',').replace('X', '.')

# Buat file database SQLite secara otomatis saat pertama kali dijalankan
with app.app_context():
    db.create_all()


# ==================== ROUTING AUTHENTICATION ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        # Validasi: Field tidak boleh kosong
        if not username or not password:
            flash('Semua field wajib diisi!', 'danger')
            return redirect(url_for('register'))
            
        # Mencegah duplikasi data username
        user_terpakai = User.query.filter_by(username=username).first()
        if user_terpakai:
            flash('Username sudah terdaftar, gunakan nama lain!', 'danger')
            return redirect(url_for('register'))
            
        # Simpan user baru (OOP Object)
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registrasi Berhasil! Silakan Login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        # Cari user di database
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'Selamat datang kembali, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Username atau Password salah!', 'danger')
            return redirect(url_for('login'))
            
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout dari sistem.', 'info')
    return redirect(url_for('login'))


# ==================== ROUTING CRUD INVENTARIS ====================

@app.route('/')
def dashboard():
    # Pembatasan Halaman (Authorization)
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    # Read Data: Ambil seluruh data barang dari database
    daftar_barang = Barang.query.all()
    return render_template('dashboard.html', username=session['username'], barang=daftar_barang)


@app.route('/tambah', methods=['GET', 'POST'])
def tambah():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        nama = request.form.get('nama_barang', '').strip()
        kategori = request.form.get('kategori', '').strip()
        stok_input = request.form.get('stok', '').strip()
        harga_input = request.form.get('harga', '').strip()
        
        # Validasi Form: Field kosong
        if not nama or not kategori or not stok_input or not harga_input:
            flash('Semua field wajib diisi!', 'danger')
            return redirect(url_for('tambah'))
            
        # Bersihkan format mata uang dari input (hapus Rp., spasi, titik, dll)
        harga_bersih = harga_input.upper().replace('RP.', '').replace('RP', '').replace('.', '').strip()
        # Hilangkan bagian desimal jika ada koma
        if ',' in harga_bersih:
            harga_bersih = harga_bersih.split(',')[0]
            
        # Validasi Tipe Data: Stok dan Harga harus berupa angka positif
        try:
            stok = int(stok_input)
            harga = int(harga_bersih)
            if stok < 0 or harga < 0:
                raise ValueError
        except ValueError:
            flash('Stok dan Harga harus berupa angka bilangan bulat positif!', 'danger')
            return redirect(url_for('tambah'))
            
        # Create Data (OOP Object)
        barang_baru = Barang(nama_barang=nama, kategori=kategori, stok=stok, harga=harga)
        db.session.add(barang_baru)
        db.session.commit()
        
        flash('Barang berhasil ditambahkan!', 'success')
        return redirect(url_for('dashboard'))
        
    return render_template('tambah.html')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    barang = Barang.query.get_or_404(id)
    
    if request.method == 'POST':
        nama = request.form.get('nama_barang', '').strip()
        kategori = request.form.get('kategori', '').strip()
        stok_input = request.form.get('stok', '').strip()
        harga_input = request.form.get('harga', '').strip()
        
        if not nama or not kategori or not stok_input or not harga_input:
            flash('Semua field wajib diisi!', 'danger')
            return redirect(url_for('edit', id=id))
            
        # Bersihkan format mata uang dari input (hapus Rp., spasi, titik, dll)
        harga_bersih = harga_input.upper().replace('RP.', '').replace('RP', '').replace('.', '').strip()
        # Hilangkan bagian desimal jika ada koma
        if ',' in harga_bersih:
            harga_bersih = harga_bersih.split(',')[0]
            
        try:
            stok = int(stok_input)
            harga = int(harga_bersih)
            if stok < 0 or harga < 0:
                raise ValueError
        except ValueError:
            flash('Stok dan Harga harus berupa angka bilangan bulat positif!', 'danger')
            return redirect(url_for('edit', id=id))
            
        # Update Data
        barang.nama_barang = nama
        barang.kategori = kategori
        barang.stok = stok
        barang.harga = harga
        db.session.commit()
        
        flash('Data barang berhasil diperbarui!', 'success')
        return redirect(url_for('dashboard'))
        
    return render_template('edit.html', barang=barang)


@app.route('/hapus/<int:id>')
def hapus(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    # Delete Data
    barang = Barang.query.get_or_404(id)
    db.session.delete(barang)
    db.session.commit()
    
    flash('Barang berhasil dihapus!', 'warning')
    return redirect(url_for('dashboard'))


if __name__ == '__main__':
    app.run(debug=True)