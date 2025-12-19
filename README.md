# Analyst Report Generator (PDF) - Scaffold

This is a runnable scaffold for the **Analyst Report Generator (PDF)**:
- Streamlit UI to enter a ticker and date range
- Fetches data with `yfinance`
- Generates charts with `matplotlib`
- Calls Groq Llama 3 (you must provide your API key) to produce AI-written sections
- Produces a downloadable PDF using `reportlab`

## What's included
- app.py (Streamlit app)
- src/ (Python modules)
- tmp/ (temporary images & generated PDFs)
- requirements.txt
- .env.example

## Setup (Linux / macOS)
1. Clone or unzip the project.
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and set your Groq API key:
   ```
   cp .env.example .env
   # then edit .env and put your GROQ_API_KEY and GROQ_API_URL if needed
   ```
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Notes
- Do **not** commit your `.env` file or API keys.
- If Groq's API path/JSON differs from the wrapper, update src/llama_client.py accordingly.
- This scaffold uses a simple parsing strategy for Llama output — for production, instruct the model to return JSON and `json.loads()` the result.

## Recommended environment
- Use **VS Code** for development (best for editing multiple files, debugging, integrated terminal).
- Use **Jupyter** or **JupyterLab** for exploratory notebooks (data analysis, experimenting with prompts).

## License
MIT
