from decimal import ROUND_HALF_UP, Decimal


def calculate_price_per_watt(total_price: Decimal, system_size_kw: Decimal) -> Decimal:
    # Half up, like people round by hand; Python's default would turn 2.125 into 2.12.
    return (total_price / (system_size_kw * 1000)).quantize(Decimal("0.01"), ROUND_HALF_UP)
