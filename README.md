# 📄 JSON → PDF Generator

A Streamlit web app that converts JSON files into formatted PDF documents, with live preview and adjustable rendering parameters.

---

## Features

- Upload multiple JSON files at once
- Adjustable PDF parameters (font size, margins, indentation)
- In-browser PDF preview before downloading
- Download files individually or all at once as a ZIP
- Error reporting per file

---

## Getting Started

### Prerequisites

- Python 3.8+

### Installation

```bash
pip install -r requirements.txt
```

### Run locally

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## Usage

1. **Upload** one or more `.json` files using the file uploader
2. **Adjust** the parameters in the sidebar if needed
3. Click **Générer les PDFs**
4. **Preview** each PDF directly in the browser
5. **Download** individually or as a ZIP archive

---

## Parameters

| Parameter | Default | Description |
|---|---|---|
| Font size | 7 pt | Reduce if lines are getting cut off |
| Left / Right margin | 2 cm | Reduce to fit more content horizontally |
| Top / Bottom margin | 2 cm | Reduce to fit more content vertically |
| JSON indentation | 2 | Lower value = shorter lines = less wrapping |
| Preview height | 650 px | Height of the in-browser PDF viewer |

> **Tip:** If lines are missing in the output PDF, try reducing the font size or margins first.

---

## Project Structure

```
Excel_To_Json_To_PDF/
├── app.py              # Streamlit application
├── requirements.txt    # Python dependencies
└── README.md
```

---

## Deployment

Deployable on [Streamlit Community Cloud](https://share.streamlit.io) for free:

1. Push this folder to a GitHub repository
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo and select `app.py`
4. Deploy

To prevent the app from going to sleep, set up a free monitor on [UptimeRobot](https://uptimerobot.com) pointing to your app URL.
