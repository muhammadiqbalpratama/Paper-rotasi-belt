"""GUI interaktif simulasi start-up belt conveyor (Tkinter + Matplotlib).

Jalankan dari root repo:  python gui/conveyor_gui.py
Geser slider beban / sudut / torsi, hasil dan grafik langsung diperbarui.
"""
import math
import os
import sys
import tkinter as tk
from tkinter import ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from conveyor_model import Params, analytic, energy_balance


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulasi Start-Up Belt Conveyor")
        self.geometry("1100x640")
        self.vars = {
            "beban": tk.DoubleVar(value=20), "sudut": tk.DoubleVar(value=0),
            "torsi": tk.DoubleVar(value=84), "gesek": tk.DoubleVar(value=4),
            "vtarget": tk.DoubleVar(value=12),
        }
        left = ttk.Frame(self, padding=10); left.pack(side=tk.LEFT, fill=tk.Y)
        for key, label, lo, hi, step in [
            ("beban", "Massa beban (kg)", 0, 400, 5), ("sudut", "Sudut kemiringan (°)", -45, 45, 1),
            ("torsi", "Torsi motor (N·m)", 20, 200, 1), ("gesek", "Torsi gesek (N·m)", 0, 20, 0.5),
            ("vtarget", "Kecepatan target (m/s)", 1, 20, 0.5)]:
            self._slider(left, key, label, lo, hi)
        ttk.Button(left, text="Reset (default paper)", command=self.reset).pack(fill=tk.X, pady=8)
        self.out = tk.Text(left, width=40, height=22, font=("Consolas", 10), state="disabled")
        self.out.pack(pady=5)

        self.fig = Figure(figsize=(7, 5.5), dpi=100)
        self.ax1 = self.fig.add_subplot(211); self.ax2 = self.fig.add_subplot(212)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        for v in self.vars.values():
            v.trace_add("write", lambda *_: self.update_view())
        self.update_view()

    def _slider(self, parent, key, label, lo, hi):
        f = ttk.Frame(parent); f.pack(fill=tk.X, pady=3)
        lab = ttk.Label(f, text=label); lab.pack(anchor="w")
        row = ttk.Frame(f); row.pack(fill=tk.X)
        ttk.Scale(row, from_=lo, to=hi, variable=self.vars[key], orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True)
        val = ttk.Label(row, width=7); val.pack(side=tk.RIGHT)
        self.vars[key].trace_add("write", lambda *_: val.config(text=f"{self.vars[key].get():.1f}"))
        val.config(text=f"{self.vars[key].get():.1f}")

    def reset(self):
        for k, d in dict(beban=20, sudut=0, torsi=84, gesek=4, vtarget=12).items():
            self.vars[k].set(d)

    def update_view(self):
        v = {k: x.get() for k, x in self.vars.items()}
        p = Params(tau_motor=v["torsi"], tau_gesek=v["gesek"], v_target=v["vtarget"])
        r = analytic(v["beban"], v["sudut"], p)
        ok = r["a"] > 0
        lines = [
            f"I_total      = {r['I_total']:.2f} kg·m²", f"m_rotasi     = {r['m_rot']:.1f} kg",
            f"M_total      = {r['m_total']:.1f} kg", f"Porsi rotasi = {r['rot_share']:.1f} %", "",
            f"F_motor      = {r['F_motor']:.1f} N", f"F_gravitasi  = {r['F_grav']:+.1f} N",
            f"F_bersih     = {r['F_bersih']:.1f} N", "",
            f"a            = {r['a']:.3f} m/s²", f"alpha        = {r['alpha']:.3f} rad/s²",
            f"t_target     = {r['t_target']:.3f} s" if ok else "t_target     = ∞ (motor tak mampu)",
            f"ΔT (T1-T2)   = {r['dT']:.1f} N",
        ]
        self.out.config(state="normal"); self.out.delete("1.0", tk.END)
        self.out.insert(tk.END, "\n".join(lines)); self.out.config(state="disabled")

        self.ax1.clear(); self.ax2.clear()
        t_end = max(14.0, 1.3 * r["t_target"]) if ok else 14.0
        n = 300; ts = [t_end * i / n for i in range(n + 1)]
        vs = [min(max(r["a"] * t, 0.0), p.v_target) for t in ts]
        self.ax1.plot(ts, vs, lw=2)
        self.ax1.axhline(p.v_target, color="k", ls="--", lw=.8)
        if ok: self.ax1.plot(r["t_target"], p.v_target, "ko")
        self.ax1.set_xlabel("t (s)"); self.ax1.set_ylabel("v (m/s)"); self.ax1.grid(alpha=.3)
        self.ax1.set_title(f"Kecepatan sabuk (a = {r['a']:.2f} m/s²)")
        if ok:
            eb = energy_balance(v["beban"], v["sudut"], p)
            k = lambda x: [i / 1000 for i in x]
            self.ax2.plot(eb["t"], k(eb["W"]), "k", label="W motor")
            self.ax2.plot(eb["t"], k(eb["Ep"]), label="Ep")
            self.ax2.plot(eb["t"], k(eb["Ek_rot"]), label="Ek rot")
            self.ax2.plot(eb["t"], k(eb["Ek_tr"]), label="Ek tr")
            self.ax2.legend(fontsize=8)
        else:
            self.ax2.text(0.5, 0.5, "Tidak ada akselerasi", ha="center", transform=self.ax2.transAxes)
        self.ax2.set_xlabel("t (s)"); self.ax2.set_ylabel("Energi (kJ)"); self.ax2.grid(alpha=.3)
        self.fig.tight_layout(); self.canvas.draw_idle()


if __name__ == "__main__":
    App().mainloop()
