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


def calculate_payout(wager: float, odds: int, won: bool) -> float:
    """
    Calculate profit/loss for a bet.

    Args:
        wager: Amount wagered
        odds: American odds
        won: True if bet won, False if lost

    Returns:
        Profit if won (positive), loss if lost (negative)
    """
    if not won:
        return -wager

    if odds < 0:
        # Negative odds: profit = wager / (|odds| / 100)
        return wager * (100 / abs(odds))
    else:
        # Positive odds: profit = wager * (odds / 100)
        return wager * (odds / 100)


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

    # Calculate profit for a win
    profit_if_win = calculate_payout(stake, american_odds, won=True)

    # EV = (win_probability * profit) - (lose_probability * stake)
    ev = (win_prob * profit_if_win) - (lose_prob * stake)

    return ev
