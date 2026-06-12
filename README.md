# SIPER - Sistem Pemilu Raya BEM

Sistem informasi pemilihan umum Badan Eksekutif Mahasiswa (BEM) berbasis web dengan mekanisme QR Code, validasi lokasi (geolocation), dan device lock untuk menjaga keamanan serta kerahasiaan pemilih.

## Fitur Utama

- **Landing Page Publik** - Profil kandidat, visi misi, dan live result
- **QR Code Voting** - Tiket akses voting yang auto-expire sesuai jadwal
- **Location Lock** - Voting hanya bisa dilakukan di dalam area kampus (radius yang diatur)
- **Device Lock** - 1 NIM = 1 perangkat, tidak bisa login di HP lain
- **Multi-Round** - Top 2 otomatis ke putaran berikutnya jika tidak ada majority
- **Live Result** - Perolehan suara real-time di halaman publik
- **Kerahasiaan Pemilih** - Log voting hanya menampilkan "sudah memilih", bukan "memilih siapa"
- **Berita Acara PDF** - Generate dokumen resmi hasil pemilu
- **Import Voters** - Import data mahasiswa via XLS/CSV
- **Reset Data Mockup** - Tombol reset untuk testing

## Tech Stack

| Komponen | Teknologi |
|----------|-----------|
| Frontend | Streamlit (Python) |
| Database | SQLite |
| QR Code | qrcode + Pillow |
| PDF | ReportLab |
| Auth | bcrypt |

## Akun Default (Mockup Data)

| Role | NIM | Password |
|------|-----|----------|
| Super Admin | `ADMIN001` | `admin123` |
| KPU | `KPU001` | `kpu123` |
| Mahasiswa | `2024007` | `pass123` |

> **Catatan:** Semua akun menggunakan `first_login = 1`, jadi akan diminta ganti password saat pertama kali login.

## Instalasi

### Prerequisites

- Python 3.9+
- pip

### Langkah Instalasi

```bash
# 1. Clone repository
git clone https://github.com/USERNAME/SIPER.git
cd SIPER

# 2. Buat virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run app.py
```

Aplikasi akan berjalan di `http://localhost:8501`

## Menjalankan dengan Nohup (Background)

Untuk menjalankan aplikasi di server agar tetap berjalan meski terminal ditutup:

```bash
# Jalankan dengan nohup
nohup venv/bin/streamlit run app.py --server.port 8501 --server.headless true > siper.log 2>&1 &

# Cek status
cat siper.log

# Cek process
ps aux | grep streamlit

# Stop aplikasi
kill $(pgrep -f "streamlit run app.py")
```

### Systemd Service (Opsional - Linux Server)

Buat file `/etc/systemd/system/siper.service`:

```ini
[Unit]
Description=SIPER - Sistem Pemilu Raya BEM
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/SIPER
ExecStart=/path/to/SIPER/venv/bin/streamlit run app.py --server.port 8501 --server.headless true
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable siper
sudo systemctl start siper
sudo systemctl status siper
```

## URL Akses

| Halaman | URL |
|---------|-----|
| Landing Page (Default) | `http://localhost:8501` |
| Login | `http://localhost:8501/?page=login` |
| Voting (via QR) | `http://localhost:8501/?page=vote&token=TOKEN` |

## Menu per Role

### Super Admin
- Dashboard - Statistik keseluruhan
- Manage Users - CRUD pengguna + reset device
- Approve Hasil - Finalisasi hasil pemilu
- Lokasi Kampus - Set koordinat & radius
- Tanda Tangan - Set nama & jabatan untuk berita acara
- Panel KPU - Akses semua fitur KPU
- Reset Data - Reset & seed ulang mockup data

### KPU
- Dashboard - Monitoring partisipasi
- Import Voters - Upload XLS/CSV data mahasiswa
- Kelola Fase - Atur jadwal pendaftaran/verifikasi/kampanye/voting
- Verifikasi Calon - Approve/reject pendaftar
- Generate QR - Buat QR Code voting
- Kelola Kampanye - Edit info kampanye & profil kandidat
- Monitoring - Grafik voting real-time
- Berita Acara - Export PDF

### Mahasiswa
- Dashboard - Status akun & riwayat voting
- Daftar Calon - Form pendaftaran jadi calon
- Voting - Halaman voting via QR Code

## Struktur Folder

```
SIPER/
├── app.py                     # Entry point
├── config.py                  # Konfigurasi aplikasi
├── requirements.txt           # Dependencies
├── database/
│   ├── db.py                  # SQLite connection + schema
│   ├── mockup_data.py         # Data mockup untuk testing
│   └── seed.py                # Database initialization
├── auth/
│   ├── login.py               # Login + device check
│   └── session.py             # Session management
├── pages/
│   ├── public/landing.py      # Landing page publik
│   ├── super_admin/           # Halaman Super Admin
│   ├── kpu/                   # Halaman KPU
│   └── mahasiswa/             # Halaman Mahasiswa
├── utils/
│   ├── geo.py                 # Validasi lokasi (radius)
│   ├── device.py              # Device fingerprint
│   ├── qr_generator.py       # Generate QR Code
│   ├── countdown.py           # Hitung mundur ke voting
│   └── export.py              # PDF berita acara
├── static/style.css           # Custom CSS
└── data/
    └── siper.db               # Database SQLite (otomatis dibuat)
```

## Konfigurasi

### Lokasi Kampus
Atur koordinat dan radius kampus melalui menu **Super Admin > Lokasi Kampus**.

- **Latitude/Longitude**: Koordinat pusat kampus
- **Radius**: Jarak maksimal dari pusat kampus yang diizinkan untuk voting (default: 500m)

### Tanda Tangan Berita Acara
Atur nama dan jabatan untuk cetak berita acara melalui menu **Super Admin > Tanda Tangan**.

## License

MIT
