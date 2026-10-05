"""
package_colab_data.py
=====================
Packages all cleaned, enriched, real-time, and generated datasets along with
the model code into a single ready-to-upload zip archive for Google Colab / Kaggle.

Output:
  slm/irctc_slm_training_data.zip

Run: python package_colab_data.py
"""

import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import zipfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = SCRIPT_DIR
ZIP_OUTPUT = os.path.join(SLM_ROOT, "irctc_slm_training_data.zip")

INCLUDE_DIRS = [
    "datasets",
    "data_pipeline",
    "tokenizer",
    "model",
    "training",
]

INCLUDE_FILES = [
    "requirements.txt",
    "COLAB_GUIDE.md",
    "colab_runner.py",
    "README.md",
    "ARCHITECTURE.md",
]

def main():
    print("=" * 60)
    print("📦 IRCTC-Query — Packaging Complete Training Data for Colab")
    print(f"   Target: {ZIP_OUTPUT}")
    print("=" * 60)

    total_files = 0
    with zipfile.ZipFile(ZIP_OUTPUT, "w", zipfile.ZIP_DEFLATED) as zf:
        # Add root files
        for fname in INCLUDE_FILES:
            fpath = os.path.join(SLM_ROOT, fname)
            if os.path.exists(fpath):
                zf.write(fpath, arcname=os.path.join("slm", fname))
                total_files += 1
                print(f"  📄 Added: {fname}")

        # Add directories
        for dname in INCLUDE_DIRS:
            dpath = os.path.join(SLM_ROOT, dname)
            if not os.path.exists(dpath):
                continue
            for root, _, files in os.walk(dpath):
                for f in files:
                    if f.endswith((".pyc", ".tmp", ".log")) or "__pycache__" in root:
                        continue
                    full_p = os.path.join(root, f)
                    rel_p = os.path.relpath(full_p, SLM_ROOT)
                    zf.write(full_p, arcname=os.path.join("slm", rel_p))
                    total_files += 1

    size_mb = os.path.getsize(ZIP_OUTPUT) / (1024 * 1024)
    print("\n" + "=" * 60)
    print(f"🎉 Packaging Complete!")
    print(f"   Archive:     {ZIP_OUTPUT}")
    print(f"   Total Files: {total_files}")
    print(f"   Size:        {size_mb:.2f} MB")
    print("=" * 60)
    print("\n💡 Your teammate can directly upload this ZIP to Google Drive / Colab and run:")
    print("   !unzip -q irctc_slm_training_data.zip")
    print("   %cd slm")
    print("   !python colab_runner.py --mode lora")

if __name__ == "__main__":
    main()
