"""
app.py
Web Flask untuk klasifikasi kualitas daun sereh berbasis fuzzy logic.

Jalankan dengan:
    python app.py
Lalu buka di browser:
    http://127.0.0.1:5000
"""

import os
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename

from image_features import extract_features
from fuzzy_logic import klasifikasi_kualitas

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXT = {"png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "gambar" not in request.files:
        return redirect(url_for("index"))

    file = request.files["gambar"]

    if file.filename == "":
        return redirect(url_for("index"))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        # 1. Ekstraksi fitur dari gambar
        fitur = extract_features(filepath)

        # 2. Proses fuzzy logic
        hasil = klasifikasi_kualitas(
            kehijauan=fitur["kehijauan"],
            kekuningan=fitur["kekuningan"],
            brightness=fitur["brightness"],
        )

        return render_template(
            "result.html",
            filename=filename,
            fitur=fitur,
            hasil=hasil,
        )

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
