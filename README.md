# TSLA Covered Call Options Strategy - Backtest & Analysis

My Python project prices options using the Black-Scholes formula then backtests a rolling covered call strategy on Tesla (TSLA) stock from 2018–2026, comparing it against a simple buy-and-hold approach.

![Strategy vs Buy-and-Hold](TSLA_covered_call_strategy_chart.png)

## Walkthrough:

1. **Pulls real historical price data**:  TSLA (2018–2026) using `yfinance`.
2. **Calculates volatility**: first as a single full-period figure, then as a rolling 90-day measure that more accurately reflects changing market conditions.
3. **Implements the Black-Scholes model**: call options are priced using a Black-Scholes model implemented from scratch.
4. **Backtests a rolling covered call strategy**: simulates selling a 5% out-of-the-money call option monthly (~30 days), collecting the premium, and accounting for whether the option is exercised at expiry.
5. **Compares strategy performance to buy-and-hold**: runs both simulations over the total period.
6. **Tests sensitivity to strike distance** (5%, 10%, 15%, 50% out-of-the-money) to check the validity of the result.
7. **Visualises both strategies' cumulative value over time**.

## Key results

| Strategy | Total Return (per share) |
|---|---|
| Covered Call (5% OTM) | $268.55 |
| Covered Call (10% OTM) | $296.86 |
| Covered Call (15% OTM) | $318.71 |
| Covered Call (50% OTM) | $457.48 |
| Buy-and-Hold | $467.36 |

**Findings:** The covered call strategy  underperformed a buy-and-hold approach across every strike distance tested. Strategy returns did converge towards buy-and-hold's as strikes moved further out of the money (reducing upside capping).

Given Tesla's high-growth, high-volatility nature, these results were expected. Tesla's largest gains materialised in short, sharp rallies. The capped upside of the covered call strategy meant it failed to capture these surges. The unrealised gains were too significant to be offset by the premiums collected.

## Risk-adjusted performance

Analysing total return in isolation obscures some other key metrics that actually favour the covered call strategy. Looking at the 5% OTM strategy specifically:

- **Return volatility:** the strategy's period returns had a standard deviation of ~21.2. contrast this to the staggering ~37.6 for buy-and-hold and we see that the strategy provided a roughly 44% lower volatility.

This reflects the real-world case for covered calls: they're not designed for generating maximum potential returns. Instead they're a tool that provide more consistent, lower-risk  returns, in exchange for giving up some upside in the largest rallies. Tesla is an outlier in recent history so it is unsurprising that given such large rallies the strategy failed to keep pace with simply buying and holding the share. (Note that a portion of the lower risk is lost upward volatility. A future update to the model would see downside deviation used as the risk factor).

## Rolling vs. static volatility

The earlier versions of my model used a single volatility figure (calculated as the average across the full 2018–2026 period) for every month's option pricing. Upgrading to a rolling 90-day volatility measure, by adding an initial burn in period, enables the model to respond to actual changing market conditions (recent bullish periods vs the bearish 2022 market). 

 This alteration caused the total strategy return to fall ($268.55 vs. $291.91 originally). The original model overpriced the options during the less volatile periods, collecting extra premium that outweighed the missed premiums from the under-priced, rally periods. Thus the fixed-volatility version overstated performance by smoothing over this dynamic.

## Model simplifications/ assumptions

- **Risk-free rate is fixed**: The model uses 4.5% throughout, rather than using actual historical Treasury yields (which varied significantly, particularly during the 2022–23 rate hiking cycle).
- **Premiums are priced under realised volatility**: Since real world options are priced using market-derived implied volatility (which is persistently higher than realised volatility) the model's assumption of zero volatility risk premium likely widened the underperformance gap between the strategies.
- **Options are European-style**: This model operates with options that can be  exercised only at expiry, rather than American-style (exercisable any time). Note since TSLA is non-dividend paying it would be suboptimal to exercise before expiry, so assumption holds.
- **No transaction costs or bid-ask spreads**
- **Returns are measured in absolute dollar terms**: Later years contribute disproportionately to the total return.

## Tech stack

Python, pandas, NumPy, SciPy, yfinance, Matplotlib.
