from src.ui.session import sesion_expirada


def test_kiosk_session_expires_at_limit_but_not_before():
    assert not sesion_expirada(100.0, 279.0, 180)
    assert sesion_expirada(100.0, 280.0, 180)


def test_kiosk_session_does_not_expire_if_monotonic_clock_moves_back():
    assert not sesion_expirada(100.0, 99.0, 180)
