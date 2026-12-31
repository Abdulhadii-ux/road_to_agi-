import numpy as np

from src.readable import words


def test_words():
    assert words(1.2e9) == "1.2 billion"
    assert words(5e6) == "5 million"
    assert words(1e27) == "1 octillion"
    assert words(2.6e29) == "260 octillion"
    assert words(950) == "950"
    assert words(np.nan) == ""
