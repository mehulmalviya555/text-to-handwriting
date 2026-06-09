# ContentReady Clone - Beat-synced Video Generator

A local web app that generates beat-synced short-form music videos. Fully local. Totally free.

## Prerequisites

1. Python 3.10+
2. **ffmpeg must be installed** and available in your system PATH.
   - **Windows:** `winget install ffmpeg`
   - **Mac:** `brew install ffmpeg`
   - **Linux:** `sudo apt install ffmpeg`

## Installation

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

*(Note: In case of `huggingface_hub` errors, run `pip install huggingface_hub==0.25.0`)*

## Running the App

Start the Gradio interface:

```bash
python app.py
```

Then, open your browser and navigate to: http://localhost:7860

## Important Notes
- **First Run:** The first time you run this app, `librosa` will download a model (~100MB) which is completely normal.
- **Output:** Your generated videos will be automatically saved in the `output/` directory.
