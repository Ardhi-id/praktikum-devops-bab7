# LAPORAN PRAKTIKUM
## BAB 7 – CONTINUOUS IMPROVEMENT & DEVOPS

**NAMA:** [Nama Mahasiswa]  
**NIM:** [NIM Mahasiswa]  
**MATA KULIAH:** Penjaminan Mutu Perangkat Lunak / Rekayasa Perangkat Lunak  

---

### 1. Tujuan & Rancangan Pipeline CI/CD

#### A. Tujuan Praktikum
1. Mahasiswa memahami pentingnya integrasi berkelanjutan (Continuous Integration) dan DevOps dalam menjaga kualitas perangkat lunak.
2. Mahasiswa mampu merancang dan menerapkan pipeline CI menggunakan GitHub Actions untuk melakukan pengujian otomatis (*unit testing*), pemantauan kualitas kode (*linting*), pengujian cakupan kode (*code coverage*), serta pemindaian keamanan (*security scan*).
3. Mahasiswa mampu menerapkan konsep *Quality Gate* secara otomatis untuk menolak kode yang tidak memenuhi standar kualitas minimum.

#### B. Rancangan Alur Pipeline CI
Rancangan alur pipeline CI yang diimplementasikan untuk proyek kalkulator Python ini didefinisikan dalam berkas `.github/workflows/ci.yml`. Pipeline berjalan setiap kali terjadi peristiwa *push* atau *pull request* ke branch `main`.

Berikut adalah visualisasi alur pipeline menggunakan diagram Mermaid:

```mermaid
flowchart TD
    Start([Push / PR ke main]) --> Checkout[1. Checkout Code]
    Checkout --> SetupPython[2. Set up Python Matrix: 3.9, 3.10, 3.11, 3.12]
    SetupPython --> InstallDeps[3. Install Dependencies & Tools]
    InstallDeps --> SecurityScan[4. Security Scan: pip-audit]
    SecurityScan --> QualityGateSec{Vulnerability >= High?}
    
    QualityGateSec -- Ya -- FailSec([Pipeline Gagal])
    QualityGateSec -- Tidak -- Lint[5. Code Linting: flake8]
    
    Lint --> QualityGateLint{Ada Lint Error?}
    QualityGateLint -- Ya -- FailLint([Pipeline Gagal])
    QualityGateLint -- Tidak -- RunTests[6. Run Tests & Coverage: pytest]
    
    RunTests --> QualityGateCov{Coverage >= 80%?}
    QualityGateCov -- Tidak -- FailCov([Pipeline Gagal])
    QualityGateCov -- Ya -- Success([Pipeline Sukses / Ready to Merge])
```

---

### 2. Tangkapan Layar Hasil Job (Placeholders)

Sesuai instruksi praktikum, di bawah ini merupakan tempat penampung (*placeholder*) tangkapan layar untuk laporan:

#### A. Skenario Sukses (Seluruh Tahapan Lolos)
*Pada skenario ini, kode tidak memiliki lint error, coverage mencapai 100%, dan tidak ditemukan kerentanan keamanan.*

```
+-------------------------------------------------------------------------+
| [SCREENSHOT_CI_SUCCESS_PLACEHOLDER]                                     |
|                                                                         |
| GitHub Actions > Run #12 (Commit: "feat: add basic calculator")          |
| Status: SUCCESS  (Green Checkmark)                                      |
|                                                                         |
| - Set up Python 3.11 ......................................... (0.5s)   |
| - Install dependencies ....................................... (3.2s)   |
| - Security Scan (pip-audit) .................................. (1.8s)   |
| - Enforce Security Threshold ................................. (0.2s)   |
|   > [SECURITY PASS] No High or Critical vulnerabilities found.           |
| - Lint (flake8) .............................................. (0.4s)   |
| - Test with coverage ......................................... (0.8s)   |
|   > calculator.py 100%                                                  |
| - Enforce coverage threshold (80%) ........................... (0.1s)   |
|   > Coverage: 100.00% >= 80%                                            |
+-------------------------------------------------------------------------+
```

#### B. Skenario Gagal – Lint Error (Quality Gate Terbuka)
*Pada skenario ini, terdapat pelanggaran standar penulisan kode PEP8 (misal spasi berlebih atau variabel tidak digunakan).*

```
+-------------------------------------------------------------------------+
| [SCREENSHOT_CI_FAILURE_LINT_PLACEHOLDER]                                |
|                                                                         |
| GitHub Actions > Run #13 (Commit: "fix: add spacing changes")           |
| Status: FAILED  (Red Crossmark)                                         |
|                                                                         |
| - Lint (flake8) .............................................. (FAILED) |
|   > ./calculator.py:4:5: E303 too many blank lines (3)                  |
|   > ./calculator.py:8:1: F841 local variable 'unused_var' is assigned   |
|   > Error: Process completed with exit code 1.                          |
+-------------------------------------------------------------------------+
```

#### C. Skenario Gagal – Coverage di Bawah Batas Minimal (< 80%)
*Pada skenario ini, fungsi baru ditambahkan tetapi pengujian unit tidak diperbarui sehingga coverage turun.*

```
+-------------------------------------------------------------------------+
| [SCREENSHOT_CI_FAILURE_COVERAGE_PLACEHOLDER]                            |
|                                                                         |
| GitHub Actions > Run #14 (Commit: "feat: add multiply function")        |
| Status: FAILED  (Red Crossmark)                                         |
|                                                                         |
| - Test with coverage ......................................... (0.8s)   |
|   > calculator.py: 66%                                                  |
| - Enforce coverage threshold (80%) ........................... (FAILED) |
|   > Coverage: 66.67%                                                    |
|   > AssertionError: Coverage 66.67% < 80% threshold                     |
|   > Error: Process completed with exit code 1.                          |
+-------------------------------------------------------------------------+
```

#### D. Skenario Gagal – Kerentanan Keamanan Ditemukan (High Vulnerability)
*Pada skenario ini, pustaka luar yang diinstal memiliki celah keamanan tingkat tinggi (High/Critical).*

```
+-------------------------------------------------------------------------+
| [SCREENSHOT_CI_FAILURE_SECURITY_PLACEHOLDER]                            |
|                                                                         |
| GitHub Actions > Run #15 (Commit: "dependency: add vulnerable-pkg")     |
| Status: FAILED  (Red Crossmark)                                         |
|                                                                         |
| - Enforce Security Threshold (Fail on High/Critical) ......... (FAILED) |
|   > Checking severity of vulnerability PYSEC-2023-XX...                 |
|   > Vulnerability PYSEC-2023-XX has CVSS base score: 9.8                |
|   > [SECURITY FAIL] High or Critical vulnerabilities found:              |
|   > - vulnerable-pkg@1.0.0 - PYSEC-2023-XX (Score: 9.8)                 |
|   > Error: Process completed with exit code 1.                          |
+-------------------------------------------------------------------------+
```

---

### 3. Analisis Pipeline CI/CD

#### A. Identifikasi Bottleneck Waktu (Hambatan Kinerja)
Berdasarkan eksekusi pipeline secara berulang, beberapa tahapan yang menjadi penyumbang terbesar waktu eksekusi adalah:
1. **Instalasi Dependensi (`pip install`):** Mengunduh dan menginstal pustaka dari PyPI pada lingkungan kosong memerlukan waktu yang cukup lama. Langkah pencegahan yang digunakan adalah memanfaatkan fitur **caching** GitHub Actions (`cache: 'pip'`) sehingga dependensi yang tidak berubah tidak perlu diunduh ulang pada eksekusi berikutnya.
2. **Kueri API Eksternal (`pip-audit` & OSV API):** Proses pencarian kerentanan keamanan memerlukan waktu karena harus mencocokkan hash paket dan meminta detail tingkat kerentanan dari API OSV. Jika API eksternal sedang mengalami kemacetan, proses pemindaian dapat melambat.

#### B. Sumber Kesalahan yang Sering Muncul (*Common Errors*)
1. **Linting Errors (PEP 8):** Gaya penulisan kode yang tidak konsisten (misal jumlah baris kosong, whitespace, atau impor yang tidak digunakan). Ini paling sering menggagalkan build karena linting sangat sensitif.
2. **Lupa Menulis Unit Test:** Pengembang sering kali berfokus menambahkan fitur baru tetapi lupa menambahkan kasus uji terkait di folder `tests/`, yang secara otomatis memicu kegagalan pada tahap *Quality Gate Coverage*.
3. **Kesalahan Versi Dependensi (Dependency Mismatch):** Versi pustaka tertentu yang diinstal secara tidak sengaja tidak kompatibel dengan salah satu versi Python yang diuji pada *matrix testing* (misal fitur Python 3.12 yang dijalankan pada lingkungan Python 3.9).

---

### 4. Kesimpulan & Saran Peningkatan

#### A. Kesimpulan
Penerapan CI/CD dengan GitHub Actions pada praktikum ini berhasil mengotomatiskan proses penjaminan mutu. Dengan adanya *quality gate* (linting, minimal coverage 80%, dan nihil kerentanan High), integritas kode di branch utama (`main`) dapat terjamin secara konsisten sebelum masuk ke tahap rilis. DevOps mengubah penjaminan mutu dari proses manual yang rentan salah menjadi prosedur otomatis yang objektif dan cepat.

#### B. Saran Peningkatan Selanjutnya
1. **Matrix Testing Optimal:** Menjalankan pengujian paralel lintas sistem operasi (misal Ubuntu, Windows, macOS) di samping lintas versi Python untuk memastikan portabilitas penuh.
2. **Optimasi Kecepatan Eksekusi (Pip Cache & Parallel Jobs):** Mengatur alur kerja agar langkah linting dan pengujian unit berjalan secara paralel (paralel job) alih-alih berurutan, guna meminimalkan durasi umpan balik ke pengembang.
3. **Pemberitahuan Otomatis (Slack/Discord Notification):** Mengintegrasikan status pipeline ke saluran komunikasi tim agar kegagalan dapat segera ditindaklanjuti.

---

### 5. Jawaban Latihan Soal BAB 7

#### Soal 1
*Jelaskan perbedaan CI, CD (Delivery), dan CD (Deployment) beserta konsekuensinya pada kontrol rilis.*

**Jawaban:**
* **Continuous Integration (CI):**
  * **Definisi:** Praktik mengintegrasikan kode baru ke repositori utama sesering mungkin (biasanya beberapa kali sehari), yang langsung diikuti oleh build dan tes otomatis untuk mendeteksi integrasi eror sedini mungkin.
  * **Kontrol Rilis:** Sepenuhnya manual. Kode yang berhasil diuji hanya diamankan di repositori; tidak ada jaminan bahwa sistem siap dirilis secara instan ke lingkungan luar.
* **Continuous Delivery (CD):**
  * **Definisi:** Tahapan lanjutan dari CI di mana setiap perubahan yang lolos uji secara otomatis dibangun (*built*) dan dikemas menjadi artifak rilis (seperti kontainer Docker atau arsip zip) sehingga aplikasi selalu berada dalam kondisi siap dideploy ke produksi kapan saja.
  * **Kontrol Rilis:** Semi-otomatis. Pendeployan akhir ke lingkungan produksi memerlukan keputusan bisnis atau persetujuan manual (*manual gate*). Ini memberi kontrol penuh kepada pihak manajemen rilis untuk menentukan waktu peluncuran.
* **Continuous Deployment (CD):**
  * **Definisi:** Proses otomatisasi penuh tanpa intervensi manusia, di mana setiap perubahan kode yang lolos dari seluruh rangkaian pengujian kualitas langsung dideploy secara otomatis ke lingkungan produksi.
  * **Kontrol Rilis:** Sepenuhnya otomatis. Keputusan rilis diambil alih oleh keandalan pipeline uji. Rilis menjadi sangat cepat tetapi menuntut perlindungan kualitas (*automated safety gates*) yang sangat tinggi untuk meminimalisasi kegagalan sistem produksi.

#### Soal 2
*Mengapa quality gate (lint, coverage) penting dalam pipeline? Beri dua contoh aturan yang wajar.*

**Jawaban:**
* **Pentingnya Quality Gate:**
  Quality Gate bertindak sebagai filter kualitas otomatis untuk memastikan bahwa kode baru tidak merusak standar proyek yang telah ditetapkan. Hal ini meminimalkan bias manusia saat *code review*, menyaring *technical debt*, dan mencegah kesalahan sintaksis atau bug fungsional lolos ke pengguna akhir.
* **Dua Contoh Aturan yang Wajar:**
  1. **Minimum Code Coverage (misal 80%):** Memastikan setidaknya 80% dari logika program telah dieksekusi oleh pengujian otomatis. Hal ini menghalangi pengembang memasukkan fitur baru tanpa diiringi pembuatan uji unit yang memadai.
  2. **Zero Critical/High Security Vulnerabilities:** Aturan yang menyatakan build akan gagal jika pemindaian dependensi menemukan pustaka luar dengan celah keamanan berkategori *High* atau *Critical*. Hal ini krusial untuk mencegah serangan siber akibat dependensi usang.

#### Soal 3
*Modifikasi workflow agar menjalankan matrix testing untuk Python 3.9–3.12.*

**Jawaban:**
Untuk menerapkan *matrix testing*, kita menggunakan blok `strategy.matrix` pada definisi job di GitHub Actions. Konfigurasinya didefinisikan sebagai berikut:

```yaml
jobs:
  build-test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        # Menjalankan pengujian paralel pada versi Python 3.9, 3.10, 3.11, dan 3.12
        python-version: ["3.9", "3.10", "3.11", "3.12"]

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
```

#### Soal 4
*Tambahkan langkah pip-audit pada pipeline dan buat kriteria gagal bila ditemukan kerentanan high. Tuliskan cuplikan YAML-nya.*

**Jawaban:**
Karena alat bawaan `pip-audit` tidak memiliki parameter penyaring keparahan celah keamanan secara langsung, pendekatan terbaik adalah mengeluarkan laporan pemindaian dalam format JSON, lalu memprosesnya menggunakan skrip Python pembantu (`check_security.py`) yang mengevaluasi skor CVSS dari API OSV. Skrip akan memberikan exit code `1` (gagal) jika ditemukan skor $\ge 7.0$ (High/Critical).

**Cuplikan YAML pada `.github/workflows/ci.yml`:**
```yaml
      - name: Install dependencies and auditing tools
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pip-audit cvss

      - name: Run Security Scan (pip-audit)
        run: |
          # Menyimpan hasil audit ke file audit.json tanpa menghentikan pipeline langsung
          pip-audit -f json -o audit.json || true

      - name: Enforce Security Threshold (Fail on High/Critical >= 7.0)
        run: |
          # Menjalankan skrip Python untuk memeriksa kerentanan High/Critical
          python check_security.py
```

**Kode Pendukung (`check_security.py`):**
```python
import json
import sys
import urllib.request
from cvss import CVSS3, CVSS2

def get_vuln_severity(vuln_id):
    url = f"https://api.osv.dev/v1/vulns/{vuln_id}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            severities = data.get('severity', [])
            max_score = 0.0
            for sev in severities:
                sev_type = sev.get('type')
                score_str = sev.get('score')
                if not score_str:
                    continue
                try:
                    if sev_type == 'CVSS_V3' or score_str.startswith('CVSS:3'):
                        c = CVSS3(score_str)
                        max_score = max(max_score, c.scores()[0])
                    elif sev_type == 'CVSS_V2' or score_str.startswith('AV:'):
                        c = CVSS2(score_str)
                        max_score = max(max_score, c.scores()[0])
                except Exception:
                    pass
            return max_score
    except Exception:
        return 10.0 # Jika gagal kueri API, asumsikan High demi keamanan

# Lanjutan memproses audit.json dan memicu sys.exit(1) bila score >= 7.0
```

#### Soal 5
*Sebutkan tiga metrik operasional pasca-rilis dan bagaimana metrik tersebut memberi umpan balik ke proses pengembangan.*

**Jawaban:**
1. **Error Rate (Tingkat Kegagalan Layanan):**
   * **Definisi:** Rasio pemanggilan API atau request pengguna yang berakhir dengan kegagalan (misalnya HTTP status 5xx atau crash log).
   * **Umpan Balik:** Peningkatan mendadak dari error rate setelah rilis memberi sinyal langsung kepada tim pengembang bahwa terjadi regresi atau bug baru yang luput dari pengujian. Hal ini memicu investigasi *rollback* atau pembuatan *patch* perbaikan cepat (*hotfix*).
2. **Latency (Kependaman Respons):**
   * **Definisi:** Waktu respon rata-hari atau persentil (p95, p99) yang dibutuhkan aplikasi untuk memproses suatu transaksi.
   * **Umpan Balik:** Jika latency meningkat secara signifikan pasca-rilis, tim pengembang mendapatkan umpan balik berupa indikasi penurunan performa kode baru, seperti kueri basis data yang tidak terindeks atau kebocoran memori (*memory leak*), sehingga mereka dapat menjadwalkan optimasi performa pada iterasi berikutnya.
3. **Apdex (Application Performance Index):**
   * **Definisi:** Metrik standar industri yang mengukur tingkat kepuasan pengguna terhadap kinerja aplikasi berdasarkan batas kependaman yang dapat diterima (*satisfied*, *tolerating*, *frustrated*).
   * **Umpan Balik:** Nilai Apdex yang rendah memberikan umpan balik bisnis dan teknis bahwa kenyamanan pengguna menurun secara keseluruhan. Pengembang dapat mengidentifikasi halaman atau komponen mana yang paling lambat dan menyusun rencana peningkatan pengalaman pengguna (UX) yang berbasis data riil.
