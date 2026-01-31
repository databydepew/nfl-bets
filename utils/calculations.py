"""
Core betting calculation functions.
"""


def calculate_implied_probability(american_odds: float) -> float:
    """
    Calculate implied probability from American odds.

    Args:
        american_odds: American odds format (e.g., -110, +150)

    Returns:
        Implied probability as a percentage (0-100)

    Example:
        >>> calculate_implied_probability(150)
        40.0
        >>> calculate_implied_probability(-150)
        60.0
    """
    if american_odds > 0:
        # Positive odds: 100 / (odds + 100) * 100
        return (100 / (american_odds + 100)) * 100
    else:
        # Negative odds: |odds| / (|odds| + 100) * 100
        return (abs(american_odds) / (abs(american_odds) + 100)) * 100


def calculate_payout(stake: float, american_odds: float) -> float:
    """
    Calculate total payout (stake + winnings) for a winning bet.

    Args:
        stake: Amount wagered
        american_odds: American odds format (e.g., -110, +150)

    Returns:
        Total payout including original stake

    Example:
        >>> calculate_payout(100, 150)
        250.0
        >>> calculate_payout(110, -110)
        210.0
    """
    if american_odds > 0:
        # Positive odds: winnings = stake * (odds / 100)
        winnings = stake * (american_odds / 100)
    else:
        # Negative odds: winnings = stake * (100 / |odds|)
        winnings = stake * (100 / abs(american_odds))

    return stake + winnings


def calculate_expected_value(stake: float, american_odds: float, win_probability: float) -> float:
    """
    Calculate expected value (EV) of a bet.

    Args:
        stake: Amount wagered
        american_odds: American odds format (e.g., -110, +150)
        win_probability: Estimated probability of winning (0-100)

    Returns:
        Expected value in dollars

    Example:
        >>> calculate_expected_value(100, 150, 55.0)
        37.5
    """
    # Convert probability from percentage to decimal
    win_prob = win_probability / 100
    lose_prob = 1 - win_prob

    # Calculate payout for a win
    payout = calculate_payout(stake, american_odds)

    # EV = (win_probability * profit) - (lose_probability * stake)
    profit = payout - stake
    ev = (win_prob * profit) - (lose_prob * stake)

    return ev
