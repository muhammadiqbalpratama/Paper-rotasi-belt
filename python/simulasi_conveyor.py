"""Simulasi lengkap paper: Tabel II, Tabel III, verifikasi, neraca energi, encoder.

Jalankan dari root repo:  python python/simulasi_conveyor.py
Keluaran: data/*.csv dan results/*.png
"""
import csv
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
from conveyor_model import Params, analytic, simulate, energy_balance, encoder_quantisation

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA, RES = os.path.join(ROOT, "data"), os.path.join(ROOT, "results")
os.makedirs(DATA, exist_ok=True); os.makedirs(RES, exist_ok=True)
P = Params()

BEBAN = [("Ringan", 20), ("Sedang", 120), ("Berat", 320)]
SUDUT = [("Menurun", -30), ("Datar", 0), ("Menanjak", 30)]


def tabel_beban():
    print("=" * 68); print("Table II - VARIASI MASSA BEBAN (theta=0)".center(68)); print("=" * 68)
    print(f"{'Skenario':<10}{'M_beban':>10}{'M_total':>10}{'a':>8}{'alpha':>10}{'t_target':>10}")
    rows = []
    for nama, m in BEBAN:
        r = analytic(m, 0, P)
        print(f"{nama:<10}{m:>10}{r['m_total']:>10.0f}{r['a']:>8.0f}{r['alpha']:>10.0f}{r['t_target']:>10.0f}")
        rows.append([nama, m, r["m_total"], r["a"], r["alpha"], r["t_target"], r["rot_share"]])
    with open(os.path.join(DATA, "tabel_II_beban.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["skenario", "M_beban", "M_total", "a", "alpha", "t_target", "porsi_rotasi_%"]); w.writerows(rows)


def tabel_sudut():
    print("=" * 76); print("Table III - VARIASI KEMIRINGAN (M_beban=20 kg)".center(76)); print("=" * 76)
    print(f"{'Lintasan':<10}{'theta':>7}{'F_grav':>9}{'F_bersih':>10}{'a':>8}{'alpha':>10}{'t_target':>10}")
    rows = []
    for nama, th in SUDUT:
        r = analytic(20, th, P)
        print(f"{nama:<10}{th:>7}{r['F_grav']:>+9.0f}{r['F_bersih']:>10.0f}{r['a']:>8.0f}{r['alpha']:>10.0f}{r['t_target']:>10.0f}")
        rows.append([nama, th, r["F_grav"], r["F_bersih"], r["a"], r["alpha"], r["t_target"]])
    with open(os.path.join(DATA, "tabel_III_sudut.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["lintasan", "theta", "F_grav", "F_bersih", "a", "alpha", "t_target"]); w.writerows(rows)


def verifikasi():
    print("\n--- Verifikasi (beban 20 kg, +30 deg) ---")
    r = analytic(20, 30, P)
    t, v, s = simulate(20, 30, P)
    i = next(k for k, x in enumerate(v) if x >= P.v_target - 1e-12)
    print(f"Analitik : a={r['a']:.3f}  t={r['t_target']:.3f} s  s=36.000 m")
    print(f"Numerik  : t={t[i]:.3f} s  s={s[i]:.3f} m")
    eb = energy_balance(20, 30, P)
    print(f"Neraca energi: W={eb['W'][-1]:.0f} J = Ep {eb['Ep'][-1]:.0f} + Ek_rot {eb['Ek_rot'][-1]:.0f} + Ek_tr {eb['Ek_tr'][-1]:.0f}; sisa={eb['residual'][-1]:.2e} J")
    # kasus batas I -> 0
    q = Params(m1=0, m2=0)
    r0 = analytic(20, 0, q)
    print(f"Kasus batas I->0: a={r0['a']:.3f} vs F/m = {r0['F_motor']/r0['m_lurus']:.3f}")


def gambar():
    # kecepatan vs waktu
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for (n, m), c in zip(BEBAN, ["C0", "C1", "C2"]):
        t, v, _ = simulate(m, 0, P); r = analytic(m, 0, P)
        ax[0].plot(t, v, c, label=f"{m} kg (a={r['a']:.0f} m/s²)"); ax[0].plot(r["t_target"], P.v_target, "ko")
    for (n, th), c in zip(SUDUT, ["C0", "C1", "C2"]):
        t, v, _ = simulate(20, th, P); r = analytic(20, th, P)
        ax[1].plot(t, v, c, label=f"{th:+d}° (a={r['a']:.0f} m/s²)"); ax[1].plot(r["t_target"], P.v_target, "ko")
    ax[0].set_title("Variasi beban (θ=0°)"); ax[1].set_title("Variasi sudut (20 kg)")
    for a_ in ax:
        a_.set_xlabel("Waktu t (s)"); a_.set_ylabel("Kecepatan sabuk v (m/s)"); a_.grid(alpha=.3); a_.legend()
    fig.tight_layout(); fig.savefig(os.path.join(RES, "python_kecepatan.png"), dpi=150); plt.close(fig)

    # neraca energi
    eb = energy_balance(20, 30, P)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    kJ = lambda x: [i / 1000 for i in x]
    ax[0].plot(eb["t"], kJ(eb["W"]), "k", label="W motor"); ax[0].plot(eb["t"], kJ(eb["Ep"]), label="Ep gravitasi")
    ax[0].plot(eb["t"], kJ(eb["Ek_rot"]), label="Ek rot drum"); ax[0].plot(eb["t"], kJ(eb["Ek_tr"]), label="Ek tr sabuk+beban")
    ax[0].set_xlabel("t (s)"); ax[0].set_ylabel("Energi (kJ)"); ax[0].legend(); ax[0].grid(alpha=.3); ax[0].set_title("(a) Energi vs waktu")
    W = eb["W"][-1]; parts = [eb["Ep"][-1], eb["Ek_rot"][-1], eb["Ek_tr"][-1]]
    ax[1].bar(["Ep", "Ek,rot", "Ek,tr"], [100 * x / W for x in parts], color=["C0", "C1", "C2"])
    for i, x in enumerate(parts): ax[1].text(i, 100 * x / W + 1, f"{100*x/W:.0f}% ({x:.0f} J)", ha="center")
    ax[1].set_ylabel("Porsi dari W motor (%)"); ax[1].set_title("(b) Distribusi pada t=6 s")
    fig.tight_layout(); fig.savefig(os.path.join(RES, "python_energi.png"), dpi=150); plt.close(fig)

    # encoder
    pprs = [100, 250, 500, 1000, 2500, 5000]
    dv = [encoder_quantisation(x, P)["dv"] for x in pprs]
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.loglog(pprs, dv, "o-", label="Δv kuantisasi"); ax.axhline(0.25, color="r", ls="--", label="Ambang selip 0,25 m/s")
    ax.plot(500, encoder_quantisation(500, P)["dv"], "k*", ms=14, label="500 PPR (dipilih)")
    ax.set_xlabel("Resolusi encoder (PPR)"); ax.set_ylabel("Δv (m/s)"); ax.legend(); ax.grid(alpha=.3, which="both")
    fig.tight_layout(); fig.savefig(os.path.join(RES, "python_encoder.png"), dpi=150); plt.close(fig)


def encoder():
    print("\n--- Encoder (kuadratur x4, Ts=10 ms) ---")
    for ppr in (100, 500):
        e = encoder_quantisation(ppr, P)
        print(f"{ppr:>4} PPR: dtheta={e['d_theta']:.3e} rad  ds={e['ds']*1000:.3f} mm  dv={e['dv']:.4f} m/s ({e['dv_pct']:.2f}%)")


if __name__ == "__main__":
    tabel_beban(); tabel_sudut(); verifikasi(); encoder(); gambar()
    print("\nSelesai: data/*.csv dan results/*.png dibuat.")
