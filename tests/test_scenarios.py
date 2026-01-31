"""
Tests for scenario generation.
"""

from utils.scenarios import generate_all_scenarios


def test_generate_scenarios_three_bets():
    """Test that 3 bets generate 2^3 = 8 scenarios."""
    bets = [
        {"stake": 100, "odds": 2.0},
        {"stake": 50, "odds": 1.5},
        {"stake": 75, "odds": 3.0},
    ]

    scenarios = generate_all_scenarios(bets)

    assert len(scenarios) == 8, "Should generate 8 scenarios for 3 bets"

    # Each scenario should have outcomes, returns, profits, and description
    for scenario in scenarios:
        assert "outcomes" in scenario
        assert "returns" in scenario
        assert "profits" in scenario
        assert "description" in scenario
        assert len(scenario["outcomes"]) == 3
        assert len(scenario["returns"]) == 3
        assert len(scenario["profits"]) == 3


def test_scenario_worst_case():
    """Test the all-losses scenario."""
    bets = [
        {"stake": 100, "odds": 2.0},
        {"stake": 50, "odds": 1.5},
    ]

    scenarios = generate_all_scenarios(bets)

    # Find the all-losses scenario (all False)
    worst_case = None
    for scenario in scenarios:
        if scenario["outcomes"] == [False, False]:
            worst_case = scenario
            break

    assert worst_case is not None, "Should have an all-losses scenario"
    assert worst_case["returns"] == [0, 0]
    assert worst_case["profits"] == [-100, -50]
    assert "0 wins, 2 losses" in worst_case["description"]


def test_scenario_best_case():
    """Test the all-wins scenario."""
    bets = [
        {"stake": 100, "odds": 2.0},
        {"stake": 50, "odds": 1.5},
    ]

    scenarios = generate_all_scenarios(bets)

    # Find the all-wins scenario (all True)
    best_case = None
    for scenario in scenarios:
        if scenario["outcomes"] == [True, True]:
            best_case = scenario
            break

    assert best_case is not None, "Should have an all-wins scenario"
    assert best_case["returns"] == [200, 75]
    assert best_case["profits"] == [100, 25]
    assert "2 wins, 0 losses" in best_case["description"]
