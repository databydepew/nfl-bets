"""
Scenario generation for multiple bets.
"""

import itertools


def generate_all_scenarios(bets):
    """
    Generate all possible win/loss combinations for multiple bets.

    Args:
        bets: List of bet dictionaries with 'stake' and 'odds' (decimal format)

    Returns:
        List of scenario dictionaries, each containing:
        - outcomes: List of booleans (True=win, False=loss)
        - returns: List of return amounts for each bet
        - profits: List of profit/loss amounts for each bet
        - description: Human-readable description of the scenario

    Example:
        >>> bets = [{"stake": 100, "odds": 2.0}, {"stake": 50, "odds": 1.5}]
        >>> scenarios = generate_all_scenarios(bets)
        >>> len(scenarios)
        4
    """
    num_bets = len(bets)

    # Generate all possible win/loss combinations using itertools.product
    # product([True, False], repeat=3) generates all 2^3 combinations
    all_outcomes = list(itertools.product([True, False], repeat=num_bets))

    scenarios = []

    for outcomes in all_outcomes:
        # Calculate returns and profits for each bet in this scenario
        returns = []
        profits = []

        for i, bet in enumerate(bets):
            stake = bet["stake"]
            odds = bet["odds"]
            won = outcomes[i]

            if won:
                # Win: return = stake * odds
                bet_return = stake * odds
                bet_profit = bet_return - stake
            else:
                # Loss: return = 0, profit = -stake
                bet_return = 0
                bet_profit = -stake

            returns.append(bet_return)
            profits.append(bet_profit)

        # Create description
        num_wins = sum(outcomes)
        num_losses = num_bets - num_wins
        description = f"{num_wins} wins, {num_losses} losses"

        # Create scenario dictionary
        scenario = {
            "outcomes": list(outcomes),
            "returns": returns,
            "profits": profits,
            "description": description,
        }

        scenarios.append(scenario)

    return scenarios
