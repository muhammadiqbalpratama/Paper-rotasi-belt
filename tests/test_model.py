import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from conveyor_model import Params, analytic, simulate, energy_balance, encoder_quantisation


def test_massa_rotasi():
    assert math.isclose(analytic(20, 0)["m_rot"], 60.0)


def test_tabel_II():
    for m, a, t in [(20, 4, 3), (120, 2, 6), (320, 1, 12)]:
        r = analytic(m, 0)
        assert math.isclose(r["a"], a) and math.isclose(r["t_target"], t)


def test_tabel_III():
    for th, a, t in [(-30, 6, 2), (0, 4, 3), (30, 2, 6)]:
        r = analytic(20, th)
        assert math.isclose(r["a"], a, abs_tol=1e-9) and math.isclose(r["t_target"], t, abs_tol=1e-9)


def test_numerik_vs_analitik():
    t, v, s = simulate(20, 30)
    i = next(k for k, x in enumerate(v) if x >= 12 - 1e-9)
    assert abs(t[i] - 6.0) < 2e-3 and abs(s[i] - 36.0) < 0.05


def test_energi():
    eb = energy_balance(20, 30)
    assert abs(eb["residual"][-1]) < 1e-6
    assert math.isclose(eb["W"][-1], 14400) and math.isclose(eb["Ep"][-1], 7200)


def test_kasus_batas():
    p = Params(m1=0, m2=0)
    r = analytic(20, 0, p)
    assert math.isclose(r["a"], r["F_motor"] / r["m_lurus"])


def test_encoder():
    assert math.isclose(encoder_quantisation(500)["dv"], 0.0628, abs_tol=1e-3)
    assert encoder_quantisation(100)["dv"] > 0.25


if __name__ == "__main__":   # jalan tanpa pytest: python tests/test_model.py
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("OK ", name)
