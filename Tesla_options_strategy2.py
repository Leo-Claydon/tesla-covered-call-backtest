import pandas as pd
import yfinance as yf
import numpy as np
from scipy.stats import norm

#phase 1
#data=yf.download("TSLA", start="2018-01-01", end="2026-01-01")
data = yf.download("TSLA", start="2017-07-01", end="2026-01-01")
#simplifying the columns:
data.columns= data.columns.get_level_values(0)
print(data.head())

#phase 2
data["daily return"]=data["Close"].pct_change()
daily_volatility=data["daily return"].std()
annual_volatility= daily_volatility*252**0.5
print("Daily Volatility:", daily_volatility)
print("Annual volatility:", annual_volatility)
data["rolling_volatility"]= (data["daily return"].rolling(window=90).std()*(252**0.5))
data = data[data.index >= "2018-01-01"]

#phase 3 (Black-Scholes function)
def black_scholes_call(S,K,T,r,Sigma):
    d1=(np.log(S/K)+(r+(Sigma**2)/2)*T)/(Sigma*np.sqrt(T))
    d2=(np.log(S/K)+(r-(Sigma**2)/2)*T)/(Sigma*np.sqrt(T))
    return S*norm.cdf(d1)-K*np.exp(-r*T)*norm.cdf(d2)
current_price = data["Close"].iloc[-1]
test_price = black_scholes_call(S=current_price, K=450, T=0.5, r=0.045, Sigma=annual_volatility)
print("Test call option price:", test_price)

#phase 4 
calendar_dates = pd.date_range(start=data.index[0], end=data.index[-1], freq="30D")
positions = data.index.get_indexer(calendar_dates, method="nearest")
roll_dates = data.index[positions]
print(roll_dates[:5])

strikes=[]
for date in roll_dates:
    price=data.loc[date, "Close"]
    strike= price*1.05
    strikes.append(strike)
print(strikes[:5])

premiums = []
for date, strike in zip(roll_dates, strikes):
    price = data.loc[date, "Close"]
    premium = black_scholes_call(S=price, K=strike, T=30/365, r=0.045, Sigma=  data.loc[date, "rolling_volatility"])#annual_volatility
    premiums.append(premium)
print(premiums[:5])

returns=[]
for i in range(len(roll_dates)-1):
    price0= data.loc[roll_dates[i], "Close"]
    price1= data.loc[roll_dates[i+1], "Close"]
    strike=strikes[i]
    premium=premiums[i]
    if price1<strike:
        period_return=(price1-price0)+premium
    else:
        period_return=(strike-price0)+premium
    returns.append(period_return)
print(returns[:5])

#phase 5
total_strategy_return=sum(returns)
print("Total strategy return:", total_strategy_return)

buy_and_hold_return= (data.loc[roll_dates[-1], "Close"]-data.loc[roll_dates[0], "Close"])
print("Buy-and-hold return:", buy_and_hold_return)

print("Covered call strategy total return:", total_strategy_return)
print("Buy-and-hold total return:", buy_and_hold_return)

#phase 8 
wins = 0
for r in returns:
    if r > 0:
        wins = wins + 1

win_rate = wins / len(returns)
print("Win rate:", win_rate)

returns_series = pd.Series(returns)
strategy_volatility = returns_series.std()

buy_hold_changes = []
for i in range(len(roll_dates)-1):
    change = data.loc[roll_dates[i+1], "Close"] - data.loc[roll_dates[i], "Close"]
    buy_hold_changes.append(change)

buy_hold_changes_series = pd.Series(buy_hold_changes)
buy_hold_volatility = buy_hold_changes_series.std()

print("Strategy return volatility:", strategy_volatility)
print("Buy-and-hold volatility:", buy_hold_volatility)


#phase 6 (Rolling volatility)
#data["rolling_volatility"]= (data["daily return"].rolling(window=90).std()*(252**0.5))
print(data[["Close", "rolling_volatility"]].head(100))

#phase 7 (Adjustables trike distance)
def run_covered_call_strategy(otm_percentage):
    strikes = []
    for date in roll_dates:
        price = data.loc[date, "Close"]
        strike = price * otm_percentage
        strikes.append(strike)

    premiums = []
    for date, strike in zip(roll_dates, strikes):
        price = data.loc[date, "Close"]
        premium = black_scholes_call(S=price, K=strike, T=30/365, r=0.045, Sigma=data.loc[date, "rolling_volatility"])
        premiums.append(premium)

    returns = []
    for i in range(len(roll_dates)-1):
        price0 = data.loc[roll_dates[i], "Close"]
        price1 = data.loc[roll_dates[i+1], "Close"]
        strike = strikes[i]
        premium = premiums[i]
        if price1 < strike:
            period_return = (price1 - price0) + premium
        else:
            period_return = (strike - price0) + premium
        returns.append(period_return)
    return sum(returns)

result_5pct = run_covered_call_strategy(1.05)
result_10pct = run_covered_call_strategy(1.10)
result_15pct = run_covered_call_strategy(1.15)
result_50pct= run_covered_call_strategy(1.5)

print("5% OTM strategy total return:", result_5pct)
print("10% OTM strategy total return:", result_10pct)
print("15% OTM strategy total return:", result_15pct)
print("50% OTM strategy total return", result_50pct)
print("Buy-and-hold total return:", buy_and_hold_return)

#phase 8 (Risk)
import matplotlib.pyplot as plt
strategy_value = [data.loc[roll_dates[0], "Close"]]
for r in returns:
    running_total = strategy_value[-1] + r
    strategy_value.append(running_total)

buy_and_hold_value = []
for date in roll_dates:
    buy_and_hold_value.append(data.loc[date, "Close"])

#phase 9 (Chart)
plt.figure(figsize=(12,6))
plt.plot(roll_dates, strategy_value, label="Covered Call Strategy", color="navy")   
plt.plot(roll_dates, buy_and_hold_value, label="Buy and Hold", color="#BCBCC2")        
plt.xlabel("Date")
plt.ylabel("Value ($ per share)")
plt.title("TSLA Covered Call Strategy vs Buy-and-Hold  (2018-2026)")
plt.legend()
plt.savefig("TSLA_covered_call_strategy_chart.png")
print("Chart saved as TSLA_covered_call_strategy_chart.png")
