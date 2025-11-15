# JIRA Test Case Generator - Web Application

A beautiful web application that allows users to input JIRA user story IDs and generate comprehensive test cases automatically using AI.

🌐 **Live Demo**: [ai-test-generator.vercel.app](https://ai-test-generator.vercel.app)

## Features

- 🌐 **Web-based Interface**: User-friendly HTML/CSS/JavaScript frontend
- 🔐 **Secure Input**: Users enter their own JIRA credentials (token stored only in session)
- 📋 **JIRA Integration**: Fetches user stories directly from JIRA
- 🤖 **AI-Powered**: Generates test cases using Ollama (deepseek-r1:1.5b model)
- 📊 **Excel Export**: Download test cases as formatted Excel files
- 🎨 **Modern UI**: Beautiful, responsive design

## Prerequisites

1. **Python 3.8+** installed
2. **Ollama** running locally with the `deepseek-r1:1.5b` model
   - Install Ollama from https://ollama.ai
   - Pull the model: `ollama pull deepseek-r1:1.5b`

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start Ollama** (if not already running):
   ```bash
   ollama serve
   ```

## Running the Application

1. **Start the Flask server:**
   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## How to Use

1. **Enter JIRA Configuration:**
   - **JIRA Domain**: Your JIRA domain (e.g., `yourcompany.atlassian.net`)
   - **JIRA Email**: Your JIRA account email
   - **JIRA API Token**: Your JIRA API token ([How to get API token](https://id.atlassian.com/manage-profile/security/api-tokens))
   - **User Story ID**: The JIRA issue key (e.g., `FP2-1`, `ND-22`)

2. **Click "Fetch Story & Generate Test Cases"**

3. **View Results:**
   - Story details will be displayed
   - Generated test cases will appear below
   - Click "Download Excel" to save as Excel file

## API Endpoints

- `GET /` - Main web interface
- `POST /api/fetch-story` - Fetch a story from JIRA
- `POST /api/generate-test-cases` - Generate test cases for a story
- `POST /api/download-excel` - Download test cases as Excel file

## Project Structure

```
.
├── app.py                 # Flask backend application
├── templates/
│   └── index.html        # Main frontend HTML
├── static/
│   ├── style.css         # Styling
│   └── script.js         # Frontend JavaScript
├── requirements.txt       # Python dependencies
└── README_WEB.md         # This file
```

## Notes

- The JIRA token is only used for the API request and is not stored permanently
- Test cases are generated using Ollama running locally (requires internet for initial model download)
- Excel files are temporarily stored in the system temp directory
- Make sure Ollama is running before generating test cases

## Troubleshooting

**Error: "Authentication failed"**
- Check that your JIRA email and API token are correct
- Verify the API token has proper permissions

**Error: "Error calling Ollama API"**
- Ensure Ollama is running: `ollama serve`
- Verify the model is installed: `ollama list`
- Check that the model name in `app.py` matches your installed model

**Error: "Story not found"**
- Verify the story ID is correct
- Check that you have access to the story in JIRA

## Security Note

This application is designed for local/development use. For production:
- Use environment variables for sensitive configuration
- Implement proper session management
- Add authentication/authorization
- Use HTTPS
- Implement rate limiting

