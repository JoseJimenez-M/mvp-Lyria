# Lyria MVP: Generative Audio Engine

## Overview
This repository contains the Proof of Concept (MVP) for Project Athena's Audio Module. It demonstrates a non-linear workflow for generative audio, allowing users to create, segment, and regenerate instrumental music tracks using high-fidelity AI models combined with custom Digital Signal Processing (DSP).

Current Status: Validation Phase / Prototype.

---

## Tech Stack & Requirements

The project is built using a Python-based microservice architecture.

* Core Logic: Python 3.10+
* Frontend Interface: Streamlit
* Audio Processing: FFmpeg / Pydub
* AI Integration: WebSockets (Async)

### Prerequisites
* Miniconda or Anaconda installed on the local machine.
* Google Cloud API Key with access to Vertex AI / Generative Language API.

---

## Installation Guide

Follow these steps to set up the execution environment.

### 1. Environment Setup
Create a new isolated environment. Note that ffmpeg is required for the DSP engine to function on Windows.

conda create -n lyria_mvp -c conda-forge python=3.11 ffmpeg <br>
conda activate lyria_mvp

### 2. Dependencies
Install the required Python packages:

pip install streamlit websockets pydub

### 3. Configuration
The application requires a valid API key to communicate with the generation backend.

# Set the environment variable
conda env config vars set GOOGLE_API_KEY="YOUR_API_KEY_HERE"

# Reactivate environment to apply changes
conda deactivate
conda activate lyria_mvp

---

## Usage

To launch the interactive interface:

streamlit run app.py

The application will launch in your default web browser at http://localhost:8501.

---

## Project Structure

A high-level overview of the codebase organization:

* app.py
    * Role: Application Entry Point & Frontend.
    * Description: Manages the user interface (UI), session state persistence, and orchestrates the interaction between the user and the backend logic.

* lyria_generator.py
    * Role: External API Client.
    * Description: Handles the asynchronous communication protocol with the AI model provider. Manages request payloads, parameter encoding, and binary stream decoding.

* audio_utils.py
    * Role: DSP Middleware (Signal Processing).
    * Description: Contains the proprietary logic for audio manipulation. Handles file I/O, segmentation calculations, and the Smart Stitching algorithms used to merge audio clips.

---

## Notes for Reviewers

* Temporary Storage: This MVP operates locally. Generated audio files (.wav) are stored in the root directory during the session and cleaned up upon termination or specific UI actions.
* Production Readiness: This code is structured for demonstration purposes. Integration into Athena requires containerization (Docker) and migration to a Stateless API architecture.
