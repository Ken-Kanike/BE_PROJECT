"""
00_install.py
=============
Run this FIRST on Google Colab before anything else.
Copy-paste into a Colab cell and run.

For Colab:
  !python data_pipeline/00_install.py
OR just paste the pip install lines into a cell.
"""

import subprocess, sys

PACKAGES = [
    # Core ML
    "torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118",
    # HuggingFace ecosystem (streaming support — no full download needed)
    "transformers>=4.40.0",
    "datasets>=2.18.0",
    "huggingface_hub>=0.22.0",
    # Tokenizer
    "sentencepiece>=0.2.0",
    "tokenizers>=0.19.0",
    # Fine-tuning
    "accelerate>=0.29.0",
    "peft>=0.10.0",
    "trl>=0.8.0",
    "bitsandbytes>=0.43.0",
    # Data processing
    "pandas>=2.0.0",
    "numpy>=1.24.0",
    "scikit-learn>=1.3.0",
    # Evaluation
    "rouge-score>=0.1.2",
    "sacrebleu>=2.4.0",
    # Language detection
    "langdetect>=1.0.9",
    "lingua-language-detector>=2.0.0",
    # Utils
    "tqdm>=4.66.0",
    "matplotlib>=3.7.0",
    "seaborn>=0.12.0",
    "python-dotenv>=1.0.0",
    # Translation (for augmenting Samanantar)
    "indic-transliteration>=2.3.0",
]

print("Installing packages...")
for pkg in PACKAGES:
    cmd = [sys.executable, "-m", "pip", "install", "-q"] + pkg.split()
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ⚠️  Failed: {pkg}")
        print(result.stderr[:200])
    else:
        print(f"  ✅ {pkg.split()[0]}")

print("\n✅ All packages installed!")
print("\nNext: Run 01_clean_csv.py")
