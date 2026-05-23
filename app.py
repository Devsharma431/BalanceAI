from flask import Flask, render_template, request
import yfinance as yf
import pandas as pd

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/report', methods=['POST'])
def report():
    ticker_symbol = request.form.get('company').upper().strip()
    
    try:
        ticker = yf.Ticker(ticker_symbol)
        
        # Fetching Balance Sheet
        # .T transposes it so categories are columns (easier to read)
        balance_sheet = ticker.balance_sheet
        if balance_sheet.empty:
            return render_template('index.html', error="Could not find balance sheet for this ticker.")
        
        # Fetching 1 Year of Weekly Stock Data
        history = ticker.history(period="1y", interval="1wk")
        
        # Format DataFrames for the web
        bs_html = balance_sheet.to_html(classes='table table-sm table-hover table-striped mt-3')
        history_html = history.to_html(classes='table table-sm table-bordered table-striped mt-3')

        return render_template('report.html', 
                               symbol=ticker_symbol, 
                               balance_sheet=bs_html, 
                               history=history_html)
    
    except Exception as e:
        return render_template('index.html', error=f"An error occurred: {str(e)}")

if __name__ == '__main__':
    app.run(debug=True)