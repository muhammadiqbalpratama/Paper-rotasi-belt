# Simulasi Transien Start-Up Belt Conveyor

Implementasi paper **"Analisis Dinamika Rotasi dan Simulasi Transien Start-Up pada Sistem Belt Conveyor dengan Variasi Beban dan Sudut Kemiringan"**
(Departemen Teknik Instrumentasi, ITS). Setiap simulasi dipisah per alat sehingga dapat dijalankan sendiri-sendiri.

## Model singkat
Dua drum (silinder pejal, 60 kg, R = 0,2 m) menyumbang massa ekuivalen rotasi `I_total/R² = 60 kg`.

```
F_motor = (τ_motor − τ_gesek)/R = 400 N
a       = (F_motor − m_lurus·g·sinθ) / (m_lurus + I_total/R²)
t_start = v_target / a
```

## Struktur
| Folder | Isi | Menjalankan |
|---|---|---|
| `python/` | model inti (`conveyor_model.py`) + simulasi Tabel II/III, verifikasi, energi, encoder | `python python/simulasi_conveyor.py` |
| `matlab/` | validasi silang matriks linear + `ode45` (juga jalan di GNU Octave) | `cd matlab` lalu `validasi_conveyor` |
| `gnuplot/` | plot mandiri kecepatan, energi, encoder | `cd gnuplot && gnuplot konveyor.gp` |
| `gui/` | GUI interaktif Tkinter (slider beban, sudut, torsi) | `python gui/conveyor_gui.py` |
| `tests/` | tes otomatis terhadap angka di paper | `python tests/test_model.py` atau `pytest` |
| `results/`, `data/` | keluaran gambar dan CSV | dibuat otomatis |

## Instalasi
```bash
pip install -r requirements.txt
```
Tkinter biasanya sudah ada di Python (Linux: `sudo apt install python3-tk`). Gnuplot: <http://www.gnuplot.info>.

## Hasil yang direproduksi
| Skenario | a (m/s²) | α (rad/s²) | t_start (s) |
|---|---|---|---|
| 20 kg, 0° | 4 | 20 | 3 |
| 120 kg, 0° | 2 | 10 | 6 |
| 320 kg, 0° | 1 | 5 | 12 |
| 20 kg, −30° | 6 | 30 | 2 |
| 20 kg, +30° | 2 | 10 | 6 |

Neraca energi tanjakan 30° (14 400 J): 50% potensial (7200 J), 30% kinetik rotasi (4320 J), 20% kinetik translasi (2880 J).

![kecepatan](results/python_kecepatan.png)

## Upload ke GitHub
```bash
cd belt-conveyor-startup-sim
git init
git add .
git commit -m "Simulasi start-up belt conveyor: Python, MATLAB, Gnuplot, GUI"
git branch -M main
git remote add origin https://github.com/<username>/belt-conveyor-startup-sim.git
git push -u origin main
```

## Lisensi
MIT. Lihat `LICENSE`.
