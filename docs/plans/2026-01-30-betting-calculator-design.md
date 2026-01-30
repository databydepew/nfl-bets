# Super Bowl Betting Calculator - Design Document

**Date:** 2026-01-30
**Project:** Interactive NFL Betting Analysis Tool
**Framework:** Python + Streamlit

## Overview

An interactive web application for analyzing NFL Super Bowl bets with customizable odds, wager amounts, and comprehensive statistical analysis. Pre-loaded with Super Bowl 60 (Seahawks vs. Patriots) bets but flexible for future use.

## Architecture

### Data Model

Each bet is represented as a structured object:

```python
Bet = {
    'name': str,           # "Sam Darnold Under 228.5 Pass Yds"
    'odds': int,           # -113 or +3000
    'category': str,       # "Conservative", "Medium", "Longshot"
    'wager': float,        # User-adjustable amount
    'statistical_case': str,
    'risk_rating': int     # 1-10
}
```

### Core Calculations Module

**Functions:**
- `calculate_implied_probability(odds)` - Handles both negative and positive odds formulas
- `calculate_payout(wager, odds, won)` - Returns profit for win/loss scenarios
- `calculate_expected_value(wager, odds, true_probability)` - EV calculation
- `generate_all_scenarios(bets)` - Creates all win/loss combinations (2^n scenarios)

**Formulas:**
- Negative odds: `IP = odds / (odds + 100) × 100`
- Positive odds: `IP = 100 / (odds + 100) × 100`

### Application Structure

**Tab-based Interface:**
1. **Bet Setup** - Configure wagers and odds
2. **Scenarios** - Explore win/loss outcomes
3. **Results Analysis** - Statistical breakdown and visualizations

**State Management:**
- Streamlit session state persists bet configurations across tabs
- Real-time updates as users adjust parameters

## Tab 1: Bet Setup

### UI Components

**Bet Cards (Expandable):**
Each bet displays in a collapsible card with:
- **Header**: Bet name + category badge (color-coded: green=Conservative, yellow=Medium, red=Longshot)
- **Odds Slider**: Range -500 to +5000 with direct input box
- **Wager Slider**: $0 to $50 range
- **Live Calculations**:
  - Implied Probability (auto-updates)
  - Potential Profit (if win)
  - Risk Rating visualization (progress bar 1-10)

### Default Bets (Pre-loaded)

1. **Conservative**: Sam Darnold Under 228.5 Pass Yds
   - Odds: -113
   - Default wager: $7
   - Risk: 6/10

2. **Medium (Value)**: Drake Maye Over 33.5 Rush Yds
   - Odds: -114
   - Default wager: $12
   - Risk: 5/10

3. **Longshot**: Any Player 4+ Sacks (Record Break)
   - Odds: +3000
   - Default wager: $1
   - Risk: 9/10

### Summary Section

- Total wager display (warning if >$100)
- "Reset to Recommended Strategy" button
- "Add Custom Bet" button for flexibility

## Tab 2: Scenarios Explorer

### Interactive Win/Loss Toggles

**Three-State Toggle System:**
- 🟢 **WIN** - Bet hits, calculates profit
- 🔴 **LOSS** - Bet loses, loses wager
- ⚪ **AUTO** - Uses probability for "all scenarios" mode

### Mode 1: Manual Scenario Builder

**User Controls:**
- Toggle each bet individually to WIN/LOSS
- Live results panel updates showing:
  - Total investment
  - Total return
  - Net profit/loss (color-coded)
  - ROI percentage

### Mode 2: All Scenarios Table

**Auto-Generated Outcomes:**
- Displays all 8 possible combinations (2³)
- Sortable table columns:
  - Scenario description (e.g., "Darnold✓, Maye✓, Sacks✗")
  - Total Return
  - Net Profit
  - Probability (product of individual probabilities)
- Highlights:
  - Best-case scenario
  - Worst-case scenario
  - Most likely outcome (highest probability)

## Tab 3: Results Analysis

### Section 1: Expected Value Analysis

**EV Table:**
For each bet, display:
- Implied Probability (from odds)
- Suggested True Probability (user-editable input field)
- Expected Value ($)
- EV percentage (+EV / -EV indicator)

**Portfolio Metrics:**
- Overall portfolio EV
- Warning indicators for highly negative EV bets

### Section 2: Visualizations

**Chart 1: Payout Distribution (Bar Chart)**
- X-axis: All 8 scenarios sorted by payout
- Y-axis: Net profit/loss
- Bar color intensity = probability (darker = more likely)

**Chart 2: Risk/Reward Scatter Plot**
- X-axis: Risk Rating (1-10)
- Y-axis: Potential ROI (%)
- Bubble size: Wager amount
- Helps identify value vs. risk balance

**Chart 3: Profit Probability Curve**
- Cumulative probability curve
- Shows likelihood of hitting profit thresholds
- Visualizes upside vs. downside risk

### Section 3: Risk Metrics

**Key Statistics:**
- Maximum loss (worst case scenario)
- Maximum profit (best case scenario)
- Break-even probability (% chance to profit overall)
- Kelly Criterion recommendation (optimal bet sizing based on edge)
- Bankroll risk percentage

## Technical Implementation Notes

### Dependencies

```python
streamlit              # Web app framework
pandas                # Data manipulation
numpy                 # Calculations
plotly                # Interactive charts
```

### File Structure

```
nfl-bets/
├── app.py                    # Main Streamlit app
├── models/
│   └── bet.py               # Bet data model
├── utils/
│   ├── calculations.py      # Core math functions
│   └── scenarios.py         # Scenario generation
├── data/
│   └── default_bets.json    # Pre-loaded Super Bowl bets
├── docs/
│   └── plans/
│       └── 2026-01-30-betting-calculator-design.md
└── requirements.txt
```

### Key Features

- **Responsive Design**: Works on desktop and mobile browsers
- **Real-time Updates**: All calculations update instantly as sliders move
- **Export Functionality**: Download scenarios as CSV
- **Shareable**: Can be deployed to Streamlit Cloud for easy sharing

## User Workflow

1. **Configure Bets** (Tab 1): Adjust wagers and odds, or keep defaults
2. **Explore Scenarios** (Tab 2): See specific outcomes or all possibilities
3. **Analyze Strategy** (Tab 3): Review statistical metrics and visualizations
4. **Refine**: Return to Tab 1 to optimize based on insights

## Success Criteria

- ✅ Pre-loaded with 3 Super Bowl 60 bets
- ✅ Customizable odds and wager amounts
- ✅ All 8 win/loss scenarios calculated
- ✅ Expected value analysis with user-editable true probabilities
- ✅ Interactive visualizations (3 charts minimum)
- ✅ Risk metrics and Kelly Criterion
- ✅ Clean, intuitive tabbed interface
- ✅ Ability to add custom bets for future use

## Future Enhancements (Out of Scope)

- Save/load betting strategies as presets
- Historical bet tracking
- Integration with live odds APIs
- Multi-game parlay calculator
- Bankroll management over time
