# Lyria MVP: Advanced Audio Editor

This project is a functional prototype (MVP) that integrates the Lyria generative audio model (Google DeepMind) with an advanced editing workflow. It allows users to generate music via text prompts, segment the track, regenerate specific parts, and seamlessly merge them using signal processing algorithms (Smart Stitching).

## Prerequisites

- Miniconda or Anaconda installed.
- A Google API Key with access to the `lyria-realtime-exp` model (Vertex AI / Gemini API).

## Installation

Follow these steps to configure the exact execution environment to avoid audio dependency conflicts.

### 1. Create the Virtual Environment
It is critical to install `ffmpeg` from the `conda-forge` channel during environment creation to ensure audio libraries work correctly on Windows.

Open your terminal (Anaconda Prompt or Shell) and run:

conda create -n lyria_mvp -c conda-forge python=3.11 ffmpeg

### 2. Activate the Environment

conda activate lyria_mvp

### 3. Install Python Libraries

pip install streamlit websockets pydub

## API Key Configuration

The project requires your Google API Key to function. The code looks for an environment variable named `GOOGLE_API_KEY`.

### Persistent Configuration
This saves the key inside the environment so you do not have to type it every time.

1. Run the following command (replace `YOUR_REAL_KEY` with your actual API Key):

conda env config vars set GOOGLE_API_KEY="YOUR_REAL_KEY"

2. Important: You must reactivate the environment for the change to take effect:

conda deactivate
conda activate lyria_mvp

## Usage

To start the editor's web interface:

1. Ensure you are in the project folder.
2. Run the command:

streamlit run app.py

This will automatically open the application in your default browser (usually at http://localhost:8501).

## Project Structure

- app.py: Main interface (Frontend with Streamlit) and state logic.
- lyria_generator.py: WebSocket client communicating with the Google Lyria API.
- audio_utils.py: Audio processing engine (DSP) handling cutting, mixing, and crossfading.