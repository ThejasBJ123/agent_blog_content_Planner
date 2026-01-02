# Agentic Blog Content Planner

A Streamlit-based application that helps you generate high-quality, SEO-friendly blog ideas and structured outlines using Google's Gemini AI.

## Features
- **Blog Title Generation**: 5 unique, SEO-friendly titles.
- **SEO Keywords**: Primary and supporting keywords with difficulty levels.
- **Structured Outline**: H1, H2, H3 sections with bullet points.
- **Intro Paragraph**: Engaging 120-160 word introduction.
- **Target Audience & Tone**: Suggestions for specific reader bases and tones.
- **Variant Mode**: Generate 3 different outline styles (Beginner, Technical, Business).

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **API Key Configuration**:
    -   Get a Gemini API Key from [Google AI Studio](https://aistudio.google.com/).
    -   Option 1: Enter it directly in the Sidebar of the app.
    -   Option 2: Create a `.env` file in the project root:
        ```bash
        GEMINI_API_KEY=your_key_here
        ```

3.  **Model Selection**:
    -   The app defaults to `gemini-pro`.
    -   The app includes automatic fallback logic: If `gemini-1.5-flash` or another model fails with a 404, it will automatically try `gemini-pro`.

## Running the App

Run the following command in your terminal:

```bash
streamlit run project.py
```

## Usage
1.  Enter a **Topic** in the main text field.
2.  (Optional) Select **Variant Mode** in the sidebar for multiple styles.
3.  Click **Generate Blog Plan**.
4.  View and Download the result.
