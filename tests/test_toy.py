import numpy as np
from scipy.integrate import quad

from banana import toy

pdf = toy.mkPDF("", 0)


def test_alpha():
    assert pdf.alphasQ(-1) == pdf.alphasQ2(-1) == 0.35


def test_set():
    assert pdf.set().name == "ToyLH"


def test_has_pid():
    assert pdf.hasFlavor(21)
    assert pdf.hasFlavor(0)
    assert pdf.hasFlavor(1)
    assert not pdf.hasFlavor(11)


def test_xf():
    for pid in [21, 1]:
        for Q2 in [-1, 10]:
            for x in [0.1, 0.2]:
                assert pdf.xfxQ2(pid, x, Q2) == pdf.xfxQ(pid, x, Q2)
            assert pdf.xfxQ2(pid, 2, Q2) == 0


def test_toyFF():
    """Test the ToyFF_unpolarized with Eqn. 3.4 from 1501.00494."""
    ff = toy.mkPDF("ToyFF_unpolarized", 0)

    val_u = quad(lambda x: ff.xfxQ2(2, x, 1), 0, 1)[0]
    val_d = quad(lambda x: ff.xfxQ2(1, x, 1), 0, 1)[0]
    val_g = quad(lambda x: ff.xfxQ2(21, x, 1), 0, 1)[0]

    np.testing.assert_allclose(val_u, 0.401, atol=1e-4)
    np.testing.assert_allclose(val_d, 0.094, atol=1e-4)
    np.testing.assert_allclose(val_g, 0.238, atol=1e-4)


def test_toyLH_polarized():
    """Compare to the input in Table 16 of hep-ph/0511119."""
    polarized = toy.mkPDF("ToyLH_polarized", 0)
    # x: u_v, -d_v, -L_-, -2 L_+, s_+, g
    table = {
        1e-7: [1.6366e-5, 6.2946e-6, 7.9433e-5, 1.5887e-3, -3.9716e-4, 4.7434e-4],
        1e-3: [1.0326e-2, 3.9716e-3, 1.2501e-3, 2.5003e-2, -6.2507e-3, 4.7197e-2],
        0.1: [2.4582e-1, 9.1636e-2, 2.3972e-3, 4.7943e-2, -1.1986e-2, 2.8009e-1],
        0.5: [2.5008e-1, 5.7710e-2, 6.3457e-5, 1.2691e-3, -3.1729e-4, 3.3146e-2],
        0.9: [4.4680e-3, 2.1365e-4, 9.689e-10, 1.9378e-8, -4.8444e-9, 1.4230e-5],
    }
    for x, ref in table.items():
        f = {pid: polarized.xfxQ2(pid, x, 2.0) for pid in (-3, -2, -1, 1, 2, 3, 21)}
        res = [
            f[2] - f[-2],
            f[-1] - f[1],
            f[-2] - f[-1],
            -2 * (f[-2] + f[-1]),
            f[3] + f[-3],
            f[21],
        ]
        np.testing.assert_allclose(res, ref, rtol=1e-4)
