# AI Text Summariser

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-API-412991?style=flat&logo=openai&logoColor=white)

A production-ready web application that summarises long articles and documents using OpenAI's GPT models. Built with Python and Streamlit.

![Screenshot placeholder](https://via.placeholder.com/900x500?text=AI+Text+Summariser+Screenshot)

## Features

- **Flexible input** — Paste text directly or upload `.txt` / `.pdf` files (PDF text extracted automatically)
- **Live stats** — Real-time character and word count below the input area
- **Customisable summaries** — Choose bullet count (3–10), length (Short / Medium / Detailed), output language, and GPT model
- **Rich output** — TL;DR sentence, numbered bullet points, coloured theme badges, reading-time estimate, and token usage metrics
- **Export options** — Copy to clipboard via code block, download as `.txt` or `.md`
- **History** — Last 5 summaries stored in-session with expandable previews
- **Secure API key handling** — Keys loaded from `.env`; never hardcoded

## Prerequisites

- **Python 3.11+**
- An [OpenAI API key](https://platform.openai.com/api-keys)

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/ai-text-summariser.git
cd ai-text-summariser
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

```bash
cp .env.example .env
```

Edit `.env` and replace the placeholder with your real key:

```
OPENAI_API_KEY=sk-your-actual-key-here
```

### 5. Run the app

```bash
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

## Usage

1. Open the **Summarise** tab.
2. Paste text (at least 100 characters) or upload a `.txt` / `.pdf` file.
3. Adjust settings in the **sidebar** — bullet count, summary length, language, and model.
4. Click **Summarise ✨** and wait for the spinner to finish.
5. Review the TL;DR, bullet summary, themes, reading time, and token usage in the results panel.
6. Use **Copy Summary**, **Download as .txt**, or **Download as .md** to export.
7. Switch to the **History** tab to revisit up to 5 recent summaries.

## Project Structure

```
ai-text-summariser/
├── app.py              # Main Streamlit application
├── summariser.py       # OpenAI API logic
├── utils.py            # Helper functions (word count, PDF extraction, etc.)
├── requirements.txt    # Pinned Python dependencies
├── .env.example        # API key template (copy to .env)
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## Tech Stack

| Technology | Purpose |
|---|---|
| [Streamlit](https://streamlit.io/) | Web UI framework |
| [OpenAI Python SDK](https://github.com/openai/openai-python) | GPT API integration |
| [PyMuPDF](https://pymupdf.readthedocs.io/) | PDF text extraction |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Environment variable loading |

## License

MIT License — see [LICENSE](LICENSE) for details.
