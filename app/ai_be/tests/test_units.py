from src.model.units import feet_inches_to_cm, inches_to_cm, lb_to_kg


def test_feet_inches_to_cm():
    assert feet_inches_to_cm(5, 10) == 177.8


def test_feet_inches_to_cm_none_when_unset():
    assert feet_inches_to_cm() is None


def test_inches_to_cm():
    assert round(inches_to_cm(70), 1) == 177.8


def test_lb_to_kg():
    assert lb_to_kg(180) == 81.6


def test_lb_to_kg_none_when_unset():
    assert lb_to_kg(None) is None
