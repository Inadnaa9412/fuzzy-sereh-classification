"""
fuzzy_logic.py
Modul fuzzy logic untuk klasifikasi kualitas daun sereh.

Input  : kehijauan, kekuningan, brightness (masing-masing 0-100)
Output : skor (0-100) dan label ("Layak" / "Kurang Layak" / "Tidak Layak")

Menggunakan metode Mamdani sederhana dengan defuzzifikasi
weighted average (centroid sederhana berbasis representative point).
"""


# ---------- 1. FUNGSI KEANGGOTAAN (MEMBERSHIP FUNCTIONS) ----------

def tri(x, a, b, c):
    """Fungsi keanggotaan segitiga umum: naik dari a-b, turun dari b-c."""
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    if b < x < c:
        return (c - x) / (c - b)
    return 0.0


def low_shape(x):
    """Bentuk 'rendah/gelap': 0->1, 25->1, 50->0 (trapesium turun)."""
    if x <= 25:
        return 1.0
    if 25 < x < 50:
        return (50 - x) / 25
    return 0.0


def mid_shape(x):
    """Bentuk 'sedang': segitiga 25-50-75."""
    return tri(x, 25, 50, 75)


def high_shape(x):
    """Bentuk 'tinggi/terang': 50->0, 75->1, 100->1 (trapesium naik)."""
    if x >= 75:
        return 1.0
    if 50 < x < 75:
        return (x - 50) / 25
    return 0.0


# ---------- 2. FUZZIFIKASI ----------

def fuzzify(value):
    """Kembalikan derajat keanggotaan rendah/sedang/tinggi untuk satu nilai."""
    return {
        "rendah": low_shape(value),
        "sedang": mid_shape(value),
        "tinggi": high_shape(value),
    }


# ---------- 3. RULE BASE ----------
# Format: (kehijauan, kekuningan, brightness) -> output
RULES = [
    ("tinggi", "rendah", "tinggi", "layak"),          # R1 (terang)
    ("tinggi", "rendah", "sedang", "layak"),          # R2
    ("tinggi", "sedang", "tinggi", "kurang_layak"),   # R3
    ("sedang", "rendah", "tinggi", "kurang_layak"),   # R4
    ("sedang", "sedang", "sedang", "kurang_layak"),   # R5
    ("tinggi", "sedang", "sedang", "kurang_layak"),   # R6
    ("sedang", "rendah", "sedang", "kurang_layak"),   # R7
    ("sedang", "sedang", "tinggi", "kurang_layak"),   # R8
    ("rendah", "tinggi", "rendah", "tidak_layak"),    # R9 (gelap)
    ("rendah", "tinggi", "sedang", "tidak_layak"),    # R10
    ("rendah", "sedang", "rendah", "tidak_layak"),    # R11
    ("sedang", "tinggi", "rendah", "tidak_layak"),    # R12
    ("rendah", "tinggi", "tinggi", "tidak_layak"),    # R13
    ("rendah", "rendah", "rendah", "kurang_layak"),   # R14
]

# Titik representatif tiap kategori output untuk defuzzifikasi
OUTPUT_REPRESENTATIVE = {
    "tidak_layak": 20,    # mewakili himpunan 0-25-50
    "kurang_layak": 50,   # mewakili himpunan 25-50-75
    "layak": 85,          # mewakili himpunan 50-75-100
}

# Catatan: untuk brightness, "rendah" pada fuzzify() = gelap, "tinggi" = terang.
# Jadi rule di atas memakai rendah/sedang/tinggi yang sama maknanya dengan
# gelap/sedang/terang pada brightness.


# ---------- 4. EVALUASI RULE (INFERENSI) ----------

def evaluate_rules(hijau_fuzzy, kuning_fuzzy, bright_fuzzy):
    """
    Hitung kekuatan (fire strength) tiap rule menggunakan operator MIN,
    lalu kembalikan list (kekuatan, output_kategori).
    """
    results = []
    for hijau_kat, kuning_kat, bright_kat, output_kat in RULES:
        strength = min(
            hijau_fuzzy[hijau_kat],
            kuning_fuzzy[kuning_kat],
            bright_fuzzy[bright_kat],
        )
        if strength > 0:
            results.append((strength, output_kat))
    return results


# ---------- 5. DEFUZZIFIKASI (WEIGHTED AVERAGE) ----------

def defuzzify(rule_results):
    """
    Gabungkan semua rule yang aktif jadi satu skor akhir (0-100)
    menggunakan rata-rata berbobot (weighted average / mean of maxima
    sederhana).
    """
    if not rule_results:
        return 0.0  # tidak ada rule aktif -> default minimum

    numerator = 0.0
    denominator = 0.0
    for strength, output_kat in rule_results:
        rep = OUTPUT_REPRESENTATIVE[output_kat]
        numerator += strength * rep
        denominator += strength

    if denominator == 0:
        return 0.0

    return numerator / denominator


# ---------- 6. LABEL AKHIR ----------

def label_from_score(score):
    if score <= 40:
        return "Tidak Layak"
    elif score <= 70:
        return "Kurang Layak"
    else:
        return "Layak"


# ---------- 7. FUNGSI UTAMA (DIPANGGIL DARI app.py) ----------

def klasifikasi_kualitas(kehijauan, kekuningan, brightness):
    """
    Input  : nilai kehijauan, kekuningan, brightness (0-100)
    Output : dict {
        "skor": float,
        "label": str,
        "detail_fuzzifikasi": {...},
        "rule_aktif": [...]
    }
    """
    hijau_fuzzy = fuzzify(kehijauan)
    kuning_fuzzy = fuzzify(kekuningan)
    bright_fuzzy = fuzzify(brightness)

    rule_results = evaluate_rules(hijau_fuzzy, kuning_fuzzy, bright_fuzzy)
    skor = defuzzify(rule_results)
    label = label_from_score(skor)

    return {
        "skor": round(skor, 2),
        "label": label,
        "detail_fuzzifikasi": {
            "kehijauan": hijau_fuzzy,
            "kekuningan": kuning_fuzzy,
            "brightness": bright_fuzzy,
        },
        "rule_aktif": [
            {"kekuatan": round(s, 3), "output": o} for s, o in rule_results
        ],
    }


# ---------- TES MANDIRI (jalankan langsung: python fuzzy_logic.py) ----------
if __name__ == "__main__":
    hasil = klasifikasi_kualitas(kehijauan=78, kekuningan=20, brightness=67)
    print(hasil)
