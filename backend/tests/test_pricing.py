from decimal import Decimal

import pytest

from app.services.pricing import calculate_price_per_watt


@pytest.mark.parametrize(
    ("total_price", "system_size_kw", "expected"),
    [
        ("21000", "7.5", "2.80"),  # the brief's example
        ("10000", "4.00", "2.50"),  # exact, no rounding
        ("12345", "4.00", "3.09"),  # 3.08625 rounds up
        ("5005", "2.00", "2.50"),  # 2.5025 rounds down
        ("8500", "4.00", "2.13"),  # exactly 2.125: half up gives 2.13, Python's default 2.12
        ("0.01", "0.01", "0.00"),  # smallest allowed values: $0.01 / 10 W = 0.001
    ],
)
def test_price_per_watt(total_price: str, system_size_kw: str, expected: str) -> None:
    result = calculate_price_per_watt(Decimal(total_price), Decimal(system_size_kw))

    assert result == Decimal(expected)
    assert str(result) == expected  # always two decimal places, e.g. "2.80" not "2.8"
