from app import average, report


def test_average():
    assert average([2, 4]) == 3


def test_report():
    assert report([[1, 3], [5]]) == [2, 5]
