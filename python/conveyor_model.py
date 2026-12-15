"""Model inti dinamika rotasi-translasi belt conveyor (Persamaan 1-9 paper).

Dipakai bersama oleh simulasi Python, GUI, dan tes.
"""
import math
from dataclasses import dataclass


@dataclass
class Params:
    R: float = 0.2            # jari-jari puli (m)
    m1: float = 60.0          # massa drive pulley (kg)
    m2: float = 60.0          # massa tail pulley (kg)
    m_sabuk: float = 20.0     # massa sabuk (kg)
    tau_motor: float = 84.0   # torsi motor (N m)
    tau_gesek: float = 4.0    # torsi gesek bantalan (N m)
    v_target: float = 12.0    # kecepatan target (m/s)
    g: float = 10.0           # gravitasi (m/s^2)


def analytic(m_beban, theta_deg, p=Params()):
    """Solusi tertutup Persamaan (1)-(9)."""
    I_total = 0.5 * p.m1 * p.R**2 + 0.5 * p.m2 * p.R**2          # (1)
    m_rot = I_total / p.R**2                                      # (2)
    m_lurus = m_beban + p.m_sabuk
    f_motor = (p.tau_motor - p.tau_gesek) / p.R                   # (5)
    f_grav = m_lurus * p.g * math.sin(math.radians(theta_deg))    # (6)
    m_total = m_lurus + m_rot                                     # (7)
    a = (f_motor - f_grav) / m_total                              # (8)
    out = dict(
        I_total=I_total, m_rot=m_rot, m_lurus=m_lurus, m_total=m_total,
        F_motor=f_motor, F_grav=f_grav, F_bersih=f_motor - f_grav,
        a=a, alpha=a / p.R, rot_share=100 * m_rot / m_total,
    )
    if a > 0:
        out["t_target"] = p.v_target / a                          # (9)
        out["dT"] = f_grav + m_lurus * a                          # (9)
    else:
        out["t_target"] = math.inf   # motor tidak mampu menggerakkan
        out["dT"] = f_grav + m_lurus * a
    return out


def simulate(m_beban, theta_deg, p=Params(), dt=1e-3, t_end=14.0):
    """Integrasi numerik langkah tetap; v dibatasi v_target (pengendali aktif)."""
    r = analytic(m_beban, theta_deg, p)
    a = r["a"]
    n = int(round(t_end / dt))
    t, v, s = [0.0], [0.0], [0.0]
    for _ in range(n):
        v_new = min(max(v[-1] + a * dt, 0.0), p.v_target)
        a_eff = (v_new - v[-1]) / dt                  # percepatan efektif langkah ini
        s.append(s[-1] + 0.5 * (v[-1] + v_new) * dt)
        v.append(v_new)
        t.append(t[-1] + dt)
    return t, v, s


def energy_balance(m_beban, theta_deg, p=Params(), n=200):
    """Neraca energi sampai t_target. Mengembalikan dict list terhadap waktu."""
    r = analytic(m_beban, theta_deg, p)
    a, tt = r["a"], r["t_target"]
    if not math.isfinite(tt):
        raise ValueError("Motor tidak mampu mengakselerasi sistem")
    ts = [tt * i / n for i in range(n + 1)]
    out = dict(t=ts, W=[], Ep=[], Ek_rot=[], Ek_tr=[], residual=[])
    for t in ts:
        v, s = a * t, 0.5 * a * t * t
        W = r["F_motor"] * s
        Ep = r["F_grav"] * s
        Ek_rot = 0.5 * r["I_total"] * (v / p.R) ** 2
        Ek_tr = 0.5 * r["m_lurus"] * v**2
        out["W"].append(W); out["Ep"].append(Ep)
        out["Ek_rot"].append(Ek_rot); out["Ek_tr"].append(Ek_tr)
        out["residual"].append(W - Ep - Ek_rot - Ek_tr)
    return out


def encoder_quantisation(ppr, p=Params(), Ts=0.01, quad=4):
    """Resolusi sudut, pergeseran sabuk, dan galat kuantisasi kecepatan."""
    d_theta = 2 * math.pi / (ppr * quad)
    ds = p.R * d_theta
    return dict(ppr=ppr, d_theta=d_theta, ds=ds, dv=ds / Ts,
                dv_pct=100 * ds / Ts / p.v_target)
