import test

from detector import suspecti


def test_suspecti():
    counts = {
        "203.0.113.9": 13,
        "198.51.100.7": 2
    }

    assert suspecti(counts, 10) == [
        ("203.0.113.9", 13)
    ]

    assert suspecti(counts, 1) == [
        ("203.0.113.9", 13),
        ("198.51.100.7", 2)
    ]


def test_prag_invalid():
    with pytest.raises(ValueError):
        suspecti({}, 0)