
from src.evaluate_trades import evaluate_trade

def main():
    print("\n===== PHASE 6: TRADE EVALUATION =====")

    trade_result = evaluate_trade(
        team_a_id=8,
        team_b_id=1,
        team_a_sends=[4430737], # Kyren Williams
        team_b_sends=[4361307], # Trey McBride
    )

    print("\n===== TRADE DETAILS =====")
    print(f"Team 8 sends: {trade_result['team_a_sends']}")
    print(f"Team 1 sends: {trade_result['team_b_sends']}")

    print("\n===== PPG IMPACT =====")
    print(
        f"Team 8 PPG change: "
        f"{trade_result['team_a_ppg_change']:+.2f}"
    )
    print(
        f"Team 1 PPG change: "
        f"{trade_result['team_b_ppg_change']:+.2f}"
    )

if __name__ == "__main__":
    main()
