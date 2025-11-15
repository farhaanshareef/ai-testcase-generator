# AI Test Case Generator

A web application that automatically generates comprehensive test cases from JIRA user stories using AI/LLM technology. Supports multiple LLM providers including OpenAI, Google Gemini, and local Ollama.

## 🚀 Features

- **Multiple Story Support**: Process multiple JIRA user stories at once (comma-separated IDs)
- **Multiple LLM Providers**: 
  - OpenAI GPT models
  - Google Gemini
  - Local Ollama (for on-premise deployments)
- **JIRA Integration**: Direct integration with JIRA API to fetch user stories
- **Excel Export**: Download generated test cases as Excel files
- **Rich UI**: Modern, responsive web interface
- **Error Handling**: Comprehensive error messages and troubleshooting tips

## 📁 Project Structure

```
llm_testing/
├── api/                    # Vercel serverless functions
│   └── index.py           # Vercel entry point
├── static/                 # Frontend static files
│   ├── style.css          # Stylesheet
│   └── script.js           # Frontend JavaScript
├── templates/              # Flask templates
│   └── index.html         # Main HTML template
├── docs/                   # Documentation
│   ├── README_WEB.md      # Web app documentation
│   ├── DEPLOY_COMMANDS.md # Deployment commands
│   └── ...                # Other docs
├── examples/               # Example scripts and test files
│   ├── thc_UI_project.py  # Original script reference
│   └── ...                # Other example files
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── runtime.txt            # Python version for Vercel
├── vercel.json            # Vercel configuration
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## 🛠️ Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- (Optional) Ollama installed locally if using local LLM
- JIRA account with API access
- (Optional) OpenAI or Gemini API key

## 📦 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd llm_testing
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (Optional)

```bash
cp .env.example .env
# Edit .env with your values (optional - see .env.example for details)
```

**Note**: Most configuration is done through the web interface. Environment variables are optional and mainly for advanced use cases.

## 🚀 Running Locally

### Start the Flask Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Using Local Ollama (Optional)

If you want to use local Ollama:

1. Install Ollama: https://ollama.ai
2. Pull a model: `ollama pull llama2` (or your preferred model)
3. Ensure Ollama is running: `ollama serve`
4. Select "Local (Ollama)" in the web interface

## 🌐 Deployment

### Deploy to Vercel

See detailed deployment instructions in `docs/DEPLOY_COMMANDS.md`

Quick steps:

```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Deploy
vercel --prod
```

## 📖 Usage

1. **Open the Application**: Navigate to the deployed URL or `http://localhost:5000`

2. **Enter JIRA Credentials**:
   - JIRA Domain: Your JIRA instance (e.g., `helicopter.atlassian.net`)
   - Email: Your JIRA email
   - API Token: Your JIRA API token ([How to get](https://id.atlassian.com/manage-profile/security/api-tokens))

3. **Enter Story ID(s)**:
   - Single story: `ND-100`
   - Multiple stories: `ND-99, ND-100`

4. **Select LLM Provider**:
   - **OpenAI**: Requires API key (starts with `sk-`)
   - **Gemini**: Requires API key
   - **Local (Ollama)**: Only available when running locally

5. **Generate Test Cases**: Click "Fetch Story & Generate Test Cases"

6. **Download Results**: Click "Download Excel" to export test cases

## 🔧 Configuration

### Environment Variables

See `.env.example` for all available environment variables. Most are optional:

- `SECRET_KEY`: Flask secret key (auto-generated if not set)
- `OLLAMA_ENDPOINT`: Custom Ollama endpoint (default: `http://localhost:11434/api/generate`)

### JIRA API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Copy the token (starts with `ATATT...`)

### LLM API Keys

- **OpenAI**: Get from https://platform.openai.com/api-keys
- **Gemini**: Get from https://makersuite.google.com/app/apikey

## 📝 API Endpoints

- `GET /` - Main web interface
- `POST /api/fetch-story` - Fetch user story from JIRA
- `POST /api/generate-test-cases` - Generate test cases using LLM
- `POST /api/download-excel` - Download test cases as Excel

## 🧪 Testing

Test files and example scripts are in the `examples/` directory.

## 📚 Documentation

- `docs/README_WEB.md` - Detailed web application documentation
- `docs/DEPLOY_COMMANDS.md` - Step-by-step deployment guide
- `.env.example` - Environment variables reference

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

[Add your license here]

## 🐛 Troubleshooting

### Common Issues

1. **"Story not found in JIRA"**
   - Verify JIRA credentials are correct
   - Check that the story ID exists and you have access
   - Ensure API token is valid (not expired)

2. **"API key is required"**
   - Make sure you've entered the API key for the selected LLM provider
   - For OpenAI, key should start with `sk-`
   - Remove any quotes around the API key

3. **"Ollama connection failed"**
   - Ensure Ollama is running: `ollama serve`
   - Check that the model is installed: `ollama list`
   - Verify the endpoint in `.env` if using custom server

4. **"No test cases generated"**
   - Check server logs for LLM response details
   - Try a different LLM provider
   - Verify the user story has sufficient detail

## 🔒 Security Notes

- Never commit `.env` file with real credentials
- API keys are sent to the backend but not stored
- Use HTTPS in production
- Set `SECRET_KEY` environment variable in production

## 📞 Support

For issues or questions, please open an issue in the repository.

