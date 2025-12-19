import streamlit as st
from src.data_fetcher import fetch_history, fetch_basic_info
from src.analysis import compute_basic_metrics, plot_price_with_sma, plot_volume
from src.llama_client import call_llama
from src.pdf_generator import generate_pdf_report
import os
from datetime import date

st.set_page_config(page_title="Analyst Report Generator", layout="wide")

st.title("AI Analyst Report Generator (PDF)")
st.markdown("Generate a data-driven, AI-written investment report. Uses yfinance + Groq Llama 3 + reportlab.")

with st.sidebar:
    ticker = st.text_input("Ticker", value="AAPL").upper()
    start_date = st.date_input("Start date", value=date(2018,1,1))
    end_date = st.date_input("End date", value=date.today())
    generate = st.button("Generate Report")

if generate:
    with st.spinner("Fetching data..."):
        hist = fetch_history(ticker, start=start_date.isoformat(), end=end_date.isoformat())
        info = fetch_basic_info(ticker)
    if hist is None or hist.empty:
        st.error("No data found for that ticker.")
        st.stop()

    st.subheader("Price chart")
    chart1 = plot_price_with_sma(hist, ticker)
    chart2 = plot_volume(hist, ticker)
    st.image(chart1, use_column_width=True)

    st.subheader("Basic metrics")
    metrics = compute_basic_metrics(hist)
    st.json(metrics)

    # Compose prompt for Llama
    prompt = f"""
You are an equity research analyst. Produce short, clear, and professional sections for the ticker {ticker}.
Company info: {info}
Key metrics: {metrics}

Write sections:
1) executive_summary (2-4 sentences)
2) investment_thesis (bullet points)
3) bull_case (3 bullets)
4) bear_case (3 bullets)
5) key_risks (3 bullets)
6) recommendation (1-2 sentences, timeframe 12 months)
Be concise and factual. Use metrics above in the reasoning.
    """
    with st.spinner("Generating AI-written sections..."):
        try:
            ai_text = call_llama(prompt, max_tokens=600, temperature=0.0)
        except Exception as e:
            st.error(f"LLama/Groq call failed: {e}")
            ai_text = "(AI generation failed)"

    # Keep ai_text as a single section for the scaffold
    ai_sections = {"executive_summary": ai_text}

    # Show AI output
    st.subheader("AI Research Output")
    st.code(ai_text)

    # Build PDF
    st.subheader("Generate PDF")
    out_path = os.path.join("tmp", f"{ticker}_report.pdf")
    context = {
        "ticker": ticker,
        "company_info": info,
        "metrics": metrics,
        "charts": [chart1, chart2],
        "ai_sections": ai_sections
    }
    pdf_file = generate_pdf_report(out_path, context)
    with open(pdf_file, "rb") as f:
        pdf_bytes = f.read()
    st.download_button("Download PDF", data=pdf_bytes, file_name=f"{ticker}_report.pdf", mime="application/pdf")
