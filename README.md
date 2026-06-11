# Proyek Bab 7 - Continuous Improvement & DevOps

Repositori ini berisi implementasi kode praktikum dan laporan untuk Bab 7 tentang integrasi berkelanjutan (CI/CD) menggunakan Python, Pytest, Flake8, dan GitHub Actions.

## Struktur Repositori
* `calculator.py`: Berisi logika fungsi dasar penambahan dan pembagian.
* `tests/test_calculator.py`: Berisi pengujian unit menggunakan framework `pytest`.
* `requirements.txt`: Daftar pustaka dependensi proyek (`pytest`, `flake8`, `pytest-cov`).
* `check_security.py`: Skrip kustom untuk memproses hasil audit dependensi dan membatalkan pipeline jika terdapat kerentanan dengan tingkat keparahan tinggi (CVSS >= 7.0).
* `.github/workflows/ci.yml`: Alur kerja otomatisasi CI menggunakan GitHub Actions yang mencakup matrix testing Python 3.9–3.12, pemindaian keamanan, linting, dan validasi cakupan pengujian (minimum 80%).
* `LAPORAN_PRAKTIKUM_BAB_7.md`: Dokumen laporan lengkap beserta diagram alur pipeline dan jawaban latihan soal.

## Cara Menjalankan Secara Lokal

1. **Instal Dependensi:**
   ```bash
   pip install -r requirements.txt
   pip install pip-audit cvss
   ```

2. **Jalankan Pengujian Unit & Cakupan Kode (Coverage):**
   ```bash
   python -m pytest --cov=calculator --cov-report=term --cov-report=xml
   ```

3. **Jalankan Linting (Flake8):**
   ```bash
   flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
   flake8 . --count --exit-zero --max-complexity=10 --max-line-length=100 --statistics
   ```

4. **Jalankan Pemindaian Keamanan & Quality Gate:**
   ```bash
   pip-audit -f json -o audit.json
   python check_security.py
   ```
