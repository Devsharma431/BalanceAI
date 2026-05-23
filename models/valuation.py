import numpy as np
import yfinance as yf

class FinancialSuite:
    def __init__(self, ticker_symbol):
        self.ticker = yf.Ticker(ticker_symbol)
        self.info = self.ticker.info
        self.fin = self.ticker.financials
        self.bs = self.ticker.balance_sheet
        self.cf = self.ticker.cashflow

    def calculate_wacc(self):
        # Simplified WACC Calculation
        risk_free_rate = 0.04  # Assuming 4%
        beta = self.info.get('beta', 1.2)
        market_return = 0.10
        cost_of_equity = risk_free_rate + beta * (market_return - risk_free_rate)
        
        total_debt = self.bs.loc['Total Debt'].iloc[0] if 'Total Debt' in self.bs.index else 0
        mkt_cap = self.info.get('marketCap', 1)
        tax_rate = 0.25
        cost_of_debt = 0.05 # Estimated
        
        weight_equity = mkt_cap / (mkt_cap + total_debt)
        weight_debt = total_debt / (mkt_cap + total_debt)
        
        wacc = (weight_equity * cost_of_equity) + (weight_debt * cost_of_debt * (1 - tax_rate))
        return round(wacc, 4)

    def get_altman_z(self):
        try:
            total_assets = self.bs.loc['Total Assets'].iloc[0]
            re = self.bs.loc['Retained Earnings'].iloc[0]
            ebit = self.fin.loc['EBIT'].iloc[0]
            mkt_cap = self.info.get('marketCap', 0)
            total_liab = self.bs.loc['Total Liabilities Net Minority Interest'].iloc[0]
            sales = self.fin.loc['Total Revenue'].iloc[0]
            wc = self.bs.loc['Working Capital'].iloc[0] if 'Working Capital' in self.bs.index else (total_assets * 0.2)

            z = (1.2*(wc/total_assets)) + (1.4*(re/total_assets)) + (3.3*(ebit/total_assets)) + (0.6*(mkt_cap/total_liab)) + (1.0*(sales/total_assets))
            return round(z, 2)
        except: return "N/A"

    def simple_dcf(self, wacc):
        fcf = self.cf.loc['Free Cash Flow'].iloc[0] if 'Free Cash Flow' in self.cf.index else 0
        growth = 0.05
        terminal_growth = 0.02
        
        # 5 Year Projection
        projections = [fcf * (1 + growth)**i for i in range(1, 6)]
        dcf_val = sum([p / (1 + wacc)**i for i, p in enumerate(projections, 1)])
        
        # Terminal Value
        tv = (projections[-1] * (1 + terminal_growth)) / (wacc - terminal_growth)
        dcf_val += tv / (1 + wacc)**5
        return round(dcf_val / self.info.get('sharesOutstanding', 1), 2)