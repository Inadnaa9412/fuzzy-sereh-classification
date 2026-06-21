"""
image_features.py
Modul untuk mengekstrak fitur visual dari gambar daun sereh:
- Kehijauan (0-100)
- Kekuningan (0-100)
- Brightness / Kecerahan (0-100)
"""

from PIL import Image
import colorsys


def _resize_image(img, max_size=200):
    """Resize gambar biar proses lebih cepat & ringan."""
    img.thumbnail((max_size, max_size))
    return img


def extract_features(image_path):
    """
    Baca gambar dari path, lalu kembalikan dict fitur:
    {
        "kehijauan": float (0-100),
        "kekuningan": float (0-100),
        "brightness": float (0-100)
    }
    """
    img = Image.open(image_path).convert("RGB")
    img = _resize_image(img)

    pixels = list(img.getdata())
    total = len(pixels)

    green_score = 0.0
    yellow_score = 0.0
    brightness_score = 0.0

    for (r, g, b) in pixels:
        # normalisasi ke 0-1
        r_n, g_n, b_n = r / 255.0, g / 255.0, b / 255.0

        # --- Brightness: rata-rata intensitas (rumus luminance sederhana) ---
        brightness = (0.299 * r_n + 0.587 * g_n + 0.114 * b_n)
        brightness_score += brightness

        # --- Konversi ke HSV untuk deteksi hue (warna) ---
        h, s, v = colorsys.rgb_to_hsv(r_n, g_n, b_n)
        hue_deg = h * 360  # 0-360 derajat

        # Hijau: hue sekitar 80-160 derajat, saturasi cukup
        if 70 <= hue_deg <= 170 and s > 0.15:
            green_score += 1

        # Kuning/coklat: hue sekitar 20-70 derajat (kuning ke oranye/coklat)
        elif 15 <= hue_deg < 70 and s > 0.10:
            yellow_score += 1

    kehijauan = (green_score / total) * 100
    kekuningan = (yellow_score / total) * 100
    brightness_pct = (brightness_score / total) * 100

    # batasi nilai supaya tetap 0-100
    kehijauan = max(0, min(100, kehijauan))
    kekuningan = max(0, min(100, kekuningan))
    brightness_pct = max(0, min(100, brightness_pct))

    return {
        "kehijauan": round(kehijauan, 2),
        "kekuningan": round(kekuningan, 2),
        "brightness": round(brightness_pct, 2),
    }
