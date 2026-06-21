"""
test_evaluation.py
Script untuk menguji sistem klasifikasi kualitas daun sereh terhadap
data ground truth, lalu menghitung accuracy, precision, recall, f1-score,
dan confusion matrix.

CARA PAKAI:
1. Siapkan folder gambar uji, misal: dataset_uji/
2. Siapkan file ground_truth.csv dengan format:
   nama_file,label
   daun1.jpg,Layak
   daun2.jpg,Kurang Layak
   daun3.jpg,Tidak Layak
   ...
3. Jalankan:
   python test_evaluation.py
"""

import csv
import os
from image_features import extract_features
from fuzzy_logic import klasifikasi_kualitas

DATASET_FOLDER = "dataset_uji"
GROUND_TRUTH_CSV = "ground_truth.csv"

LABELS = ["Layak", "Kurang Layak", "Tidak Layak"]


def load_ground_truth(csv_path):
    data = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append((row["nama_file"], row["label"].strip()))
    return data


def run_system(filepath):
    fitur = extract_features(filepath)
    hasil = klasifikasi_kualitas(
        kehijauan=fitur["kehijauan"],
        kekuningan=fitur["kekuningan"],
        brightness=fitur["brightness"],
    )
    return hasil["label"]


def build_confusion_matrix(pairs):
    """pairs = list of (ground_truth_label, predicted_label)"""
    matrix = {gt: {pred: 0 for pred in LABELS} for gt in LABELS}
    for gt, pred in pairs:
        matrix[gt][pred] += 1
    return matrix


def print_confusion_matrix(matrix):
    print("\nConfusion Matrix (baris = ground truth, kolom = prediksi sistem)")
    header = "Ground Truth \\ Prediksi".ljust(24) + "".join(l.ljust(16) for l in LABELS)
    print(header)
    for gt in LABELS:
        row = gt.ljust(24) + "".join(str(matrix[gt][pred]).ljust(16) for pred in LABELS)
        print(row)


def compute_metrics(matrix):
    total = sum(matrix[gt][pred] for gt in LABELS for pred in LABELS)
    correct = sum(matrix[l][l] for l in LABELS)
    accuracy = correct / total if total else 0

    print(f"\nTotal data uji : {total}")
    print(f"Prediksi benar : {correct}")
    print(f"Accuracy       : {accuracy:.2%}")

    print("\nMetrik per kelas:")
    print(f"{'Kelas':<16}{'Precision':<12}{'Recall':<12}{'F1-Score':<12}")

    f1_scores = []
    for label in LABELS:
        tp = matrix[label][label]
        fp = sum(matrix[gt][label] for gt in LABELS if gt != label)
        fn = sum(matrix[label][pred] for pred in LABELS if pred != label)

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0
        f1_scores.append(f1)

        print(f"{label:<16}{precision:<12.2%}{recall:<12.2%}{f1:<12.2%}")

    macro_f1 = sum(f1_scores) / len(f1_scores) if f1_scores else 0
    print(f"\nMacro-average F1-Score: {macro_f1:.2%}")

    return accuracy, macro_f1


def main():
    if not os.path.exists(GROUND_TRUTH_CSV):
        print(f"File '{GROUND_TRUTH_CSV}' tidak ditemukan. Buat dulu sesuai format di docstring.")
        return

    ground_truth = load_ground_truth(GROUND_TRUTH_CSV)
    pairs = []

    print(f"Menguji {len(ground_truth)} gambar...\n")
    for filename, gt_label in ground_truth:
        filepath = os.path.join(DATASET_FOLDER, filename)
        if not os.path.exists(filepath):
            print(f"  [SKIP] {filename} tidak ditemukan di folder {DATASET_FOLDER}")
            continue

        pred_label = run_system(filepath)
        status = "OK" if pred_label == gt_label else "SALAH"
        print(f"  {filename:<25} GT: {gt_label:<14} Prediksi: {pred_label:<14} [{status}]")
        pairs.append((gt_label, pred_label))

    matrix = build_confusion_matrix(pairs)
    print_confusion_matrix(matrix)
    compute_metrics(matrix)


if __name__ == "__main__":
    main()
