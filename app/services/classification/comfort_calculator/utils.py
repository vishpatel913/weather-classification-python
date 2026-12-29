def normalise_float(value: float, min_value: float = 0, max_value: float = 1) -> float:
    """Normalises a float value between 0 and 1 based on the provided min and max values.

    Args:
        value (float): The value to be normalised.
        min_value (float): The minimum possible value.
        max_value (float): The maximum possible value.

    Returns:
        float: The normalised value between 0 and 1.
    """
    if min_value >= max_value:
        raise ValueError("min_value must be less than max_value")
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value

    return value
