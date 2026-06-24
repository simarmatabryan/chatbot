#!/usr/bin/env python3
"""
Script untuk mengunduh dan mengintegrasikan dataset dari Kaggle
ke dalam chatbot NLP untuk mahasiswa.
"""

import os
import csv
import json
import pandas as pd
from pathlib import Path

# ──────────────────────────────────────────────────────────
# OPSI 1: Dataset Built-in (Tanpa Kaggle API)
# ──────────────────────────────────────────────────────────

ACADEMIC_QA_DATA = [
    # Cara Belajar Efektif
    ("bagaimana cara belajar yang efektif", "Belajar efektif dimulai dengan metode yang tepat. Gunakan teknik Pomodoro (belajar 25 menit istirahat 5 menit), buat ringkasan, dan lakukan active recall. Pelajari dengan teman untuk memahami konsep lebih dalam."),
    ("metode belajar terbaik untuk mahasiswa", "Metode terbaik adalah kombinasi: 1) Baca materi, 2) Buat catatan ringkas, 3) Diskusi dengan teman, 4) Latihan soal, 5) Ajarkan ke orang lain. Setiap orang berbeda, temukan yang cocok untuk Anda."),
    ("cara mengatasi kesulitan belajar", "Identifikasi akar masalahnya: apakah konsentrasi, pemahaman, atau motivasi? Coba ubah lingkungan belajar, istirahat yang cukup, konsultasi dosen, atau join study group."),
    ("tips agar cepat hafal pelajaran", "Gunakan teknik mnemonik (singkatan, cerita), baca berulang-ulang, tulis tangan, pelajari materi saat pagi, dan ulangi sebelum tidur. Konsistensi lebih penting dari durasi."),
    
    # Manajemen Waktu
    ("bagaimana cara mengatur waktu dengan baik", "Buat prioritas (Urgent vs Important), gunakan time blocking, catat semua deadline, hindari multitasking, dan ambil istirahat teratur. Gunakan app seperti Google Calendar atau Todoist."),
    ("tips mengatasi procrastination", "Mulai dengan 5 menit saja, bagi tugas jadi bagian kecil, hilangkan distraksi (ponsel), dan reward diri setelah selesai. Ingat akibat menunda: stres lebih besar nanti."),
    ("cara managemen tugas kuliah yang banyak", "Buat to-do list, prioritaskan deadline terdekat, delegasi jika ada kelompok, dan jangan menambah beban diri. Komunikasi dengan dosen jika overload."),
    
    # Kesehatan Mental & Emosional
    ("gimana mengatasi stress saat kuliah", "Olahraga teratur, tidur cukup, cari hobi, berbagi dengan teman, dan jangan ragu minta bantuan. Stres normal, tapi jika berlebihan konsultasi psikolog."),
    ("tips menghadapi kecemasan ujian", "Persiapan matang adalah kunci utama. Latihan soal, cukup tidur, hindari overthinking, tarik napas dalam, dan ingatkan diri kemampuan Anda. Ujian hanya tes, bukan akhir hidup."),
    ("bagaimana cara meningkatkan kepercayaan diri", "Identifikasi kekuatan Anda, rayakan pencapaian kecil, hindari perbandingan, ambil tantangan baru, dan omit orang-orang negatif. Kepercayaan diri dibangun dengan konsistensi."),
    ("tips mengatasi depresi dan feeling down", "Jangan isolasi diri, berbicara dengan orang terpercaya, cari aktivitas menyenangkan, cukup tidur, dan konsultasi profesional. Kesehatan mental sama pentingnya dengan fisik."),
    
    # IPK & Nilai
    ("bagaimana cara meningkatkan IPK", "Fokus pada persiapan matang setiap kuliah, aktif bertanya, mengikuti extra class, belajar kelompok, dan jangan takut ambil cours yang challenging. Konsultasi dengan academic advisor."),
    ("tips dapat nilai bagus di ujian", "Pahami konsep bukan hanya hafal, latihan soal bertahun-tahun lalu, diskusi dan sharing, tidur cukup sebelum ujian, dan kelola waktu ujian dengan baik."),
    ("bagaimana jika nilai saya turun", "Jangan panik, analisis penyebabnya, minta bimbingan dosen, ikuti remedial, ubah strategi belajar. Satu nilai buruk bukan akhir, perbaiki untuk depan."),
    
    # Tugas Akhir & Skripsi
    ("bagaimana cara memulai skripsi", "Tentukan topik yang menarik, cari pembimbing, kumpulkan referensi, buat outline, dan mulai menulis draft. Konsultasi rutin dengan dosen pembimbing."),
    ("tips mengerjakan skripsi dengan efisien", "Buat jadwal, research matang dulu baru tulis, hindari perfeksionisme di draft awal, minta feedback dosen, dan manajemen stres. Skripsi adalah marathon, bukan sprint."),
    ("bagaimana cara menulis karya tulis yang baik", "Pahami standar penulisan (citation, format), buat outline terlebih dulu, tulis dengan jelas dan sistematis, edit berkali-kali, dan minta orang lain review."),
    
    # Relasi & Sosial
    ("bagaimana cara mengatasi konflik dengan teman sekelas", "Dengarkan perspektif mereka, caari common ground, jangan bawa masalah pribadi ke akademik, dan jika perlu libatkan mediator (dosen/counselor)."),
    ("tips membangun networking yang baik", "Ikuti event kampus, join organisasi, berbincang dengan senior/junior, manfaatkan LinkedIn, dan jangan takut minta koneksi yang meaningful."),
    ("bagaimana cara bekerja sama dalam kelompok", "Tentukan role masing-orang, komunikasi jelas, deadline internal lebih awal dari deadline asli, deal dengan konflik cepat, dan appreciate kontribusi semua orang."),
    
    # Karir & Masa Depan
    ("bagaimana cara magang yang baik", "Pilih perusahaan yang relevan, persiapkan CV menarik, aktif belajar saat magang, networking, dan jangan ragu tanya-tanya. Magang adalah investasi untuk karir Anda."),
    ("bagaimana persiapan lulus kuliah", "Selesaikan skripsi, bayar administrasi, kumpulkan dokumen, daftar wisuda, dan think about karir berikutnya. Jangan lupa ucapan terima kasih ke dosen dan teman."),
    ("tips melamar pekerjaan pertama", "Buat CV menarik, cover letter personal, tailor untuk setiap lamaran, networking, dan jangan takut interview. Entry-level job adalah stepping stone."),
    
    # Organisasi Kampus
    ("bagaimana cara aktif di organisasi kampus", "Pilih org sesuai minat, attend meetings, ambil tanggung jawab, colaborate dengan teman, dan balance dengan akademik."),
    ("tips menjadi leader di organisasi", "Dengarkan semua anggota, buat visi yang jelas, delegasi dengan baik, lead by example, dan apresiasi kontribusi orang lain."),
    
    # Beasiswa
    ("bagaimana cara mendapatkan beasiswa", "Cari info di website kampus/lembaga resmi, persiapkan dokumen lengkap (transkrip, rekomendasi), tulis essay yang kuat, dan jangan ragu apply multiple scholarships."),
    ("syarat umum mendapatkan beasiswa", "IPK minimum (biasanya 3.0), aktif organisasi, surat rekomendasi, essay, kadang interview, dan bukti financial need. Setiap beasiswa berbeda syaratnya."),
    
    # Motivasi & Inspirasi
    ("bagaimana cara tetap termotivasi kuliah", "Ingatkan tujuan Anda, rayakan achievement kecil, ambil istirahat, cari passion dalam pembelajaran, dan ingat: ini investasi untuk masa depan."),
    ("tips ketika merasa hopeless", "Ini normal! Berbagi dengan orang terpercaya, cari support group, konsultasi dengan counselor, fokus satu hari saja, dan remind yourself: ini temporary."),
]

# ──────────────────────────────────────────────────────────
# OPSI 2: Integrasi dengan existing dataset
# ──────────────────────────────────────────────────────────

def load_existing_dataset(path):
    """Load dataset yang sudah ada"""
    pairs = []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('question') and row.get('answer'):
                    pairs.append((row['question'].lower().strip(), row['answer'].strip()))
        print(f"✓ Loaded {len(pairs)} existing Q&A pairs from {path}")
    except FileNotFoundError:
        print(f"✗ File not found: {path}")
    return pairs

def merge_datasets(existing_pairs, new_pairs):
    """Merge datasets dan remove duplicates"""
    # Normalize untuk comparison
    existing_questions = {q.lower().strip(): a for q, a in existing_pairs}
    
    merged = existing_questions.copy()
    added = 0
    
    for q, a in new_pairs:
        q_normalized = q.lower().strip()
        if q_normalized not in merged:
            merged[q_normalized] = a
            added += 1
    
    print(f"✓ Added {added} new unique Q&A pairs")
    print(f"✓ Total pairs after merge: {len(merged)}")
    
    return [(q, a) for q, a in merged.items()]

def save_dataset(pairs, output_path):
    """Save merged dataset ke CSV"""
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['question', 'answer'])
        writer.writeheader()
        for question, answer in pairs:
            writer.writerow({
                'question': question,
                'answer': answer
            })
    print(f"✓ Saved merged dataset to {output_path}")

def print_sample(pairs, count=5):
    """Print sample Q&A pairs"""
    print(f"\n📝 Sample dari {len(pairs)} total pairs:")
    print("=" * 80)
    for i, (q, a) in enumerate(pairs[:count], 1):
        print(f"\n{i}. Q: {q}")
        print(f"   A: {a[:100]}..." if len(a) > 100 else f"   A: {a}")
    print("\n" + "=" * 80)

# ──────────────────────────────────────────────────────────
# MAIN FUNCTION
# ──────────────────────────────────────────────────────────

def main():
    """Main function untuk merge dataset"""
    dataset_path = Path(__file__).parent / "dataset.csv"
    
    print("\n" + "=" * 80)
    print("🤖 CHATBOT NLP - Dataset Enrichment Tool")
    print("=" * 80)
    
    # Load existing dataset
    print("\n1️⃣  Loading existing dataset...")
    existing_pairs = load_existing_dataset(dataset_path)
    
    # Merge dengan built-in academic Q&A
    print("\n2️⃣  Merging dengan academic Q&A data...")
    merged_pairs = merge_datasets(existing_pairs, ACADEMIC_QA_DATA)
    
    # Save ke file
    print("\n3️⃣  Saving merged dataset...")
    save_dataset(merged_pairs, dataset_path)
    
    # Show sample
    print_sample(merged_pairs, count=10)
    
    print("\n✅ Dataset enrichment completed!")
    print(f"📊 Total Q&A pairs: {len(merged_pairs)}")
    print("🚀 Restart chatbot server untuk load dataset terbaru!")

if __name__ == "__main__":
    main()
