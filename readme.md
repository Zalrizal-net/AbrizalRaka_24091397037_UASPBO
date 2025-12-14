# 🎮 Game Tebak Angka dengan Clue

Game tebak angka interaktif berbasis GUI menggunakan Python Tkinter dengan sistem clue, scoring, dan leaderboard.

## 📋 Deskripsi

Game Tebak Angka adalah aplikasi desktop yang menantang pemain untuk menebak angka rahasia dalam jumlah percobaan terbatas. Game ini dilengkapi dengan sistem clue untuk membantu pemain, sistem scoring yang adil, dan leaderboard untuk mencatat prestasi terbaik.

---

## ✨ Fitur Utama

### 🎯 Dua Mode Kesulitan

**🎮 Easy Mode**
- Range angka: 1-50
- Kesempatan: 3 kali tebakan
- Clue: Digit PERTAMA dari angka rahasia
- Cocok untuk pemula

**🔥 Hard Mode**
- Range angka: 1-100
- Kesempatan: 3 kali tebakan
- Clue: Digit TERAKHIR dari angka rahasia
- Tantangan lebih sulit!

### 💡 Sistem Clue
- Setiap permainan mendapat 1 clue gratis
- Easy Mode: Menampilkan digit pertama (contoh: angka 37 → clue "3")
- Hard Mode: Menampilkan digit terakhir (contoh: angka 67 → clue "7")
- **Penalti**: -20 poin jika menggunakan clue

### 🏆 Sistem Scoring
- **Score awal**: 100 poin
- **Penalti per tebakan**: -5 poin
- **Penalti clue**: -20 poin
- **Score akhir**: 0 poin jika kalah (kesempatan habis)
- Score tertinggi: Main tanpa clue dan tebak di percobaan pertama = 95 poin

### 📊 Leaderboard
- Menyimpan 10 pemain terbaik
- Menampilkan nama, score, dan level
- Data tersimpan permanen (tidak hilang saat aplikasi ditutup)
- Medali untuk 3 teratas: 🥇 🥈 🥉

---

## 🚀 Cara Menjalankan

### Prerequisites
- **Python 3.12** atau lebih tinggi
- **Tkinter** (sudah included di Python standard library)

### Instalasi & Menjalankan

1. **Download atau clone project**
2. **Buka terminal/command prompt** di folder project
3. **Jalankan dengan perintah:**

```bash
python run.py
```

**Untuk Linux/Mac:**
```bash
python3 run.py
```

---

## 🎮 Cara Bermain

### 1. Menu Utama
- Masukkan **nama pemain** Anda
- Pilih **level kesulitan**: Easy atau Hard
- Lihat **Top 5 Scores** di leaderboard

### 2. Saat Bermain
- **Masukkan angka tebakan** di kolom input
- Tekan tombol **"🎯 TEBAK"** atau Enter
- Perhatikan **feedback**:
  - 📈 "Terlalu TINGGI" - Coba angka lebih kecil
  - 📉 "Terlalu RENDAH" - Coba angka lebih besar
  - 🎉 "BENAR!" - Anda menang!
- **Gunakan clue** jika kesulitan (tombol 💡)
- Pantau **sisa percobaan** dan **score** di bagian atas

### 3. Game Over
Setelah game selesai (menang/kalah), Anda dapat:
- 🔄 **Main Lagi**: Bermain dengan level yang sama
- 🏠 **Menu Utama**: Kembali ke menu untuk ganti level
- 🏆 **Leaderboard**: Lihat 10 pemain terbaik

---

## 📖 Strategi Bermain

### Tips Mendapat Score Tinggi:
1. **Jangan gunakan clue** kecuali terpaksa (-20 poin!)
2. **Tebak dengan strategi**:
   - Easy (1-50): Mulai dari 25, lalu bagi 2 range
   - Hard (1-100): Mulai dari 50, lalu bagi 2 range
3. **Binary search method** untuk hasil optimal
4. **Catat feedback** untuk mempersempit range

### Contoh Strategi (Easy Mode 1-50):
- Tebakan 1: 25
  - Jika "terlalu tinggi" → range sekarang 1-24
  - Jika "terlalu rendah" → range sekarang 26-50
- Tebakan 2: Coba tengah-tengah range baru
- Tebakan 3: Final attempt!

---

## 📦 Struktur File

```
game-tebak-angka/
│
├── run.py                  # File utama aplikasi
├── leaderboard.json        # Data leaderboard (auto-generated)
└── README.md              # Dokumentasi ini
```

### File yang Dihasilkan:
- **leaderboard.json**: Otomatis dibuat saat pertama kali save score
  - Menyimpan nama, score, level, dan tanggal
  - Format JSON untuk mudah dibaca
  - Jangan dihapus jika ingin preserve leaderboard

---

## 🛠️ Teknologi

- **Python 3.12+**
- **Tkinter** - GUI Framework bawaan Python
- **JSON** - Penyimpanan data leaderboard
- **Random** - Generator angka acak

---

## 📱 Screenshot Aplikasi

### Menu Utama (1080x720)
- Input nama pemain
- Pilihan level Easy/Hard
- Top 5 Leaderboard

### Layar Game
- Display score dan sisa percobaan
- Input tebakan
- Tombol Tebak, Clue, dan Menu Utama
- Area feedback

### Game Over (800x600)
- Tampilan menang/kalah
- Score akhir dan angka rahasia
- 3 tombol: Main Lagi, Menu Utama, Leaderboard

---

**Selamat Bermain! 🎮🎯**