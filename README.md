

# Pantau Saldo

**Pantau Saldo** adalah aplikasi web pengelolaan keuangan pribadi yang dibangun menggunakan Python dan Flask. Aplikasi ini dirancang untuk membantu pengguna mencatat pemasukan, pengeluaran, mengelola beberapa dompet keuangan, serta memantau kondisi keuangan melalui dashboard.

Aplikasi menerapkan sistem multi-user, sehingga setiap pengguna memiliki data keuangan masing-masing.

## Fitur Aplikasi

### 1. Autentikasi Pengguna
- Registrasi akun pengguna.
- Login dan logout.
- Password pengguna diproses menggunakan **Password Hashing**, sehingga password asli tidak disimpan secara langsung di database.
- Pengelolaan sesi pengguna menggunakan Flask-Login.

### 2. Manajemen Dompet
- Menambahkan dompet keuangan.
- Mengubah informasi dompet.
- Menghapus dompet.
- Menentukan saldo awal setiap dompet.
- Menghitung saldo terkini berdasarkan saldo awal, pemasukan, dan pengeluaran.

### 3. Manajemen Kategori
- Membuat kategori pemasukan.
- Membuat kategori pengeluaran.
- Mengubah kategori.
- Menghapus kategori.
- Mencegah penghapusan kategori yang masih digunakan dalam transaksi.

### 4. Manajemen Transaksi
- Mencatat transaksi pemasukan dan pengeluaran.
- Memilih dompet dan kategori transaksi.
- Menentukan nominal dan tanggal transaksi.
- Menambahkan deskripsi transaksi.
- Mengubah dan menghapus transaksi.
- Menampilkan riwayat transaksi pengguna.

### 5. Dashboard Keuangan
- Menampilkan total saldo dari seluruh dompet.
- Menampilkan total pemasukan pada bulan berjalan.
- Menampilkan total pengeluaran pada bulan berjalan.
- Menampilkan selisih pemasukan dan pengeluaran.
- Menampilkan lima transaksi terbaru.
- Menampilkan daftar dompet beserta saldo masing-masing.

## Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama |
| Flask | Framework pengembangan aplikasi web |
| Flask-SQLAlchemy | ORM untuk mengelola database |
| SQLite | Sistem basis data |
| Flask-Login | Autentikasi dan manajemen sesi pengguna |
| Flask-WTF | Perlindungan CSRF |
| Werkzeug | Password hashing dan verifikasi password |
| HTML | Struktur halaman web |
| CSS | Tampilan dan desain antarmuka |
| JavaScript | Interaksi pada halaman web |
| Jinja2 | Template engine Flask |
| python-dotenv | Pengelolaan environment variable |

## Struktur Direktori

```text
pantau-saldo/
│
├── app/
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── wallets/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── categories/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── transactions/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── templates/
│   │   ├── auth/
│   │   ├── wallets/
│   │   ├── categories/
│   │   ├── transactions/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── dashboard.html
│   │
│   ├── __init__.py
│   ├── extensions.py
│   └── models.py
│
├── instance/
│   └── money_tracker.db
│
├── .env
├── .env.example
├── .gitignore
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

## Mekanisme Perhitungan Saldo

Aplikasi menggunakan perhitungan saldo berdasarkan saldo awal dan seluruh transaksi yang tercatat.

**Rumus saldo terkini:**

```text
Saldo Terkini = Saldo Awal + Total Pemasukan - Total Pengeluaran
```

Perhitungan pemasukan dan pengeluaran pada dashboard menggunakan periode bulan berjalan. Namun, saldo dompet tetap memperhitungkan seluruh transaksi sejak dompet dibuat, sehingga saldo tidak direset setiap pergantian bulan.

Nominal uang disimpan menggunakan tipe data integer untuk menghindari masalah presisi yang dapat terjadi pada penggunaan tipe data floating point.

## Keamanan Aplikasi

Beberapa mekanisme keamanan yang diterapkan dalam aplikasi:

1. **Password Hashing**

   Password pengguna diproses menggunakan fungsi hashing dari Werkzeug sebelum disimpan ke database. Password asli tidak disimpan dalam bentuk teks biasa.

2. **Password Verification**

   Ketika pengguna login, aplikasi memverifikasi password yang dimasukkan dengan hash yang tersimpan di database.

3. **Session Management**

   Flask-Login digunakan untuk mengelola autentikasi dan sesi pengguna.

4. **CSRF Protection**

   Flask-WTF CSRFProtect digunakan untuk melindungi form dari serangan Cross-Site Request Forgery (CSRF).

5. **Data Isolation**

   Setiap operasi pengambilan dan pengelolaan data dibatasi berdasarkan ID pengguna yang sedang login (`current_user.id`).

6. **Environment Variables**

   Secret key disimpan melalui file `.env`, bukan ditulis langsung di dalam kode program.

7. **Input Validation**

   Aplikasi melakukan validasi terhadap data yang dimasukkan pengguna, seperti nominal transaksi, tipe transaksi, tanggal, dompet, dan kategori.

> Catatan: Mekanisme keamanan tersebut merupakan perlindungan dasar aplikasi. Keamanan secara menyeluruh tetap memerlukan pengujian, konfigurasi deployment yang tepat, dan pemeliharaan berkala.

## Instalasi dan Menjalankan Aplikasi

### 1. Clone Repository

```bash
git clone https://github.com/USERNAME/pantau-saldo.git
```

### 2. Masuk ke Direktori Proyek

```bash
cd pantau-saldo
```

### 3. Buat Virtual Environment

```bash
python -m venv .venv
```

### 4. Aktifkan Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

Linux:

```bash
source .venv/bin/activate
```

### 5. Instal Dependensi

```bash
pip install -r requirements.txt
```

### 6. Konfigurasi Environment

Buat file `.env` berdasarkan `.env.example`, kemudian isi `SECRET_KEY` dengan secret key yang aman dan unik.

Contoh:

```env
SECRET_KEY=isi_dengan_secret_key_anda
```

Jangan membagikan atau mengunggah file `.env` ke repository publik.

### 7. Jalankan Aplikasi

```bash
python run.py
```

Aplikasi dapat diakses melalui:

```text
http://127.0.0.1:5000
```

## Database

Aplikasi menggunakan SQLite sebagai sistem basis data.

Database dibuat secara otomatis ketika aplikasi pertama kali dijalankan apabila tabel belum tersedia.

File database disimpan di:

```text
instance/money_tracker.db
```

Database berisi data pengguna, dompet, kategori, dan transaksi.

## Pengembangan dengan Bantuan AI

Dalam proses pengembangan aplikasi ini, **ChatGPT dari OpenAI** digunakan sebagai alat bantu pengembangan (*AI-assisted development*).

Bantuan AI digunakan untuk:
- Mendiskusikan rancangan arsitektur aplikasi.
- Membantu penyusunan struktur direktori dan kode program.
- Memberikan referensi implementasi fitur menggunakan Flask.
- Membantu memahami dan memperbaiki error selama proses pengembangan.
- Mendiskusikan penerapan autentikasi, password hashing, dan perlindungan data.
- Membantu penyempurnaan tampilan antarmuka dan dokumentasi.

Meskipun menggunakan bantuan AI, proses pengembangan tetap melibatkan pengembang dalam memahami kode, mengintegrasikan setiap bagian aplikasi, melakukan pengujian, serta menentukan implementasi yang digunakan.

## Pengembang

**Pantau Saldo** dikembangkan sebagai proyek aplikasi web pengelolaan keuangan pribadi menggunakan Python dan Flask.

---

<p align="center">
  Built with Python, Flask, and AI-assisted development.
</p>
