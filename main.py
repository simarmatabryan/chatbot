from flask import Flask, render_template, request, jsonify
import csv
import difflib
import os
import random
import re
import logging
from datetime import datetime

app = Flask(__name__)

# ── Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

BOT_NAME = "AkademiBot"
BOT_DESCRIPTION = (
    "Halo! Saya AkademiBot, asisten virtual untuk mahasiswa. "
    "Saya siap bantu seputar akademik, beasiswa, organisasi, tips belajar, dan curhat."
)

DATASET_PATH = os.path.join(os.path.dirname(__file__), 'dataset.csv')
chat_history = []
qa_pairs = []
question_tokens = []
question_map = {}

academic_events = [
    {"title": "Seminar AI", "date": "2026-06-10", "desc": "Seminar pengenalan Artificial Intelligence untuk mahasiswa."},
    {"title": "Workshop Python", "date": "2026-07-01", "desc": "Workshop dasar-dasar pemrograman Python."},
    {"title": "Lomba Karya Tulis Ilmiah", "date": "2026-08-15", "desc": "Kompetisi karya tulis ilmiah tingkat mahasiswa."},
]

intent_answers = {
    "menu": (
        "Topik yang bisa kamu tanyakan:\n"
        "- event akademik\n"
        "- beasiswa\n"
        "- organisasi kampus\n"
        "- motivasi\n"
        "- curhat\n"
        "- cara menambah ipk\n"
        "- cara belajar efektif\n"
        "- tips lulus tepat waktu\n"
        "- cara membuat skripsi\n"
        "- cara membuat cv\n"
        "- cara mengatur waktu\n"
        "Ketik pertanyaan langsung, saya akan bantu jawab sebaik mungkin."
    ),
    "beasiswa": (
        "Tips mencari beasiswa:\n"
        "1. Cari informasi melalui website kampus, lembaga, dan media sosial resmi.\n"
        "2. Siapkan dokumen lengkap seperti transkrip, CV, dan surat motivation letter.\n"
        "3. Perhatikan syarat dan deadline pendaftaran.\n"
        "4. Jangan ragu minta rekomendasi dari dosen atau pembimbing."
    ),
    "organisasi": (
        "Tips aktif di organisasi kampus:\n"
        "- Pilih organisasi sesuai minat dan tujuanmu.\n"
        "- Kelola waktu antara kuliah dan kegiatan organisasi.\n"
        "- Bangun relasi dan jangan ragu bertanya pada senior.\n"
        "- Ikuti kegiatan secara konsisten dan bertanggung jawab."
    ),
    "motivasi": (
        "Tetap semangat!\n"
        "Ingat bahwa setiap usaha kecil hari ini akan membawa kemajuan besok.\n"
        "Buat tujuan harian, istirahat yang cukup, dan rayakan pencapaian kecil."
    ),
    "curhat": (
        "Silakan curhat. Saya akan mendengarkan dan memberi semangat.\n"
        "Ceritakan masalah kuliah, pekerjaan, atau suasana hati yang sedang kamu rasakan."
    ),
}


def load_dataset(path):
    pairs = []
    if not os.path.exists(path):
        return pairs

    with open(path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            question = row.get('question', '').strip().lower()
            answer = decode_answer(row.get('answer', '').strip())
            if question and answer:
                pairs.append({"question": question, "answer": answer})
    return pairs


def normalize(text):
    """Normalize text: remove special chars, lowercase, clean whitespace"""
    cleaned = re.sub(r'[^0-9a-zA-Z\s]', ' ', text.lower())
    return re.sub(r'\s+', ' ', cleaned).strip()


def decode_answer(text):
    """Decode escaped characters in answers"""
    return text.replace('\\n', '\n').replace('\\t', '    ').strip()


def tokenize(text):
    """Convert text into token set for comparison"""
    return set(normalize(text).split())


def get_all_questions():
    """Get list of all questions from database"""
    return [pair["question"] for pair in qa_pairs]


def update_question_map():
    """Create normalized question map for exact match lookup"""
    global question_map
    question_map = {normalize(pair['question']): pair['answer'] for pair in qa_pairs}


def find_best_match(text):
    """Find best matching question from database with similarity scoring"""
    input_tokens = tokenize(text)
    best_idx = None
    best_score = 0.0
    
    for idx, question in enumerate(get_all_questions()):
        score = similarity_score(input_tokens, question_tokens[idx], text, question)
        if score > best_score:
            best_score = score
            best_idx = idx
    
    logger.info(f"Database match: score={best_score:.2f}, found={'Yes' if best_idx is not None else 'No'}")
    return best_idx, best_score


def find_similar_questions(text, top_n=3):
    """Find top N similar questions from database"""
    input_tokens = tokenize(text)
    candidates = []
    for idx, question in enumerate(get_all_questions()):
        score = similarity_score(input_tokens, question_tokens[idx], text, question)
        candidates.append((score, question, idx))
    
    candidates.sort(reverse=True, key=lambda item: item[0])
    results = [(score, question, idx) for score, question, idx in candidates[:top_n] if score >= 0.2]
    logger.info(f"Similar questions: found {len(results)} relevant results")
    return results


def build_vector_store():
    global question_tokens
    questions = [pair['question'] for pair in qa_pairs]
    if not questions:
        question_tokens = []
        return

    question_tokens = [tokenize(question) for question in questions]


def similarity_score(input_tokens, target_tokens, text, target_text):
    if not input_tokens or not target_tokens:
        return 0.0

    jaccard = len(input_tokens.intersection(target_tokens)) / len(input_tokens.union(target_tokens))
    seq_ratio = difflib.SequenceMatcher(None, text, target_text).ratio()
    return max(jaccard, seq_ratio)


def format_event_list():
    return "\n".join([
        f"- {event['title']} ({event['date']}): {event['desc']}" for event in academic_events
    ])


fallback_intent_keywords = [
    # Akademik & Nilai
    (['ipk', 'nilai', 'prestasi', 'gpa', 'rapor', 'angka', 'skor'], 'cara menambah ipk'),
    (['ujian', 'kuis', 'ulangan', 'tes', 'exam', 'midterm', 'final'], 'bagaimana cara menghadapi ujian'),
    (['belajar', 'metode belajar', 'teknik belajar', 'strategi belajar'], 'cara belajar efektif'),
    (['kuliah', 'perkuliahan', 'kelas', 'mata kuliah', 'matkul'], 'cara mengatur jadwal kuliah'),
    
    # Kelulusan & Tugas Akhir
    (['lulus', 'wisuda', 'kelulusan', 'graduation'], 'tips lulus tepat waktu'),
    (['skripsi', 'tesis', 'tugas akhir', 'ta', 'penelitian'], 'cara membuat skripsi'),
    
    # Beasiswa & Keuangan
    (['beasiswa', 'beasiswa', 'bantuan dana', 'dana kuliah', 'biaya'], 'beasiswa'),
    (['keuangan', 'uang', 'pengeluaran', 'hemat', 'budget'], 'bagaimana cara mengatur keuangan'),
    
    # Organisasi & Kepemimpinan
    (['organisasi', 'ukm', 'ormawa', 'himpunan', 'kepemimpinan', 'leader'], 'organisasi'),
    (['kepanitiaan', 'acara', 'event', 'kegiatan'], 'bagaimana cara membuat proposal'),
    
    # Karir & Pekerjaan
    (['magang', 'internship', 'practice', 'kerja praktik'], 'bagaimana cara magang'),
    (['interview', 'wawancara', 'melamar', 'lamaran', 'rekrutmen'], 'bagaimana cara interview kerja'),
    (['cv', 'curriculum vitae', 'daftar riwayat hidup', 'resume'], 'cara membuat cv'),
    (['job', 'pekerjaan', 'kerja', 'karir', 'profesi'], 'bagaimana cara interview kerja'),
    
    # Presentasi & Komunikasi
    (['presentasi', 'presentasi yang baik', 'pemaparan', 'berbicara'], 'bagaimana cara presentasi yang baik'),
    (['komunikasi', 'berbicara', 'bicara di depan umum', 'public speaking'], 'bagaimana cara presentasi yang baik'),
    
    # Riset & Referensi
    (['referensi', 'jurnal', 'sumber', 'literatur', 'artikel', 'paper'], 'bagaimana cara mencari referensi'),
    (['riset', 'penelitian', 'studi', 'research'], 'bagaimana cara membuat skripsi'),
    
    # Motivasi & Mental
    (['motivasi', 'semangat', 'inspirasi', 'motivasi belajar'], 'motivasi'),
    (['curhat', 'stres', 'gundah', 'khawatir', 'cemas', 'overthinking', 'depresi', 'sedih'], 'curhat'),
    (['takut', 'rasa takut', 'takut gagal', 'gugup', 'nervous', 'anxiety'], 'curhat'),
    (['percaya diri', 'yakin', 'confidence', 'percaya pada diri sendiri'], 'bagaimana cara presentasi yang baik'),
    
    # Waktu & Manajemen
    (['waktu', 'manajemen waktu', 'atur waktu', 'jadwal', 'prioritas'], 'bagaimana cara mengatur waktu'),
    (['tidur', 'istirahat', 'break', 'relaksasi'], 'bagaimana cara mengatur waktu tidur'),
    (['menunda', 'procrastination', 'menunda pekerjaan', 'malas'], 'bagaimana cara mengatasi rasa malas'),
    
    # Kesehatan & Wellness
    (['kesehatan', 'sehat', 'penyakit', 'sakit'], 'bagaimana cara menjaga kesehatan'),
    (['olahraga', 'fitness', 'gym'], 'bagaimana cara menjaga kesehatan'),
    (['bosan', 'tidak semangat', 'burn out'], 'bagaimana cara mengatasi bosan belajar'),
    
    # Relasi & Sosial
    (['teman', 'teman sekelas', 'pertemanan', 'persahabatan', 'hubungan'], 'bagaimana cara mengatasi konflik dengan teman'),
    (['dosen', 'profesor', 'guru', 'pembimbing'], 'bagaimana cara konsultasi dengan dosen'),
    (['keluarga', 'orang tua', 'keluarga jauh', 'homesick'], 'bagaimana cara mengatur waktu untuk keluarga'),
    
    # Tugas & Pembelajaran
    (['tugas', 'assignment', 'homework', 'pekerjaan rumah'], 'bagaimana cara mengerjakan tugas kelompok'),
    (['kelompok', 'group', 'tim'], 'bagaimana cara mengerjakan tugas kelompok'),
    (['makalah', 'essay', 'tulisan', 'artikel'], 'bagaimana cara menulis artikel ilmiah'),
    (['online', 'daring', 'e-learning', 'zoom', 'google meet'], 'bagaimana cara belajar online efektif'),
]


def infer_intent_key(text):
    """Infer intent from keywords matching"""
    lower_text = normalize(text)
    max_score = 0
    best_intent = None
    
    for keywords, intent_key in fallback_intent_keywords:
        match_count = sum(1 for keyword in keywords if keyword in lower_text)
        if match_count > 0:
            score = match_count / len(keywords)
            if score > max_score:
                max_score = score
                best_intent = intent_key
    
    if best_intent:
        logger.info(f"Intent detected: {best_intent} (score={max_score:.2f})")
    return best_intent


def get_intent_answer(intent_key):
    if intent_key in intent_answers:
        return intent_answers[intent_key]
    for pair in qa_pairs:
        if pair['question'] == intent_key:
            return pair['answer']
    return None


def generate_generic_answer(text):
    lower_text = normalize(text)

    # Topik Ujian & Tes
    if any(word in lower_text for word in ['ujian', 'kuis', 'ulangan', 'tes', 'exam', 'midterm', 'final', 'hadapi ujian']):
        return (
            "Tips menghadapi ujian dengan baik:\n"
            "1. **Persiapan:**\n"
            "   - Mulai belajar minimal 1-2 minggu sebelumnya.\n"
            "   - Buat ringkasan dan kumpulkan soal-soal tahun lalu.\n"
            "   - Tulis ulang materi penting untuk lebih mudah diingat.\n"
            "2. **Strategi Belajar:**\n"
            "   - Belajar dengan fokus pada topik yang sering keluar.\n"
            "   - Diskusi dengan teman atau kelompok belajar.\n"
            "   - Jangan hanya membaca, latihan soal sangat penting.\n"
            "3. **Saat Ujian:**\n"
            "   - Tidur cukup malam sebelumnya (minimal 7-8 jam).\n"
            "   - Sarapan bergizi sebelum ujian.\n"
            "   - Datang 15 menit lebih awal.\n"
            "   - Baca soal dengan teliti, jangan terburu-buru.\n"
            "   - Kerjakan soal yang mudah dulu.\n"
            "4. **Kontrol Emosi:**\n"
            "   - Tenang dan yakin pada kemampuan diri.\n"
            "   - Jika stress, ambil napas dalam beberapa kali.\n"
            "   - Jangan membandingkan dengan orang lain."
        )

    # Topik Belajar Efektif
    if any(word in lower_text for word in ['belajar efektif', 'belajar', 'metode belajar', 'cara belajar', 'teknik belajar']):
        return (
            "Cara belajar yang efektif dan efisien:\n"
            "1. **Buat Jadwal Belajar:**\n"
            "   - Alokasikan 2-3 jam per hari untuk belajar.\n"
            "   - Belajar secara konsisten lebih baik dari cara kejar deadline.\n"
            "   - Sisipkan istirahat 10 menit setiap 50 menit belajar.\n"
            "2. **Pilih Tempat & Lingkungan:**\n"
            "   - Cari tempat yang tenang dan nyaman.\n"
            "   - Hindari distraksi seperti ponsel atau media sosial.\n"
            "   - Pastikan pencahayaan cukup dan ventilasi baik.\n"
            "3. **Teknik Belajar yang Terbukti:**\n"
            "   - **Mind Mapping:** Gambar peta konsep untuk materi kompleks.\n"
            "   - **Active Recall:** Tutup buku dan coba ingat kembali.\n"
            "   - **Feynman Technique:** Jelaskan materi dengan bahasa sendiri.\n"
            "   - **Pomodoro:** Belajar fokus 25 menit, istirahat 5 menit.\n"
            "4. **Belajar Bersama Teman:**\n"
            "   - Diskusi membantu pemahaman lebih dalam.\n"
            "   - Bisa saling tes dan menjelaskan konsep sulit.\n"
            "   - Tetap fokus agar tidak malah bercerita gosip."
        )

    # Topik IPK & Nilai
    if any(word in lower_text for word in ['ipk', 'nilai', 'prestasi', 'gpa', 'rapor', 'meningkatkan nilai']):
        return (
            "Cara meningkatkan dan menjaga IPK yang baik:\n"
            "1. **Disiplin Akademik:**\n"
            "   - Jangan pernah bolos kelas tanpa alasan penting.\n"
            "   - Aktif bertanya dan mengikuti diskusi kelas.\n"
            "   - Kerjakan semua tugas dengan sungguh-sungguh.\n"
            "2. **Manajemen Tugas:**\n"
            "   - Catat deadline setiap tugas atau proyek.\n"
            "   - Kerjakan lebih awal, jangan menunggu hari terakhir.\n"
            "   - Kualitas lebih penting dari sekadar mengumpulkan.\n"
            "3. **Konsultasi Dosen:**\n"
            "   - Tidak paham? Langsung tanya ke dosen saat jam kantor.\n"
            "   - Minta feedback untuk meningkatkan nilai.\n"
            "   - Jika nilai kurang, biasanya ada kesempatan remedial.\n"
            "4. **Strategi Jangka Panjang:**\n"
            "   - IPK semester awal sangat penting, jaga konsistensi.\n"
            "   - Ambil mata kuliah sesuai kemampuan, jangan overload.\n"
            "   - Ingat, IPK bukan segalanya—skill dan networking juga penting!"
        )

    # Topik Manajemen Waktu
    if any(word in lower_text for word in ['waktu', 'manajemen waktu', 'mengatur waktu', 'jadwal', 'prioritas', 'sibuk', 'tidak ada waktu']):
        return (
            "Tips mengatur waktu dengan baik sebagai mahasiswa:\n"
            "1. **Audit Waktu:**\n"
            "   - Catat aktivitas selama 3-5 hari untuk tahu waktu kemana saja.\n"
            "   - Identifikasi aktivitas yang membuang waktu tanpa manfaat.\n"
            "   - Tentukan prioritas apa yang benar-benar penting.\n"
            "2. **Metode Manajemen Waktu:**\n"
            "   - **Quadrant Prioritas:** Bagi tugas ke 4 kuadran (urgent/penting).\n"
            "   - **Time Blocking:** Alokasikan slot waktu khusus untuk setiap aktivitas.\n"
            "   - **Eisenhower Matrix:** Fokus pada tugas penting, bukan hanya urgent.\n"
            "3. **Buat Jadwal Mingguan:**\n"
            "   - Jadwal kuliah, belajar, organisasi, dan pribadi.\n"
            "   - Sisipkan waktu untuk istirahat dan rekreasi.\n"
            "   - Review dan sesuaikan jika ada perubahan.\n"
            "4. **Teknik Produktivitas:**\n"
            "   - Gunakan to-do list untuk track kemajuan.\n"
            "   - Mulai dari tugas tersulit saat konsentrasi puncak.\n"
            "   - Hindari multitasking, fokus pada satu hal saja.\n"
            "5. **Keseimbangan Hidup:**\n"
            "   - Jangan lupa istirahat, makan, olahraga, dan sosialisasi.\n"
            "   - Kuliah, organisasi, dan urusan pribadi harus seimbang.\n"
            "   - Ingat kesehatan fisik dan mental adalah prioritas."
        )

    # Topik Stres & Mental Health
    if any(word in lower_text for word in ['stres', 'kecemasan', 'bosan', 'overthinking', 'depresi', 'sedih', 'tertekan', 'lelah']):
        return (
            "Cara mengatasi stres dan menjaga kesehatan mental:\n"
            "1. **Identifikasi Penyebab Stres:**\n"
            "   - Tugas menumpuk? Ujian mendekati? Masalah pribadi?\n"
            "   - Tuliskan stressor apa yang paling mengganggu.\n"
            "   - Buat action plan untuk setiap masalah.\n"
            "2. **Teknik Relaksasi Instan:**\n"
            "   - **Breathing:** Tarik napas dalam-dalam 4 detik, tahan 4 detik, keluar 4 detik.\n"
            "   - **Progressive Muscle Relaxation:** Tegang dan relakskan otot satu per satu.\n"
            "   - **Visualization:** Bayangkan tempat yang tenang dan nyaman.\n"
            "3. **Lifestyle Sehat:**\n"
            "   - Tidur 7-8 jam per hari—ini sangat penting.\n"
            "   - Makan makanan bergizi, hindari junk food berlebihan.\n"
            "   - Olahraga minimal 30 menit 3x seminggu.\n"
            "   - Batasi konsumsi kafein dan minuman energi.\n"
            "4. **Aktivitas Menenangkan:**\n"
            "   - Dengarkan musik yang menenangkan.\n"
            "   - Baca buku, menggambar, atau menulis jurnal.\n"
            "   - Habiskan waktu di alam, jalan-jalan santai.\n"
            "   - Main dengan hewan peliharaan atau bermain game santai.\n"
            "5. **Support System:**\n"
            "   - Curhat dengan teman, keluarga, atau orang terpercaya.\n"
            "   - Jangan ragu untuk mencari konseling kampus.\n"
            "   - Bergabung dengan komunitas atau club yang kamu sukai.\n"
            "   - Jika stres terus berlanjut, konsultasi dengan psikolog profesional."
        )

    # Topik Percaya Diri & Takut Gagal
    if any(word in lower_text for word in ['percaya diri', 'takut gagal', 'gugup', 'nervous', 'anxiety', 'takut', 'rasa takut']):
        return (
            "Cara membangun percaya diri dan mengatasi rasa takut gagal:\n"
            "1. **Ubah Mindset:**\n"
            "   - Gagal adalah pembelajaran, bukan akhir segalanya.\n"
            "   - Setiap expert pernah menjadi pemula.\n"
            "   - Fokus pada usaha dan proses, bukan hanya hasil.\n"
            "2. **Persiapan Matang:**\n"
            "   - Persiapan yang baik → confidence yang kuat.\n"
            "   - Latihan sebelum presentasi atau ujian penting.\n"
            "   - Tahu materi dengan baik menghilangkan nervous.\n"
            "3. **Aksi Nyata:**\n"
            "   - Mulai dari hal kecil, tingkatkan secara bertahap.\n"
            "   - Ambil kesempatan berbicara di depan umum.\n"
            "   - Ikuti kegiatan yang challenging untuk diri sendiri.\n"
            "   - Rayakan setiap pencapaian kecil.\n"
            "4. **Self-Talk Positif:**\n"
            "   - Bilang pada diri sendiri: \"Saya bisa\" bukan \"Saya tidak bisa\".\n"
            "   - Visualisasi kesuksesan sebelum melakukan hal penting.\n"
            "   - Hindari pikiran negatif dan cemas berlebihan.\n"
            "5. **Kenali Kelebihan Diri:**\n"
            "   - Tuliskan 5 hal yang kamu kuasai atau cukup baik.\n"
            "   - Ingatkan diri akan pencapaian masa lalu.\n"
            "   - Jangan bandingkan diri dengan orang lain."
        )

    # Topik Tugas Kelompok
    if any(word in lower_text for word in ['tugas kelompok', 'group project', 'tim', 'kelompok', 'kerjasama']):
        return (
            "Tips sukses mengerjakan tugas kelompok:\n"
            "1. **Pembagian Tugas Adil:**\n"
            "   - Bagi tugas sesuai kemampuan dan minat anggota.\n"
            "   - Pastikan semua orang tahu perannya.\n"
            "   - Dokumentasikan siapa yang mengerjakan apa.\n"
            "2. **Komunikasi Efektif:**\n"
            "   - Buat grup chat atau meeting rutin untuk update.\n"
            "   - Dengarkan ide semua orang, tidak ada yang dipukuli.\n"
            "   - Tepat waktu dalam komunikasi dan respons.\n"
            "3. **Koordinasi & Timeline:**\n"
            "   - Buat timeline dengan milestone yang jelas.\n"
            "   - Kumpulkan progress 2-3 hari sebelum deadline.\n"
            "   - Pastikan ada waktu untuk review dan refinement.\n"
            "4. **Mengatasi Konflik:**\n"
            "   - Bicarakan masalah dengan baik-baik, jangan emosi.\n"
            "   - Cari solusi win-win untuk semua pihak.\n"
            "   - Melibatkan dosen jika konflik tidak bisa diselesaikan.\n"
            "5. **Hasil Terbaik:**\n"
            "   - Pastikan pekerjaan rapi dan presentasi bagus.\n"
            "   - Semua anggota sebaiknya menguasai seluruh materi.\n"
            "   - Latihan presentasi bersama sebelumnya."
        )

    # Topik Tidur & Istirahat
    if any(word in lower_text for word in ['tidur', 'istirahat', 'break', 'relaksasi', 'susah tidur', 'insomnia']):
        return (
            "Cara tidur nyenyak dan istirahat yang berkualitas:\n"
            "1. **Rutinitas Tidur yang Konsisten:**\n"
            "   - Tidur dan bangun di jam yang sama setiap hari.\n"
            "   - Berikan sinyal ke tubuh bahwa saatnya tidur.\n"
            "   - Minimal 7-8 jam per malam untuk mahasiswa.\n"
            "2. **Persiapan Sebelum Tidur (30 menit):**\n"
            "   - Hindari gadget/screen (cahaya biru mengganggu tidur).\n"
            "   - Baca buku atau dengarkan podcast santai.\n"
            "   - Mandi air hangat atau stretching ringan.\n"
            "   - Hindari kopi, teh, atau minuman berkafein 4 jam sebelum tidur.\n"
            "3. **Lingkungan Tidur Ideal:**\n"
            "   - Kamar gelap, sejuk (16-19°C ideal), dan sunyi.\n"
            "   - Kasur dan bantal yang nyaman dan berkualitas.\n"
            "   - Gunakan white noise jika kamar terlalu bising.\n"
            "4. **Hindari Kebiasaan Buruk:**\n"
            "   - Jangan tidur sambil membawa ponsel.\n"
            "   - Jangan nonton TV atau kerja di tempat tidur.\n"
            "   - Hindari alkohol dan merokok sebelum tidur.\n"
            "5. **Jika Tetap Insomnia:**\n"
            "   - Coba teknik relaksasi (breathing, muscle tension).\n"
            "   - Bangun dan lakukan aktivitas santai, jangan bersikeras tidur.\n"
            "   - Konsultasi dokter jika masalah berlanjut."
        )

    # Topik Kesehatan Fisik
    if any(word in lower_text for word in ['kesehatan', 'olahraga', 'sehat', 'fitness', 'gym', 'jasmani']):
        return (
            "Tips menjaga kesehatan fisik sebagai mahasiswa sibuk:\n"
            "1. **Olahraga Rutin:**\n"
            "   - Target minimal 150 menit per minggu (cardio) + strength training.\n"
            "   - Bisa dimulai dari 30 menit/hari, 3-5 hari/minggu.\n"
            "   - Pilih olahraga yang kamu sukai agar sustainable.\n"
            "   - Bisa jogging, cycling, gym, futsal, yoga, atau olahraga favorit lain.\n"
            "2. **Nutrisi Seimbang:**\n"
            "   - Makan 3x sehari dengan porsi seimbang (karbohidrat, protein, lemak).\n"
            "   - Konsumsi buah dan sayuran minimal 2-3 porsi per hari.\n"
            "   - Minum air putih cukup (8 gelas per hari atau lebih).\n"
            "   - Hindari junk food dan minuman bersoda berlebihan.\n"
            "3. **Pencegahan Penyakit:**\n"
            "   - Istirahat cukup untuk jaga imunitas.\n"
            "   - Cuci tangan secara rutin, terutama sebelum makan.\n"
            "   - Jangan berbagi peralatan makan/minum dengan orang lain.\n"
            "   - Vaksinasi sesuai jadwal yang direkomendasikan.\n"
            "4. **Stress Management:**\n"
            "   - Stress yang berlebihan bisa turunkan imunitas.\n"
            "   - Lakukan aktivitas yang membuat rileks dan bahagia.\n"
            "   - Curhat dan minta dukungan ketika merasa tertekan.\n"
            "5. **Check-up Kesehatan:**\n"
            "   - Lakukan medical check-up minimal 1x per tahun.\n"
            "   - Jangan abaikan gejala sakit, segera ke dokter.\n"
            "   - Gunakan fasilitas kesehatan di kampus jika tersedia."
        )

    # Topik Presentasi
    if 'presentasi' in lower_text or 'pemaparan' in lower_text or 'berbicara' in lower_text:
        return (
            "Tips presentasi yang powerful dan berkesan:\n"
            "1. **Persiapan Materi:**\n"
            "   - Kuasai materi dengan sangat baik.\n"
            "   - Buat outline/struktur presentasi yang jelas.\n"
            "   - Siapkan slide ringkas dengan visual menarik.\n"
            "2. **Desain Slide:**\n"
            "   - Jangan terlalu banyak teks, maksimal 3-5 baris per slide.\n"
            "   - Gunakan font besar dan mudah dibaca (minimal 18pt).\n"
            "   - Pilih warna kontras yang enak dipandang.\n"
            "   - Tambahkan gambar, grafik, atau video relevan.\n"
            "   - Konsisten dengan template dan layout.\n"
            "3. **Praktik Sebelumnya:**\n"
            "   - Rehearsal minimal 2-3 kali sebelum hari H.\n"
            "   - Atur timing agar sesuai dengan alokasi waktu.\n"
            "   - Minta feedback dari teman atau mentor.\n"
            "4. **Saat Presentasi:**\n"
            "   - Datang lebih awal, cek teknis dan koneksi.\n"
            "   - Berdiri tegak, buat kontak mata dengan audiens.\n"
            "   - Berbicara dengan volume cukup dan intonasi bervariasi.\n"
            "   - Gerak-gerik alami, jangan awkward atau terlalu banyak.\n"
            "   - Jeda sebentar untuk biarkan info tercerna.\n"
            "5. **Interaksi dengan Audiens:**\n"
            "   - Ajukan pertanyaan untuk libatkan audiens.\n"
            "   - Dengarkan dengan baik pertanyaan dari penonton.\n"
            "   - Jawab pertanyaan dengan percaya diri dan ringkas.\n"
            "   - Jika tidak tahu, jujur katakan akan cari tahu."
        )

    # Topik CV & Resume
    if any(word in lower_text for word in ['cv', 'curriculum vitae', 'resume', 'daftar riwayat hidup']):
        return (
            "Cara membuat CV yang menarik dan profesional:\n"
            "1. **Struktur CV yang Baik:**\n"
            "   - Data Pribadi: Nama, nomor telepon, email, lokasi\n"
            "   - Ringkasan Profil: 2-3 baris tentang diri dan keahlian\n"
            "   - Pengalaman Kerja/Magang: Tulis kronologis dari terbaru\n"
            "   - Pendidikan: Sekolah/universitas dan IPK (jika ≥3.5)\n"
            "   - Keahlian: Skill teknis, bahasa, sertifikasi\n"
            "   - Aktivitas & Penghargaan: Organisasi, achievement\n"
            "2. **Tips Penulisan:**\n"
            "   - Gunakan bahasa ringkas dan action verbs (bukan passive).\n"
            "   - Cantumkan pencapaian & impact, bukan hanya deskripsi tugas.\n"
            "   - CV sebaiknya 1 halaman saja (max 2 untuk experienced).\n"
            "   - Gunakan format yang rapi, consistent, dan mudah dibaca.\n"
            "3. **Konten yang Relevan:**\n"
            "   - Sesuaikan dengan job description yang dilamar.\n"
            "   - Highlight skill yang match dengan posisi.\n"
            "   - Prioritaskan pengalaman paling relevan & terbaru.\n"
            "   - Hindari informasi yang tidak perlu (foto, status, agama).\n"
            "4. **Desain & Formatting:**\n"
            "   - Pilih font profesional (Arial, Calibri, Times New Roman).\n"
            "   - Gunakan ukuran font 10-12pt.\n"
            "   - Margin 0.5-1 inch di semua sisi.\n"
            "   - Warna minimal, sebaiknya hitam putih saja.\n"
            "   - Save dengan format PDF untuk konsistensi.\n"
            "5. **Proofreading & Review:**\n"
            "   - Cek typo, grammar, dan spelling dengan teliti.\n"
            "   - Minta teman atau mentor review CV kamu.\n"
            "   - Pastikan informasi akurat dan tidak ada kebohongan."
        )

    # Topik Referensi & Jurnal
    if any(word in lower_text for word in ['referensi', 'jurnal', 'artikel', 'sumber', 'literatur', 'penelitian']):
        return (
            "Cara mencari dan menggunakan referensi yang baik:\n"
            "1. **Sumber Referensi yang Valid:**\n"
            "   - Jurnal ilmiah terindeks (Google Scholar, Scopus, Web of Science)\n"
            "   - Buku dari penerbit terpercaya dan penulis expert\n"
            "   - Tesis/disertasi dari universitas terkenal\n"
            "   - Website resmi organisasi/institusi terkait\n"
            "   - Hindari Wikipedia dan blog asal-asalan untuk akademik serius\n"
            "2. **Cara Mencari Referensi:**\n"
            "   - Gunakan Google Scholar (scholar.google.com)\n"
            "   - Cari di perpustakaan kampus (online atau offline)\n"
            "   - Database ResearchGate, Academia.edu\n"
            "   - Tanya dosen atau librarian di kampus\n"
            "   - Cari di reference list dari paper/jurnal yang relevan\n"
            "3. **Evaluasi Kualitas Referensi:**\n"
            "   - Cek credibility author dan publikasi\n"
            "   - Lihat tahun publikasi (lebih baru biasanya lebih baik)\n"
            "   - Lihat citation count dan impact factor\n"
            "   - Baca abstract untuk pastikan relevan dengan topik\n"
            "4. **Cara Menggunakan Referensi:**\n"
            "   - Sitasi dengan benar menggunakan format (APA, MLA, Chicago)\n"
            "   - Tulis paraphrase dan blockquote dengan tepat\n"
            "   - Hindari plagiarism—selalu cantumkan sumber\n"
            "   - Buat daftar pustaka lengkap di akhir karya\n"
            "5. **Tools Bantu:**\n"
            "   - Gunakan Mendeley, Zotero, atau EndNote untuk manage referensi\n"
            "   - Tools ini otomatis format sitasi sesuai style yang dipilih\n"
            "   - Hemat waktu dan kurangi kesalahan penulisan sitasi"
        )

    return None


def get_response(user_input):
    """Generate response with NLP processing stages"""
    if not user_input:
        return "Silakan ketik pertanyaan atau pilih topik dari menu."

    text = user_input.lower().strip()
    logger.info(f"Processing: {text[:50]}...")

    # Stage 1: Small talk and greetings
    logger.info("→ Stage 1: Checking greetings")
    if text in {'halo', 'hai', 'hi', 'assalamualaikum', 'selamat pagi', 'selamat siang', 'selamat malam'}:
        logger.info("✓ Matched greeting")
        return (
            "Halo! Saya AkademiBot, asisten virtual kamu. "
            "Saya siap membantu seputar akademik, beasiswa, organisasi, dan kehidupan kampus."
        )

    if 'apa kabar' in text or 'bagaimana kabarmu' in text:
        logger.info("✓ Matched small talk")
        return (
            "Saya baik, terima kasih! 😊\n"
            "Bagaimana saya bisa membantu kamu hari ini?"
        )

    if 'terima kasih' in text or 'makasih' in text or 'thanks' in text:
        logger.info("✓ Matched thanks")
        return "Sama-sama! Kalau masih ada pertanyaan, tinggal ketik lagi ya."

    # Stage 2: Direct intent matching
    logger.info("→ Stage 2: Checking direct intent match")
    if text in intent_answers:
        logger.info(f"✓ Direct match: {text}")
        return intent_answers[text]

    normalized_text = normalize(text)
    if normalized_text in question_map:
        logger.info(f"✓ Exact normalized match: {normalized_text}")
        return question_map[normalized_text]

    if 'menu' in text or 'help' in text or 'bantuan' in text:
        logger.info("✓ Menu requested")
        return intent_answers['menu']

    if 'event' in text or 'acara' in text or 'seminar' in text or 'workshop' in text or 'lomba' in text:
        logger.info("✓ Event information requested")
        return f"Berikut event akademik terdekat:\n{format_event_list()}"

    if 'beasiswa' in text:
        logger.info("✓ Scholarship information requested")
        return intent_answers['beasiswa']

    if 'organisasi' in text or 'organisasi kampus' in text:
        logger.info("✓ Organization information requested")
        return intent_answers['organisasi']

    if 'motivasi' in text or 'semangat' in text:
        logger.info("✓ Motivation requested")
        return intent_answers['motivasi']

    if 'curhat' in text or 'stres' in text or 'gundah' in text or 'patah hati' in text:
        logger.info("✓ Support request")
        return intent_answers['curhat']

    # Stage 3: Database similarity matching
    logger.info("→ Stage 3: Searching database")
    if question_tokens:
        best_idx, best_score = find_best_match(text)
        if best_idx is not None and best_score >= 0.25:
            logger.info(f"✓ Database match found: score={best_score:.2f}")
            answer = qa_pairs[best_idx]['answer']
            if best_score < 0.55:
                return (
                    "Saya menemukan jawaban yang paling relevan dari database:\n\n"
                    f"{answer}\n\n"
                    "Jika jawaban ini kurang tepat, coba ulangi pertanyaan dengan kata kunci lain."
                )
            return answer

    # Stage 4: Intent keyword inference
    logger.info("→ Stage 4: Inferring intent from keywords")
    intent_key = infer_intent_key(text)
    if intent_key:
        answer = get_intent_answer(intent_key)
        if answer:
            logger.info(f"✓ Intent keyword match: {intent_key}")
            return answer

    # Stage 5: Generic answer generation
    logger.info("→ Stage 5: Generating generic answer")
    generic = generate_generic_answer(text)
    if generic:
        logger.info("✓ Generic answer generated")
        return generic

    # Stage 6: Similar questions fallback
    logger.info("→ Stage 6: Finding similar questions")
    similar = find_similar_questions(text, top_n=1)
    if similar:
        score, similar_question, similar_idx = similar[0]
        logger.info(f"✓ Similar question found: score={score:.2f}")
        answer = qa_pairs[similar_idx]['answer']
        return (
            f"Mungkin maksud kamu: \"{similar_question}\".\n\n"
            f"Jawabannya:\n{answer}\n\n"
            "Jika belum cocok, coba kata lain atau pilih topik dari 'menu'."
        )

    logger.info("⚠ No suitable answer found - using fallback")
    return (
        "Maaf, saya belum bisa menjawab dengan tepat.\n"
        "Coba ketik 'menu' untuk melihat daftar topik yang bisa saya bantu, atau tanyakan dengan kata kunci lain."
    )



@app.route('/')
def index():
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages with enhanced response"""
    user_message = request.json.get('message', '')
    timestamp = datetime.now().strftime('%H:%M')
    
    logger.info(f"[CHAT] User: {user_message[:50]}...")
    bot_response = get_response(user_message)
    logger.info(f"[CHAT] Response sent successfully")

    chat_history.append({
        'role': 'user',
        'message': user_message,
        'time': timestamp,
    })
    chat_history.append({
        'role': 'bot',
        'message': bot_response,
        'time': timestamp,
    })

    return jsonify({
        'response': bot_response,
        'time': timestamp,
        'status': 'success'
    })


@app.route('/history')
def history():
    return jsonify(chat_history)


@app.route('/clear', methods=['POST'])
def clear():
    """Clear chat history"""
    chat_history.clear()
    logger.info("[SYSTEM] Chat history cleared")
    return jsonify({'status': 'ok'})


qa_pairs.extend(load_dataset(DATASET_PATH))
build_vector_store()
update_question_map()

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info(f"🚀 Starting AkademiBot")
    logger.info(f"📚 Loaded {len(qa_pairs)} Q&A pairs from database")
    logger.info(f"🔧 Running on: http://0.0.0.0:5001")
    logger.info("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=False)
