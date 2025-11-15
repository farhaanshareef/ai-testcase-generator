# Project Structure

This document describes the organization of the AI Test Case Generator project.

## Directory Structure

```
llm_testing/
│
├── api/                          # Vercel serverless functions
│   └── index.py                 # Vercel entry point (imports Flask app)
│
├── static/                       # Frontend static assets
│   ├── style.css                # Application stylesheet
│   └── script.js                # Frontend JavaScript logic
│
├── templates/                    # Flask HTML templates
│   └── index.html               # Main application page
│
├── docs/                         # Documentation files
│   ├── README_WEB.md            # Web application documentation
│   ├── DEPLOY_COMMANDS.md       # Deployment command reference
│   ├── DEPLOY_STEPS.md          # Step-by-step deployment guide
│   ├── DEPLOY.md                # Deployment overview
│   └── FIX_VERCEL_AUTH.md       # Vercel authentication troubleshooting
│
├── examples/                     # Example scripts and test files
│   ├── thc_UI_project.py        # Original reference script
│   ├── thc_ncr_stories.py       # Example script variations
│   ├── testcase_generation_with_design.py  # Design-related examples
│   ├── test.py                  # Test scripts
│   ├── main.py                  # Alternative entry points
│   ├── *.xlsx                   # Sample Excel outputs
│   └── *.png                    # Sample design images
│
├── app.py                       # Main Flask application
├── requirements.txt             # Python dependencies
├── runtime.txt                  # Python version for Vercel
├── vercel.json                  # Vercel deployment configuration
├── .vercelignore                # Files to ignore in Vercel builds
├── .gitignore                   # Git ignore rules
├── .env.example                 # Environment variables template
├── README.md                    # Main project documentation
└── PROJECT_STRUCTURE.md         # This file
```

## File Descriptions

### Core Application Files

- **`app.py`**: Main Flask application containing all routes, JIRA integration, LLM providers, and Excel generation logic
- **`api/index.py`**: Vercel serverless function entry point that imports the Flask app

### Frontend Files

- **`templates/index.html`**: Main HTML page with form for JIRA credentials and LLM selection
- **`static/style.css`**: All styling for the web application
- **`static/script.js`**: Frontend JavaScript handling form submission, API calls, and UI updates

### Configuration Files

- **`requirements.txt`**: Python package dependencies
- **`runtime.txt`**: Python version specification for Vercel
- **`vercel.json`**: Vercel deployment configuration
- **`.vercelignore`**: Files/directories to exclude from Vercel builds
- **`.gitignore`**: Files/directories to exclude from Git
- **`.env.example`**: Template showing required/optional environment variables

### Documentation

- **`README.md`**: Main project documentation with installation, usage, and deployment instructions
- **`docs/`**: Additional documentation files for specific topics
- **`PROJECT_STRUCTURE.md`**: This file - explains project organization

### Examples

- **`examples/`**: Contains original scripts, test files, and sample outputs for reference

## Key Directories

### `/api`
Contains Vercel serverless function entry point. This is required for Vercel deployment.

### `/static`
Flask static files directory. Contains CSS and JavaScript that are served directly to the browser.

### `/templates`
Flask templates directory. Contains HTML templates rendered by Flask.

### `/docs`
All project documentation except the main README.md.

### `/examples`
Reference scripts and test files. These are not part of the main application but useful for understanding the original implementation.

## Environment Variables

See `.env.example` for a complete list of environment variables. Most are optional since the application uses user-provided credentials through the web interface.

## Deployment

- **Local**: Run `python app.py`
- **Vercel**: Configured via `vercel.json` and `api/index.py`

## Notes

- The `venv/` directory (virtual environment) should not be committed to Git
- Generated Excel files (`.xlsx`) are temporary and should not be committed
- The `.env` file (if created) should never be committed (it's in `.gitignore`)

