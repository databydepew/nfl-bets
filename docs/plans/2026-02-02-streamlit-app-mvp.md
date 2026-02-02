# Streamlit Betting Calculator MVP Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build an interactive Streamlit web application for analyzing NFL Super Bowl bets with 3 tabs: Bet Setup, Scenarios Explorer, and Results Analysis.

**Architecture:** Pydantic models for data validation, JSON file for default bets, Streamlit session state for bet configurations, existing utility functions for calculations, Plotly for visualizations.

**Tech Stack:** Python 3.14, Streamlit 1.31, Pydantic, Pandas, Plotly

---

## Task 1: Add Pydantic Dependency

**Files:**
- Modify: `requirements.txt`

**Step 1: Add pydantic to requirements**

Add this line to `requirements.txt`:
```
pydantic==2.5.3
```

**Step 2: Install dependencies**

Run: `source venv/bin/activate && pip install pydantic==2.5.3`
Expected: "Successfully installed pydantic-2.5.3"

**Step 3: Commit**

```bash
git add requirements.txt
git commit -m "deps: add pydantic for data validation"
```

---

## Task 2: Create Bet Data Model

**Files:**
- Create: `models/__init__.py`
- Create: `models/bet.py`
- Create: `tests/test_bet_model.py`

**Step 1: Write the failing test**

Create `tests/test_bet_model.py`:
```python
"""Tests for Bet data model."""

import pytest
from pydantic import ValidationError
from models.bet import Bet


def test_bet_creation_with_valid_data():
    """Test creating a bet with valid data."""
    bet = Bet(
        name="Test Bet",
        odds=-110,
        category="Conservative",
        wager=10.0,
        risk_rating=5
    )
    assert bet.name == "Test Bet"
    assert bet.odds == -110
    assert bet.category == "Conservative"
    assert bet.wager == 10.0
    assert bet.risk_rating == 5


def test_bet_validates_odds_range():
    """Test that odds must be within -500 to +5000."""
    # Valid negative odds
    Bet(name="Test", odds=-500, category="Conservative", wager=10.0, risk_rating=5)

    # Valid positive odds
    Bet(name="Test", odds=5000, category="Longshot", wager=10.0, risk_rating=5)

    # Invalid: too low
    with pytest.raises(ValidationError):
        Bet(name="Test", odds=-600, category="Conservative", wager=10.0, risk_rating=5)

    # Invalid: too high
    with pytest.raises(ValidationError):
        Bet(name="Test", odds=6000, category="Longshot", wager=10.0, risk_rating=5)


def test_bet_validates_wager_range():
    """Test that wager must be between 0 and 50."""
    # Valid wager
    Bet(name="Test", odds=-110, category="Conservative", wager=25.0, risk_rating=5)

    # Invalid: negative
    with pytest.raises(ValidationError):
        Bet(name="Test", odds=-110, category="Conservative", wager=-1.0, risk_rating=5)

    # Invalid: too high
    with pytest.raises(ValidationError):
        Bet(name="Test", odds=-110, category="Conservative", wager=51.0, risk_rating=5)


def test_bet_validates_risk_rating():
    """Test that risk_rating must be 1-10."""
    # Valid risk rating
    Bet(name="Test", odds=-110, category="Conservative", wager=10.0, risk_rating=1)
    Bet(name="Test", odds=-110, category="Conservative", wager=10.0, risk_rating=10)

    # Invalid: too low
    with pytest.raises(ValidationError):
        Bet(name="Test", odds=-110, category="Conservative", wager=10.0, risk_rating=0)

    # Invalid: too high
    with pytest.raises(ValidationError):
        Bet(name="Test", odds=-110, category="Conservative", wager=10.0, risk_rating=11)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_bet_model.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'models'"

**Step 3: Create models package**

Create `models/__init__.py`:
```python
"""Data models for betting calculator."""
```

**Step 4: Write Bet model implementation**

Create `models/bet.py`:
```python
"""Bet data model with validation."""

from pydantic import BaseModel, Field


class Bet(BaseModel):
    """
    Represents a single bet with odds, wager, and metadata.

    Attributes:
        name: Description of the bet (e.g., "Sam Darnold Under 228.5 Pass Yds")
        odds: American odds format (negative for favorites, positive for underdogs)
        category: Risk category ("Conservative", "Medium", "Longshot")
        wager: Amount wagered in dollars
        risk_rating: Subjective risk rating from 1 (safest) to 10 (riskiest)
    """
    name: str
    odds: int = Field(ge=-500, le=5000, description="American odds")
    category: str
    wager: float = Field(ge=0, le=50, description="Wager amount in dollars")
    risk_rating: int = Field(ge=1, le=10, description="Risk rating 1-10")
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/test_bet_model.py -v`
Expected: All tests PASS (4 passed)

**Step 6: Commit**

```bash
git add models/ tests/test_bet_model.py
git commit -m "feat: add Bet Pydantic model with validation"
```

---

## Task 3: Create Default Bets JSON File

**Files:**
- Create: `data/default_bets.json`

**Step 1: Create data directory and JSON file**

Create `data/default_bets.json`:
```json
[
  {
    "name": "Sam Darnold Under 228.5 Pass Yds",
    "odds": -113,
    "category": "Conservative",
    "wager": 7.0,
    "risk_rating": 6
  },
  {
    "name": "Drake Maye Over 33.5 Rush Yds",
    "odds": -114,
    "category": "Medium",
    "wager": 12.0,
    "risk_rating": 5
  },
  {
    "name": "Any Player 4+ Sacks",
    "odds": 3000,
    "category": "Longshot",
    "wager": 1.0,
    "risk_rating": 9
  }
]
```

**Step 2: Verify JSON is valid**

Run: `python -m json.tool data/default_bets.json`
Expected: Formatted JSON output without errors

**Step 3: Commit**

```bash
git add data/default_bets.json
git commit -m "data: add Super Bowl 60 default bets"
```

---

## Task 4: Update Scenarios Module for American Odds

**Files:**
- Modify: `utils/scenarios.py`
- Modify: `tests/test_scenarios.py`

**Step 1: Write test for American odds support**

Add to the end of `tests/test_scenarios.py`:
```python


def test_generate_all_scenarios_with_american_odds():
    """Test scenario generation with American odds format."""
    from utils.calculations import calculate_payout

    bets = [
        {"name": "Bet 1", "stake": 10, "odds": -110},  # American odds
        {"name": "Bet 2", "stake": 5, "odds": 200},    # American odds
    ]

    scenarios = generate_all_scenarios(bets)

    # Should generate 2^2 = 4 scenarios
    assert len(scenarios) == 4

    # Check first scenario (both win)
    scenario = scenarios[0]
    assert scenario["outcomes"] == [True, True]

    # Verify profits calculated correctly with American odds
    expected_profit_bet1 = calculate_payout(10, -110, True)
    expected_profit_bet2 = calculate_payout(5, 200, True)

    assert abs(scenario["profits"][0] - expected_profit_bet1) < 0.01
    assert abs(scenario["profits"][1] - expected_profit_bet2) < 0.01
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_scenarios.py::test_generate_all_scenarios_with_american_odds -v`
Expected: FAIL (function treats odds as decimal multipliers)

**Step 3: Update scenarios.py to use calculate_payout**

Modify `utils/scenarios.py` - replace the entire function:
```python
def generate_all_scenarios(bets):
    """
    Generate all possible win/loss combinations for multiple bets.

    Args:
        bets: List of bet dictionaries with 'stake', 'odds' (American format), and 'name'

    Returns:
        List of scenario dictionaries, each containing:
        - outcomes: List of booleans (True=win, False=loss)
        - returns: List of return amounts for each bet
        - profits: List of profit/loss amounts for each bet
        - description: Human-readable description of the scenario
        - bet_names: List of bet names for display

    Example:
        >>> bets = [
        ...     {"name": "Bet 1", "stake": 10, "odds": -110},
        ...     {"name": "Bet 2", "stake": 5, "odds": 200}
        ... ]
        >>> scenarios = generate_all_scenarios(bets)
        >>> len(scenarios)
        4
    """
    from utils.calculations import calculate_payout

    num_bets = len(bets)

    # Generate all possible win/loss combinations using itertools.product
    # product([True, False], repeat=3) generates all 2^3 combinations
    all_outcomes = list(itertools.product([True, False], repeat=num_bets))

    scenarios = []

    for outcomes in all_outcomes:
        # Calculate returns and profits for each bet in this scenario
        returns = []
        profits = []
        bet_names = []

        for i, bet in enumerate(bets):
            stake = bet["stake"]
            odds = bet["odds"]
            name = bet.get("name", f"Bet {i+1}")
            won = outcomes[i]

            # Use calculate_payout for American odds
            profit = calculate_payout(stake, odds, won)

            if won:
                bet_return = stake + profit
            else:
                bet_return = 0

            returns.append(bet_return)
            profits.append(profit)
            bet_names.append(name)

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
            "bet_names": bet_names,
        }

        scenarios.append(scenario)

    return scenarios
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_scenarios.py::test_generate_all_scenarios_with_american_odds -v`
Expected: PASS

**Step 5: Run all scenario tests**

Run: `pytest tests/test_scenarios.py -v`
Expected: Some tests may fail due to API changes (decimal odds vs American)

**Step 6: Update existing test to work with changes**

If `test_generate_all_scenarios` fails, update it in `tests/test_scenarios.py`:
```python
def test_generate_all_scenarios():
    """Test generating all win/loss scenarios for multiple bets."""
    bets = [
        {"name": "Bet A", "stake": 100, "odds": 2.0},
        {"name": "Bet B", "stake": 50, "odds": 1.5},
    ]

    scenarios = generate_all_scenarios(bets)

    # Should generate 2^2 = 4 scenarios
    assert len(scenarios) == 4

    # Verify all scenarios have required keys
    for scenario in scenarios:
        assert "outcomes" in scenario
        assert "returns" in scenario
        assert "profits" in scenario
        assert "description" in scenario
        assert "bet_names" in scenario
        assert len(scenario["outcomes"]) == 2
        assert len(scenario["returns"]) == 2
        assert len(scenario["profits"]) == 2

    # Check specific scenarios exist (both win, both lose, mixed)
    outcomes_list = [tuple(s["outcomes"]) for s in scenarios]
    assert (True, True) in outcomes_list
    assert (False, False) in outcomes_list
    assert (True, False) in outcomes_list
    assert (False, True) in outcomes_list
```

**Step 7: Run all tests again**

Run: `pytest tests/test_scenarios.py -v`
Expected: All tests PASS

**Step 8: Commit**

```bash
git add utils/scenarios.py tests/test_scenarios.py
git commit -m "feat: update scenarios to support American odds format"
```

---

## Task 5: Create Streamlit App Structure

**Files:**
- Create: `app.py`

**Step 1: Create basic app structure with tabs**

Create `app.py`:
```python
"""
NFL Super Bowl Betting Calculator
Interactive Streamlit application for analyzing betting strategies.
"""

import streamlit as st
import json
import pandas as pd
from models.bet import Bet
from utils.calculations import calculate_implied_probability, calculate_payout
from utils.scenarios import generate_all_scenarios


# Page configuration
st.set_page_config(
    page_title="NFL Betting Calculator",
    page_icon="🏈",
    layout="wide"
)


def load_default_bets():
    """Load default bets from JSON file."""
    with open('data/default_bets.json', 'r') as f:
        data = json.load(f)
    return [Bet(**bet) for bet in data]


def initialize_session_state():
    """Initialize session state with default bets."""
    if 'bets' not in st.session_state:
        st.session_state.bets = load_default_bets()


def main():
    """Main application entry point."""
    initialize_session_state()

    st.title("🏈 NFL Super Bowl Betting Calculator")
    st.markdown("Analyze your betting strategy with customizable odds and comprehensive statistics")

    # Create tabs
    tab1, tab2, tab3 = st.tabs([
        "⚙️ Bet Setup",
        "🎲 Scenarios Explorer",
        "📊 Results Analysis"
    ])

    with tab1:
        render_bet_setup()

    with tab2:
        render_scenarios_explorer()

    with tab3:
        render_results_analysis()


def render_bet_setup():
    """Render Tab 1: Bet Setup."""
    st.header("Bet Setup")
    st.write("Configure your wagers and odds for each bet.")

    # TODO: Implement bet setup UI
    st.info("Bet setup UI coming soon...")


def render_scenarios_explorer():
    """Render Tab 2: Scenarios Explorer."""
    st.header("Scenarios Explorer")
    st.write("Explore different win/loss scenarios.")

    # TODO: Implement scenarios UI
    st.info("Scenarios UI coming soon...")


def render_results_analysis():
    """Render Tab 3: Results Analysis."""
    st.header("Results Analysis")
    st.write("Statistical breakdown and visualizations.")

    # TODO: Implement results analysis UI
    st.info("Results analysis UI coming soon...")


if __name__ == "__main__":
    main()
```

**Step 2: Test the app runs**

Run: `streamlit run app.py`
Expected: Browser opens with 3 tabs showing placeholder text

**Step 3: Stop the app and commit**

Press Ctrl+C to stop the server.

```bash
git add app.py
git commit -m "feat: create basic Streamlit app structure with tabs"
```

---

## Task 6: Implement Bet Setup Tab (Tab 1)

**Files:**
- Modify: `app.py`

**Step 1: Add helper function for category badge color**

Add this function after `initialize_session_state()`:
```python


def get_category_color(category: str) -> str:
    """Get color for category badge."""
    colors = {
        "Conservative": "green",
        "Medium": "orange",
        "Longshot": "red"
    }
    return colors.get(category, "gray")
```

**Step 2: Implement bet card rendering**

Replace the `render_bet_setup()` function:
```python
def render_bet_setup():
    """Render Tab 1: Bet Setup."""
    st.header("Bet Setup")
    st.write("Configure your wagers and odds for each bet.")

    # Display each bet
    for idx, bet in enumerate(st.session_state.bets):
        with st.container():
            # Category badge and bet name
            col_badge, col_name = st.columns([1, 4])
            with col_badge:
                st.markdown(
                    f":{get_category_color(bet.category)}[**{bet.category}**]"
                )
            with col_name:
                st.markdown(f"### {bet.name}")

            # Sliders in two columns
            col1, col2 = st.columns(2)

            with col1:
                new_wager = st.slider(
                    "Wager ($)",
                    min_value=0.0,
                    max_value=50.0,
                    value=float(bet.wager),
                    step=0.5,
                    key=f"wager_{idx}"
                )
                # Update bet if changed
                if new_wager != bet.wager:
                    st.session_state.bets[idx].wager = new_wager

            with col2:
                new_odds = st.slider(
                    "Odds",
                    min_value=-500,
                    max_value=5000,
                    value=int(bet.odds),
                    step=5,
                    key=f"odds_{idx}",
                    help="American odds format: negative for favorites, positive for underdogs"
                )
                # Update bet if changed
                if new_odds != bet.odds:
                    st.session_state.bets[idx].odds = new_odds

            # Live calculations
            current_bet = st.session_state.bets[idx]
            implied_prob = calculate_implied_probability(current_bet.odds)
            potential_profit = calculate_payout(current_bet.wager, current_bet.odds, won=True)

            col_calc1, col_calc2 = st.columns(2)
            with col_calc1:
                st.metric("Implied Probability", f"{implied_prob:.1f}%")
            with col_calc2:
                st.metric("Potential Profit (if win)", f"${potential_profit:.2f}")

            st.divider()

    # Summary section
    st.subheader("Summary")
    total_wager = sum(bet.wager for bet in st.session_state.bets)
    st.metric("Total Wagered", f"${total_wager:.2f}")

    if total_wager > 100:
        st.warning("⚠️ Total wager exceeds $100")
```

**Step 3: Test the bet setup tab**

Run: `streamlit run app.py`
Expected:
- See 3 bets with category badges
- Sliders for wager ($0-$50) and odds (-500 to 5000)
- Live updating implied probability and potential profit
- Total wager summary at bottom

**Step 4: Verify slider updates work**

In the browser:
- Move wager slider for "Sam Darnold" bet
- Verify potential profit updates immediately
- Move odds slider
- Verify implied probability updates immediately

**Step 5: Stop app and commit**

Press Ctrl+C.

```bash
git add app.py
git commit -m "feat: implement bet setup tab with live calculations"
```

---

## Task 7: Implement Manual Scenario Builder (Tab 2, Part 1)

**Files:**
- Modify: `app.py`

**Step 1: Add helper function for manual scenario calculation**

Add this function before `render_scenarios_explorer()`:
```python


def calculate_manual_scenario(outcomes: list[bool]) -> dict:
    """
    Calculate outcome for a manually selected scenario.

    Args:
        outcomes: List of booleans (True=win, False=loss) for each bet

    Returns:
        Dictionary with investment, return, profit, and ROI
    """
    bets = st.session_state.bets
    total_investment = sum(bet.wager for bet in bets)
    total_return = 0

    for i, bet in enumerate(bets):
        if outcomes[i]:  # Win
            profit = calculate_payout(bet.wager, bet.odds, won=True)
            total_return += bet.wager + profit
        # Loss contributes 0 to return

    net_profit = total_return - total_investment
    roi = (net_profit / total_investment * 100) if total_investment > 0 else 0

    return {
        "investment": total_investment,
        "return": total_return,
        "profit": net_profit,
        "roi": roi
    }
```

**Step 2: Implement manual scenario builder**

Replace `render_scenarios_explorer()`:
```python
def render_scenarios_explorer():
    """Render Tab 2: Scenarios Explorer."""
    st.header("Scenarios Explorer")

    # Section 1: Manual Scenario Builder
    st.subheader("Manual Scenario Builder")
    st.write("Select WIN or LOSS for each bet to see the outcome.")

    outcomes = []
    for idx, bet in enumerate(st.session_state.bets):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f"**{bet.name}**")
        with col2:
            result = st.selectbox(
                "Result",
                options=["WIN", "LOSS"],
                key=f"manual_outcome_{idx}",
                label_visibility="collapsed"
            )
            outcomes.append(result == "WIN")

    # Calculate and display results
    scenario = calculate_manual_scenario(outcomes)

    st.markdown("---")
    st.subheader("Results")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Investment", f"${scenario['investment']:.2f}")
    with col2:
        st.metric("Total Return", f"${scenario['return']:.2f}")
    with col3:
        profit_delta = scenario['profit']
        st.metric(
            "Net Profit",
            f"${abs(profit_delta):.2f}",
            delta=f"${profit_delta:.2f}",
            delta_color="normal" if profit_delta >= 0 else "inverse"
        )
    with col4:
        st.metric("ROI", f"{scenario['roi']:.1f}%")

    st.markdown("---")

    # Section 2: All Scenarios Table (placeholder)
    st.subheader("All Scenarios")
    st.info("All scenarios table coming next...")
```

**Step 3: Test manual scenario builder**

Run: `streamlit run app.py`
Expected:
- Navigate to "Scenarios Explorer" tab
- See 3 selectboxes for WIN/LOSS
- See 4 metrics updating as selections change
- Green delta for profit, red for loss

**Step 4: Test different scenarios**

In browser:
- Set all to WIN - verify positive profit
- Set all to LOSS - verify negative profit equal to total wager
- Mix WIN/LOSS - verify calculations update

**Step 5: Stop app and commit**

Press Ctrl+C.

```bash
git add app.py
git commit -m "feat: add manual scenario builder to tab 2"
```

---

## Task 8: Implement All Scenarios Table (Tab 2, Part 2)

**Files:**
- Modify: `app.py`

**Step 1: Add helper function to generate scenarios dataframe**

Add this function before `render_scenarios_explorer()`:
```python


def generate_scenarios_dataframe() -> pd.DataFrame:
    """
    Generate a DataFrame of all possible scenarios.

    Returns:
        DataFrame with columns: Scenario, Total Return, Net Profit, Probability
    """
    bets = st.session_state.bets

    # Convert bets to format expected by generate_all_scenarios
    bet_dicts = [
        {
            "name": bet.name,
            "stake": bet.wager,
            "odds": bet.odds
        }
        for bet in bets
    ]

    scenarios = generate_all_scenarios(bet_dicts)

    # Calculate total investment
    total_investment = sum(bet.wager for bet in bets)

    # Build dataframe rows
    rows = []
    for scenario in scenarios:
        # Create scenario description with checkmarks/X marks
        outcome_symbols = []
        for i, (outcome, name) in enumerate(zip(scenario["outcomes"], scenario["bet_names"])):
            # Shorten bet name for display
            short_name = name.split()[0:3]  # First 3 words
            short_name = " ".join(short_name)
            symbol = "✓" if outcome else "✗"
            outcome_symbols.append(f"{short_name} {symbol}")

        description = ", ".join(outcome_symbols)

        # Calculate metrics
        total_profit = sum(scenario["profits"])
        total_return = total_investment + total_profit

        # Calculate probability (product of individual implied probabilities)
        probability = 1.0
        for i, outcome in enumerate(scenario["outcomes"]):
            implied_prob = calculate_implied_probability(bets[i].odds) / 100
            if outcome:
                probability *= implied_prob
            else:
                probability *= (1 - implied_prob)

        rows.append({
            "Scenario": description,
            "Total Return": total_return,
            "Net Profit": total_profit,
            "Probability": probability * 100  # Convert to percentage
        })

    df = pd.DataFrame(rows)

    # Sort by net profit descending (best case first)
    df = df.sort_values("Net Profit", ascending=False).reset_index(drop=True)

    return df
```

**Step 2: Update render_scenarios_explorer to show table**

Replace the "Section 2" comment and placeholder in `render_scenarios_explorer()` with:
```python
    # Section 2: All Scenarios Table
    st.subheader("All Scenarios")
    st.write("All possible win/loss combinations sorted by profitability.")

    df = generate_scenarios_dataframe()

    # Format the dataframe for display
    st.dataframe(
        df.style.format({
            "Total Return": "${:.2f}",
            "Net Profit": "${:.2f}",
            "Probability": "{:.1f}%"
        }).background_gradient(
            subset=["Net Profit"],
            cmap="RdYlGn",
            vmin=df["Net Profit"].min(),
            vmax=df["Net Profit"].max()
        ),
        use_container_width=True,
        hide_index=True
    )

    # Highlight key scenarios
    best_case_idx = df["Net Profit"].idxmax()
    worst_case_idx = df["Net Profit"].idxmin()
    most_likely_idx = df["Probability"].idxmax()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Best Case",
            f"${df.loc[best_case_idx, 'Net Profit']:.2f}",
            help=df.loc[best_case_idx, "Scenario"]
        )
    with col2:
        st.metric(
            "Worst Case",
            f"${df.loc[worst_case_idx, 'Net Profit']:.2f}",
            help=df.loc[worst_case_idx, "Scenario"]
        )
    with col3:
        st.metric(
            "Most Likely Outcome",
            f"${df.loc[most_likely_idx, 'Net Profit']:.2f}",
            help=f"{df.loc[most_likely_idx, 'Probability']:.1f}% chance"
        )
```

**Step 3: Test all scenarios table**

Run: `streamlit run app.py`
Expected:
- Navigate to "Scenarios Explorer" tab
- Scroll to "All Scenarios" section
- See table with 8 rows (2^3 scenarios)
- Table sorted by Net Profit (best to worst)
- Color gradient: green for profit, red for loss
- 3 metrics showing best/worst/most likely cases

**Step 4: Verify table interactivity**

In browser:
- Click column headers to sort
- Hover over metrics to see tooltips
- Go back to Tab 1, change a wager
- Return to Tab 2, verify table updates

**Step 5: Stop app and commit**

Press Ctrl+C.

```bash
git add app.py
git commit -m "feat: add all scenarios table with probability calculations"
```

---

## Task 9: Implement Results Analysis Tab (Tab 3, Part 1 - Statistics)

**Files:**
- Modify: `app.py`

**Step 1: Add helper function for portfolio statistics**

Add this function before `render_results_analysis()`:
```python


def calculate_portfolio_statistics() -> dict:
    """
    Calculate key statistics for the entire betting portfolio.

    Returns:
        Dictionary with max_profit, max_loss, expected_value, breakeven_probability
    """
    bets = st.session_state.bets

    # Generate all scenarios
    bet_dicts = [
        {"name": bet.name, "stake": bet.wager, "odds": bet.odds}
        for bet in bets
    ]
    scenarios = generate_all_scenarios(bet_dicts)

    total_investment = sum(bet.wager for bet in bets)

    # Calculate statistics
    max_profit = max(sum(s["profits"]) for s in scenarios)
    max_loss = min(sum(s["profits"]) for s in scenarios)

    # Expected value: weighted average of outcomes by probability
    expected_value = 0
    breakeven_count = 0

    for scenario in scenarios:
        total_profit = sum(scenario["profits"])

        # Calculate probability of this scenario
        probability = 1.0
        for i, outcome in enumerate(scenario["outcomes"]):
            implied_prob = calculate_implied_probability(bets[i].odds) / 100
            if outcome:
                probability *= implied_prob
            else:
                probability *= (1 - implied_prob)

        expected_value += total_profit * probability

        # Count scenarios with positive profit
        if total_profit > 0:
            breakeven_count += probability

    breakeven_probability = breakeven_count * 100  # Convert to percentage

    return {
        "max_profit": max_profit,
        "max_loss": max_loss,
        "expected_value": expected_value,
        "breakeven_probability": breakeven_probability
    }
```

**Step 2: Implement statistics section**

Replace `render_results_analysis()`:
```python
def render_results_analysis():
    """Render Tab 3: Results Analysis."""
    st.header("Results Analysis")
    st.write("Statistical breakdown of your betting strategy.")

    # Calculate statistics
    stats = calculate_portfolio_statistics()

    # Section 1: Key Statistics
    st.subheader("Portfolio Statistics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Maximum Profit",
            f"${stats['max_profit']:.2f}",
            help="Best case scenario (all bets win)"
        )

    with col2:
        st.metric(
            "Maximum Loss",
            f"${abs(stats['max_loss']):.2f}",
            help="Worst case scenario (all bets lose)",
            delta=f"${stats['max_loss']:.2f}",
            delta_color="inverse"
        )

    with col3:
        ev_color = "normal" if stats['expected_value'] >= 0 else "inverse"
        st.metric(
            "Expected Value",
            f"${abs(stats['expected_value']):.2f}",
            help="Average expected profit/loss",
            delta=f"${stats['expected_value']:.2f}",
            delta_color=ev_color
        )

    with col4:
        st.metric(
            "Break-even Probability",
            f"{stats['breakeven_probability']:.1f}%",
            help="Chance of making a profit"
        )

    st.markdown("---")

    # Section 2: Visualization (placeholder)
    st.subheader("Payout Distribution")
    st.info("Payout distribution chart coming next...")
```

**Step 3: Test statistics display**

Run: `streamlit run app.py`
Expected:
- Navigate to "Results Analysis" tab
- See 4 statistics cards
- Max Profit shows positive value
- Max Loss shows negative delta (red)
- EV shows delta (green if positive, red if negative)
- Break-even probability as percentage

**Step 4: Verify statistics update**

In browser:
- Note current Expected Value
- Go to Tab 1, increase a wager
- Return to Tab 3, verify statistics changed
- Reset wager

**Step 5: Stop app and commit**

Press Ctrl+C.

```bash
git add app.py
git commit -m "feat: add portfolio statistics to results analysis"
```

---

## Task 10: Implement Payout Distribution Chart (Tab 3, Part 2)

**Files:**
- Modify: `app.py`

**Step 1: Add Plotly import**

At the top of `app.py`, add to the imports:
```python
import plotly.express as px
```

**Step 2: Add helper function for chart**

Add this function before `render_results_analysis()`:
```python


def create_payout_distribution_chart() -> px.bar:
    """
    Create a Plotly bar chart of payout distribution across all scenarios.

    Returns:
        Plotly figure object
    """
    df = generate_scenarios_dataframe()

    # Create bar chart
    fig = px.bar(
        df,
        x="Scenario",
        y="Net Profit",
        color="Net Profit",
        color_continuous_scale=["red", "yellow", "green"],
        color_continuous_midpoint=0,
        hover_data={
            "Net Profit": ":.2f",
            "Probability": ":.1f",
            "Total Return": ":.2f"
        },
        labels={
            "Net Profit": "Net Profit ($)",
            "Scenario": "Scenario"
        },
        title="Payout Distribution Across All Scenarios"
    )

    # Update layout
    fig.update_layout(
        xaxis_tickangle=-45,
        height=500,
        showlegend=False,
        xaxis_title="",
        yaxis_title="Net Profit ($)"
    )

    # Add horizontal line at y=0
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)

    return fig
```

**Step 3: Replace visualization placeholder**

In `render_results_analysis()`, replace the "Section 2" placeholder with:
```python
    # Section 2: Payout Distribution Visualization
    st.subheader("Payout Distribution")
    st.write("Visual breakdown of profit/loss across all possible scenarios.")

    fig = create_payout_distribution_chart()
    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Each bar represents one possible outcome. "
        "Green bars indicate profit, red bars indicate loss. "
        "Hover over bars to see detailed information."
    )
```

**Step 4: Test the chart**

Run: `streamlit run app.py`
Expected:
- Navigate to "Results Analysis" tab
- See interactive bar chart below statistics
- 8 bars representing all scenarios
- Color gradient: red (loss) → yellow (break-even) → green (profit)
- Horizontal dashed line at $0
- Hover shows detailed info

**Step 5: Test chart interactivity**

In browser:
- Hover over bars to see tooltips
- Zoom in/out using Plotly controls
- Pan the chart
- Go to Tab 1, change odds
- Return to Tab 3, verify chart updates

**Step 6: Stop app and commit**

Press Ctrl+C.

```bash
git add app.py
git commit -m "feat: add payout distribution chart to results analysis"
```

---

## Task 11: Final Testing and Documentation

**Files:**
- Modify: `README.md`

**Step 1: Test complete application flow**

Run: `streamlit run app.py`

Test the following workflow:
1. **Tab 1**: Adjust wagers and odds for all 3 bets
2. **Tab 2**:
   - Use manual scenario builder to test specific outcomes
   - Review all scenarios table
   - Verify best/worst/most likely metrics
3. **Tab 3**:
   - Check portfolio statistics update correctly
   - Verify chart reflects current bet configuration
4. Navigate between tabs multiple times
5. Reset all values and verify everything updates

Expected: All features work smoothly, no errors in console

**Step 2: Stop the app**

Press Ctrl+C.

**Step 3: Update README with usage instructions**

Replace the content in `README.md`:
```markdown
# NFL Super Bowl Betting Calculator

Interactive Streamlit app for analyzing betting strategies with customizable odds and comprehensive statistical analysis.

## Features

- **Bet Setup**: Configure wagers ($0-$50) and odds (-500 to +5000) for multiple bets
- **Manual Scenario Builder**: Test specific win/loss combinations
- **All Scenarios Analysis**: View all possible outcomes with probabilities
- **Portfolio Statistics**: Max profit/loss, expected value, break-even probability
- **Interactive Visualizations**: Payout distribution chart with Plotly

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run the application
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`.

## Pre-loaded Bets

The app comes with 3 Super Bowl 60 bets:

1. **Sam Darnold Under 228.5 Pass Yds** (-113 odds, $7 wager)
2. **Drake Maye Over 33.5 Rush Yds** (-114 odds, $12 wager)
3. **Any Player 4+ Sacks** (+3000 odds, $1 wager)

All values can be customized in the Bet Setup tab.

## Project Structure

```
nfl-bets/
├── app.py                    # Main Streamlit application
├── models/
│   └── bet.py               # Pydantic Bet model
├── utils/
│   ├── calculations.py      # Betting calculations
│   └── scenarios.py         # Scenario generation
├── data/
│   └── default_bets.json    # Pre-loaded bets
├── tests/                   # Test suite
├── docs/                    # Documentation
└── requirements.txt         # Python dependencies
```

## Running Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
pytest

# Run with coverage
pytest --cov=utils --cov=models
```

## Technology Stack

- **Python 3.14**
- **Streamlit 1.31** - Web framework
- **Pydantic 2.5** - Data validation
- **Pandas 2.2** - Data manipulation
- **Plotly 5.18** - Interactive visualizations
- **Pytest 8.0** - Testing

## Future Enhancements

- Add custom bet functionality
- Export scenarios to CSV
- Kelly Criterion optimal bet sizing
- Additional chart types (risk/reward scatter, probability curves)
- Save/load betting strategies
```

**Step 4: Commit README updates**

```bash
git add README.md
git commit -m "docs: update README with complete usage instructions"
```

**Step 5: Run all tests**

Run: `pytest -v`
Expected: All tests pass

**Step 6: Final commit check**

Run: `git log --oneline -15`
Expected: Should see ~11-12 commits for this implementation

---

## Task 12: Verification and Completion

**Step 1: Create verification checklist**

Create a file to verify all requirements:

Create `VERIFICATION.md`:
```markdown
# MVP Verification Checklist

## Core Functionality

- [ ] App loads without errors
- [ ] Three bets load from JSON file
- [ ] All three tabs are accessible

## Tab 1: Bet Setup

- [ ] Displays 3 bets with category badges (green/orange/red)
- [ ] Wager sliders work ($0-$50 range)
- [ ] Odds sliders work (-500 to +5000 range)
- [ ] Implied probability updates live
- [ ] Potential profit updates live
- [ ] Total wager summary displays correctly
- [ ] Warning shows when total > $100

## Tab 2: Scenarios Explorer

### Manual Scenario Builder
- [ ] Displays WIN/LOSS selectboxes for each bet
- [ ] Total Investment calculates correctly
- [ ] Total Return updates based on selections
- [ ] Net Profit shows correct value
- [ ] ROI percentage displays
- [ ] Profit shows green delta, loss shows red

### All Scenarios Table
- [ ] Displays 8 scenarios (2^3 combinations)
- [ ] Table sorted by Net Profit
- [ ] Color gradient applied (red to green)
- [ ] Probability column shows percentages
- [ ] Best case metric displays
- [ ] Worst case metric displays
- [ ] Most likely outcome metric displays
- [ ] Table is sortable by clicking columns

## Tab 3: Results Analysis

### Statistics
- [ ] Maximum Profit displays
- [ ] Maximum Loss displays with red delta
- [ ] Expected Value displays with appropriate delta color
- [ ] Break-even Probability displays as percentage

### Payout Distribution Chart
- [ ] Chart renders with 8 bars
- [ ] Color gradient from red to green
- [ ] Horizontal line at y=0
- [ ] Hover tooltips show details
- [ ] Chart is interactive (zoom, pan)

## Integration Tests

- [ ] Changing wager in Tab 1 updates Tab 2 scenarios
- [ ] Changing odds in Tab 1 updates Tab 3 statistics
- [ ] Changing values updates chart in Tab 3
- [ ] Navigation between tabs preserves state
- [ ] Multiple adjustments work smoothly

## Code Quality

- [ ] All tests pass (`pytest -v`)
- [ ] No errors in Streamlit console
- [ ] README is up to date
- [ ] Code is committed to git
```

**Step 2: Run through the checklist**

Run: `streamlit run app.py`

Go through each item in VERIFICATION.md and check them off.

**Step 3: Fix any issues found**

If any checklist items fail, create targeted fixes and commit them.

**Step 4: Add verification doc to repo**

```bash
git add VERIFICATION.md
git commit -m "docs: add MVP verification checklist"
```

**Step 5: Create final summary**

Run: `git log --oneline`

Expected output showing complete implementation history.

**Step 6: Tag the MVP release**

```bash
git tag -a v1.0.0-mvp -m "MVP release: Streamlit betting calculator with 3 tabs"
```

---

## Implementation Complete

The Streamlit betting calculator MVP is now complete with:

✅ Pydantic models for data validation
✅ JSON-based default bets
✅ Tab 1: Interactive bet setup with live calculations
✅ Tab 2: Manual scenario builder + all scenarios table
✅ Tab 3: Portfolio statistics + payout distribution chart
✅ Full test coverage for utilities
✅ Complete documentation

**Next Steps:**
- Deploy to Streamlit Cloud (optional)
- Add enhancements from design doc (expandable cards, additional charts, Kelly Criterion)
- Add custom bet functionality
