"""
Tests for betting calculation functions.
"""

import pytest
from utils.calculations import (
    calculate_implied_probability,
    calculate_payout,
    calculate_expected_value,
)


class TestImpliedProbability:
    """Tests for calculate_implied_probability function."""

    def test_positive_odds(self):
        """Test implied probability calculation for positive American odds."""
        result = calculate_implied_probability(150)
        assert result == pytest.approx(40.0, rel=1e-2)

    def test_negative_odds(self):
        """Test implied probability calculation for negative American odds."""
        result = calculate_implied_probability(-150)
        assert result == pytest.approx(60.0, rel=1e-2)

    def test_even_odds(self):
        """Test implied probability for even odds (+100)."""
        result = calculate_implied_probability(100)
        assert result == pytest.approx(50.0, rel=1e-2)


class TestPayout:
    """Tests for calculate_payout function."""

    def test_positive_odds_payout(self):
        """Test payout calculation for positive odds."""
        result = calculate_payout(100, 150)
        assert result == pytest.approx(250.0, rel=1e-2)

    def test_negative_odds_payout(self):
        """Test payout calculation for negative odds."""
        result = calculate_payout(110, -110)
        assert result == pytest.approx(210.0, rel=1e-2)

    def test_even_odds_payout(self):
        """Test payout for even odds (+100)."""
        result = calculate_payout(100, 100)
        assert result == pytest.approx(200.0, rel=1e-2)


class TestExpectedValue:
    """Tests for calculate_expected_value function."""

    def test_positive_ev_bet(self):
        """Test EV calculation for a positive expected value bet."""
        # 55% win probability with +150 odds = positive EV
        result = calculate_expected_value(100, 150, 55.0)
        assert result > 0
        assert result == pytest.approx(37.5, rel=1e-2)

    def test_negative_ev_bet(self):
        """Test EV calculation for a negative expected value bet."""
        # 45% win probability with -110 odds = negative EV
        result = calculate_expected_value(100, -110, 45.0)
        assert result < 0
        assert result == pytest.approx(-14.09, rel=1e-2)

    def test_neutral_ev_bet(self):
        """Test EV calculation for a neutral (break-even) bet."""
        # 50% win probability with +100 odds = neutral EV
        result = calculate_expected_value(100, 100, 50.0)
        assert result == pytest.approx(0.0, abs=1e-2)
