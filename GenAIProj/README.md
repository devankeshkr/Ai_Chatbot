# AI Wage Compliance & QA API

This is a FastAPI-based API for AI-powered wage compliance checking and question-answering related to labor laws and wage calculations.

## Features

- Wage compliance analysis
- Impact assessment for wage changes
- PF (Provident Fund) calculations
- AI-powered Q&A using Google Gemini
- Vector search using FAISS and sentence transformers

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key

## Setup Instructions

### 1. Clone or Download the Project

Ensure you have the project files in your local directory.

### 2. Create a Virtual Environment

It's recommended to use a virtual environment to manage dependencies.

```bash
python -m venv venv
```

Activate the virtual environment:

- On Windows:
  ```bash
  venv\Scripts\activate
  ```

- On macOS/Linux:
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### 4. Set Up API Key

This project uses Google Gemini API for AI functionality. You need to obtain an API key from [Google AI Studio](https://aistudio.google.com/).

#### Option 1: Set Environment Variable (Recommended)

Set the `GOOGLE_API_KEY` environment variable:

- On Windows (Command Prompt):
  ```cmd
  set GOOGLE_API_KEY=your_api_key_here
  ```

- On Windows (PowerShell):
  ```powershell
  $env:GOOGLE_API_KEY="your_api_key_here"
  ```

- On macOS/Linux:
  ```bash
  export GOOGLE_API_KEY=your_api_key_here
  ```

#### Option 2: Edit Configuration Files

Alternatively, you can directly edit the API key in the code:

1. Open `ai/genai_client.py`
2. Replace `"YOUR_API_KEY_HERE"` with your actual API key

3. Open `config.py`
4. Replace the `GEMINI_API_KEY` value with your actual API key

**Note:** Using environment variables is more secure and recommended for production use.

### 5. Run the Application

Start the FastAPI server:

```bash
python main.py
```

The API will be available at `http://127.0.0.1:8000`

### 6. API Endpoints

- `GET /` - Health check endpoint
- `POST /qa` - Ask questions about labor laws and wage compliance

Example usage with curl:

```bash
curl -X POST "http://127.0.0.1:8000/qa" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is the minimum wage in India?"}'
```

## Project Structure

- `main.py` - FastAPI application entry point
- `ai/` - AI-related modules (GenAI client, QA engine)
- `engine/` - Business logic engines (compliance, impact, calculations)
- `models/` - Pydantic models and schemas
- `config.py` - Configuration constants
- `requirements.txt` - Python dependencies

## Development

To run in development mode with auto-reload:

```bash
uvicorn main:app --reload
```

## License

[Add your license information here]