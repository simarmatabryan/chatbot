# 🚀 Quick Start Guide

## Setup & Menjalankan Chatbot

### 1. Install Dependencies
```bash
pip install flask
```

### 2. Jalankan Server
```bash
cd /Users/brigittathetrasakti/chatbot-nlp-mahasiswa
python main.py
```

Output yang akan terlihat:
```
============================================================
🚀 Starting AkademiBot
📚 Loaded 0 Q&A pairs from database
🔧 Running on: http://0.0.0.0:5001
============================================================
 * Serving Flask app 'main'
 * Debug mode: on
```

### 3. Akses Chatbot
Buka browser dan pergi ke: **http://localhost:5001**

---

## 🔍 Monitoring NLP Processing

### Di Terminal (Backend Logs)
Saat user mengirim pesan, Anda akan melihat:

```
[2026-06-13 10:30:45,123] - __main__ - INFO - Processing: bagaimana cara belajar efektif?...
[2026-06-13 10:30:45,125] - __main__ - INFO - → Stage 1: Checking greetings
[2026-06-13 10:30:45,126] - __main__ - INFO - → Stage 2: Checking direct intent match
[2026-06-13 10:30:45,128] - __main__ - INFO - → Stage 3: Searching database
[2026-06-13 10:30:45,145] - __main__ - INFO - Database match: score=0.78, found=Yes
[2026-06-13 10:30:45,145] - __main__ - INFO - ✓ Database match found: score=0.78
[2026-06-13 10:30:45,146] - __main__ - INFO - [CHAT] Response sent successfully
```

### Di Browser (Frontend Console)
1. Tekan **F12** untuk membuka Developer Tools
2. Pilih tab **Console**
3. Kirim pesan ke chatbot
4. Lihat logs dari JavaScript (error handling, etc)

---

## 📊 NLP Processing Pipeline

```
User Input (pesan)
    ↓
[Stage 1] Greeting Recognition
    ↓ (jika tidak match)
[Stage 2] Direct Intent Match
    ↓ (jika tidak match)
[Stage 3] Database Similarity Search
    ↓ (jika tidak match / score rendah)
[Stage 4] Intent Keyword Inference
    ↓ (jika tidak match)
[Stage 5] Generic Answer Generation
    ↓ (jika tidak match)
[Stage 6] Similar Questions Fallback
    ↓
Bot Response
```

---

## 💬 Contoh Test

### Test 1: Greeting
**User:** "Halo"  
**Log:** `✓ Matched greeting`

### Test 2: Direct Intent
**User:** "menu"  
**Log:** `✓ Menu requested`

### Test 3: Database Match
**User:** "bagaimana cara belajar?"  
**Log:** `✓ Database match found: score=0.85`

### Test 4: Generic Answer
**User:** "stress ujian"  
**Log:** `✓ Generic answer generated`

### Test 5: Fallback
**User:** "xyz abc qwerty"  
**Log:** `⚠ No suitable answer found - using fallback`

---

## 🎯 Fitur Utama Chatbot

### Sidebar (Navigasi Cepat)
- 📈 Tambah IPK
- 📚 Belajar Efektif
- 🎓 Lulus Tepat Waktu
- ⏰ Manajemen Waktu
- 📝 Hadapi Ujian
- 📄 Buat Skripsi
- 📅 Event Kampus
- 💰 Beasiswa
- 🏛️ Organisasi
- 💪 Motivasi
- 💬 Curhat

### Chat Features
- ✅ Auto-resize textarea
- ✅ Shift+Enter untuk newline, Enter untuk kirim
- ✅ Typing indicator saat bot berfikir
- ✅ Riwayat chat
- ✅ Hapus riwayat
- ✅ Quick reply chips

---

## 🔧 File-file Penting

| File | Fungsi |
|------|--------|
| `main.py` | Backend Flask + NLP Engine + Logging |
| `index.html` | Frontend UI + JavaScript |
| `dataset.csv` | Q&A Database |
| `IMPROVEMENTS.md` | Dokumentasi Perbaikan |
| `README.md` | Quick Start Guide (ini) |

---

## 🐛 Troubleshooting

### Port 5001 Sudah Digunakan
```bash
# Cari process yang menggunakan port 5001
lsof -i :5001

# Kill process
kill -9 <PID>

# Atau ubah port di main.py
app.run(port=5002)  # Ubah ke port lain
```

### Pesan "Connection Error"
- Pastikan server masih berjalan
- Refresh halaman browser
- Cek console (F12) untuk error details

### Dataset Tidak Terbaca
```bash
# Pastikan dataset.csv ada di folder yang sama dengan main.py
# Cek encoding: UTF-8

# Validasi CSV
head dataset.csv
```

---

## 📈 Monitoring Tips

### 1. Watch Real-time Logs
```bash
tail -f ~/.local/share/flask.log  # Jika ada custom logging
```

### 2. Count Questions Loaded
Lihat di startup log:
```
📚 Loaded 42 Q&A pairs from database
```

### 3. Track Processing Time
Timestamps di log menunjukkan berapa lama NLP processing

---

## ✅ Checklist Setup

- [ ] Python 3.7+ terinstal
- [ ] Flask terinstal (`pip install flask`)
- [ ] File main.py ada
- [ ] Folder templates/ ada
- [ ] File dataset.csv ada
- [ ] Port 5001 tersedia
- [ ] Browser bisa akses http://localhost:5001

---

## 📞 Support

Jika ada masalah:
1. Cek console logs (F12 di browser)
2. Cek terminal logs (server)
3. Baca IMPROVEMENTS.md untuk dokumentasi detail
4. Verifikasi struktur file sudah benar

---

**Happy Chatting! 🎉**
