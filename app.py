import json
import os
import base64
import tempfile
from typing import List, Dict
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import requests
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

app = Flask(__name__, 
            template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'),
            static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'))
app.secret_key = os.getenv('SECRET_KEY', os.urandom(24).hex())  # For session management - use env var in production
CORS(app)

# Store temporary files (in production, use proper file storage)
temp_files = {}

def get_jira_headers(jira_email: str, jira_token: str):
    """
    Generate headers for JIRA API requests with authentication
    """
    auth_string = f"{jira_email}:{jira_token}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    return {
        "Authorization": f"Basic {encoded_auth}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

def extract_description_content(description_field):
    """
    Extract the actual content from JIRA's description field structure
    Handles various JIRA node types including headings, lists, paragraphs, etc.
    """
    def process_content(content_list, indent=0):
        text_parts = []
        for item in content_list:
            item_type = item.get('type', '')
            
            if item_type == 'text':
                text_parts.append(item.get('text', ''))
            elif item_type == 'hardBreak':
                text_parts.append('\n' + ' ' * indent)
            elif item_type == 'paragraph':
                paragraph_content = item.get('content', [])
                text = process_content(paragraph_content, indent)
                if text:
                    text_parts.append(text + '\n')
            elif item_type in ['heading1', 'heading2', 'heading3', 'heading4', 'heading5', 'heading6']:
                heading_content = item.get('content', [])
                heading_text = process_content(heading_content, indent).strip()
                if heading_text:
                    # Add heading with appropriate formatting
                    level = int(item_type[-1]) if item_type[-1].isdigit() else 1
                    text_parts.append('\n' + ' ' * indent + heading_text + '\n')
            elif item_type == 'bulletList':
                list_content = item.get('content', [])
                for list_item in list_content:
                    if list_item.get('type') == 'listItem':
                        item_content = list_item.get('content', [])
                        text = process_content(item_content, indent + 2)
                        if text:
                            text_parts.append('\n' + ' ' * indent + '• ' + text)
            elif item_type == 'orderedList':
                list_content = item.get('content', [])
                for idx, list_item in enumerate(list_content, 1):
                    if list_item.get('type') == 'listItem':
                        item_content = list_item.get('content', [])
                        text = process_content(item_content, indent + 2)
                        if text:
                            text_parts.append('\n' + ' ' * indent + f'{idx}. ' + text)
            elif item_type == 'listItem':
                item_content = item.get('content', [])
                text = process_content(item_content, indent)
                if text:
                    text_parts.append(text)
            elif item_type == 'codeBlock':
                code_content = item.get('content', [])
                code_text = process_content(code_content, indent)
                if code_text:
                    text_parts.append('\n' + ' ' * indent + code_text + '\n')
            elif item_type == 'panel':
                panel_content = item.get('content', [])
                panel_text = process_content(panel_content, indent)
                if panel_text:
                    text_parts.append('\n' + panel_text + '\n')
            elif item_type == 'blockquote':
                quote_content = item.get('content', [])
                quote_text = process_content(quote_content, indent)
                if quote_text:
                    text_parts.append('\n' + ' ' * indent + quote_text + '\n')
            elif item_type == 'mediaGroup' or item_type == 'mediaSingle':
                # Skip media items, but process any nested content
                if 'content' in item:
                    media_content = item.get('content', [])
                    process_content(media_content, indent)
            elif item_type == 'rule':
                text_parts.append('\n' + '-' * 40 + '\n')
            elif item_type == 'table':
                # Process table content
                table_content = item.get('content', [])
                table_text = process_content(table_content, indent)
                if table_text:
                    text_parts.append('\n' + table_text + '\n')
            elif 'content' in item:
                # Generic fallback for any other node types with content
                nested_content = item.get('content', [])
                if nested_content:
                    nested_text = process_content(nested_content, indent)
                    if nested_text:
                        text_parts.append(nested_text)
        
        return ''.join(text_parts).strip()

    if isinstance(description_field, dict):
        try:
            content = description_field.get('content', [])
            if content and isinstance(content, list):
                result = process_content(content)
                return result
            else:
                # Try to extract text from other fields if content is empty
                text = description_field.get('text', '')
                if text:
                    return text
        except Exception as e:
            print(f"Error parsing description: {str(e)}")
            import traceback
            print(traceback.format_exc())
    elif isinstance(description_field, str):
        return description_field
    
    return str(description_field) if description_field else ""

def get_user_story_descriptions(story_numbers: List[str], jira_email: str, jira_token: str, jira_domain: str) -> List[dict]:
    """
    Fetch user story descriptions from JIRA.
    """
    stories = []
    headers = get_jira_headers(jira_email, jira_token)
    
    # Clean up domain - remove trailing slash and protocol if present
    clean_domain = jira_domain.strip().replace("https://", "").replace("http://", "").rstrip("/")
    
    for issue_key in story_numbers:
        try:
            url = f"https://{clean_domain}/rest/api/3/issue/{issue_key}"
            
            print(f"Fetching from URL: {url}")  # Debug log
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            issue_data = response.json()
            fields = issue_data.get("fields", {})
            
            raw_description = fields.get("description")
            description = extract_description_content(raw_description)
            summary = fields.get("summary", "No summary available")
            
            # Debug: Print description length to check if it's being truncated
            print(f"Description length for {issue_key}: {len(description)} characters")
            if len(description) > 500:
                print(f"First 500 chars: {description[:500]}...")
            else:
                print(f"Full description: {description}")
            
            stories.append({
                "id": issue_key,
                "description": description,
                "summary": summary
            })
            
        except requests.exceptions.RequestException as e:
            error_msg = str(e)
            detailed_error = None
            
            if hasattr(e, 'response') and e.response is not None:
                status_code = e.response.status_code
                try:
                    error_body = e.response.json()
                    detailed_error = error_body.get('errorMessages', [])
                    if not detailed_error:
                        detailed_error = error_body.get('message', '')
                except:
                    detailed_error = e.response.text[:200]  # First 200 chars
                
                if status_code == 404:
                    error_msg = f"Story '{issue_key}' not found in JIRA at {clean_domain}"
                    if detailed_error:
                        if isinstance(detailed_error, list):
                            error_msg += f"\nDetails: {'; '.join(detailed_error)}"
                        else:
                            error_msg += f"\nDetails: {detailed_error}"
                    error_msg += f"\n\nPossible causes:\n- The story ID '{issue_key}' doesn't exist\n- You don't have permission to view this story\n- The story may have been deleted or moved\n\nTip: Try accessing the story directly in JIRA to verify it exists and you have access."
                elif status_code == 401:
                    error_msg = "Authentication failed. Please check your JIRA email and API token are correct."
                    if detailed_error:
                        if isinstance(detailed_error, list):
                            error_msg += f"\nDetails: {'; '.join(detailed_error)}"
                        else:
                            error_msg += f"\nDetails: {detailed_error}"
                    error_msg += f"\n\nTroubleshooting:\n- Verify your email matches your JIRA account email exactly\n- Check that your API token is correct and hasn't expired\n- Make sure there are no extra quotes or spaces in the token\n- Generate a new API token if needed: https://id.atlassian.com/manage-profile/security/api-tokens"
                elif status_code == 403:
                    error_msg = "Permission denied. You may not have access to this story or the API token lacks required permissions."
                    if detailed_error:
                        if isinstance(detailed_error, list):
                            error_msg += f"\nDetails: {'; '.join(detailed_error)}"
                        else:
                            error_msg += f"\nDetails: {detailed_error}"
                    error_msg += f"\n\nPossible causes:\n- Your account doesn't have permission to view this story\n- The API token doesn't have sufficient permissions\n- The story may be restricted to certain projects or users"
                else:
                    error_msg = f"JIRA API error (Status {status_code}): {str(e)}"
                    if detailed_error:
                        error_msg += f"\nDetails: {detailed_error}"
            else:
                # Network or connection error
                if "Connection" in str(e) or "timeout" in str(e).lower():
                    error_msg = f"Cannot connect to JIRA at {clean_domain}. Please check:\n- The domain is correct\n- You have internet connection\n- JIRA is accessible"
                else:
                    error_msg = f"Error fetching story: {str(e)}"
            
            raise Exception(error_msg)
    
    return stories

def parse_test_cases(llm_response: str) -> List[Dict]:
    """
    Parse the LLM response into structured test cases.
    """
    test_cases = []
    current_test_case = None
    current_section = None
    steps = []
    precondition = ""

    lines = llm_response.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line.startswith('Test Case'):
            # Save previous test case if it exists (even without description)
            if current_test_case:
                if steps:
                    current_test_case['steps'] = '\n'.join(steps)
                if precondition:
                    current_test_case['precondition'] = precondition
                # Add test case if it has any content (description, steps, or expected result)
                if (current_test_case.get('description') or 
                    current_test_case.get('steps') or 
                    current_test_case.get('expected_result')):
                    test_cases.append(current_test_case.copy())
            
            current_test_case = {
                'description': '',
                'steps': '',
                'expected_result': '',
                'label': 'Functional'
            }
            steps = []
            precondition = ""
            current_section = None
            continue

        if current_test_case is None:
            continue

        if line.startswith('Description:'):
            current_section = 'description'
            current_test_case['description'] = line.split(':', 1)[1].strip()
        elif line.startswith('Precondition:'):
            current_section = 'precondition'
            precondition = line.split(':', 1)[1].strip()
        elif line.startswith('Steps:'):
            current_section = 'steps'
        elif line.startswith('Expected Result:'):
            current_section = 'expected_result'
            current_test_case['expected_result'] = line.split(':', 1)[1].strip()
        elif line.startswith('Label:'):
            current_section = 'label'
            label = line.split(':', 1)[1].strip()
            if label:
                current_test_case['label'] = label
        elif current_section == 'steps' and line.strip() and (line[0].isdigit() or line.startswith('-')):
            step_text = line.strip()
            if ':' in step_text:
                step_text = step_text.split(':', 1)[1].strip()
            elif '.' in step_text and step_text[0].isdigit():
                step_text = step_text.split('.', 1)[1].strip()
            steps.append(step_text)
        elif current_section == 'precondition':
            if precondition:
                precondition += ' ' + line
            else:
                precondition = line
        elif current_section and current_section != 'steps':
            current_value = current_test_case.get(current_section, '')
            if current_value:
                current_test_case[current_section] = current_value + ' ' + line
            else:
                current_test_case[current_section] = line

    # Add the last test case if it exists
    if current_test_case:
        if steps:
            current_test_case['steps'] = '\n'.join(steps)
        if precondition and not current_test_case.get('precondition'):
            current_test_case['precondition'] = precondition
        # Add test case if it has any content
        if (current_test_case.get('description') or 
            current_test_case.get('steps') or 
            current_test_case.get('expected_result')):
            test_cases.append(current_test_case.copy())
    
    return test_cases

def generate_test_cases_ollama(story: dict, prompt: str) -> List[Dict]:
    """
    Generate test cases using Ollama (local) model.
    Note: This connects to Ollama running on the user's local machine at localhost:11434.
    When deployed on Vercel, the request will fail unless the user has Ollama running locally
    and uses a tunnel/proxy, or if the endpoint is configured differently.
    """
    # Allow configurable Ollama endpoint via environment variable for flexibility
    OLLAMA_ENDPOINT = os.getenv('OLLAMA_ENDPOINT', 'http://localhost:11434/api/generate')
    
    data = {
        "model": "deepseek-r1:1.5b",
        "prompt": prompt,
        "stream": False,
        "temperature": 0.1,
        "system": "You are a test case generator. You MUST follow instructions exactly and NEVER include thinking process or explanations in your output. Start your response directly with Test Case 1 and end with the last test case."
    }
    
    try:
        print(f"\n[DEBUG] Calling Ollama API with model: deepseek-r1:1.5b")
        response = requests.post(OLLAMA_ENDPOINT, json=data, timeout=120)
        response.raise_for_status()
        result = response.json()
        
        raw_response = result.get('response', '')
        print(f"\n[DEBUG] Raw Ollama response length: {len(raw_response)} characters")
        print(f"[DEBUG] First 500 chars of response:\n{raw_response[:500]}")
        
        if not raw_response:
            raise Exception("Received empty response from Ollama. Make sure Ollama is running and the model is installed.")
        
        test_cases = parse_test_cases(raw_response)
        print(f"[DEBUG] Parsed {len(test_cases)} test cases")
        
        if len(test_cases) == 0:
            print(f"[DEBUG] No test cases parsed. Full response:\n{raw_response[:2000]}")
        
        return test_cases
    except requests.exceptions.RequestException as e:
        raise Exception(f"Error calling Ollama API: {str(e)}. Make sure Ollama is running.")
    except KeyError as e:
        raise Exception(f"Unexpected response format from Ollama: {str(e)}")

def generate_test_cases_openai(story: dict, prompt: str, api_key: str) -> List[Dict]:
    """
    Generate test cases using OpenAI API.
    """
    OPENAI_ENDPOINT = "https://api.openai.com/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "gpt-4o-mini",  # Using cost-effective model, can be changed to gpt-4 or gpt-3.5-turbo
        "messages": [
            {
                "role": "system",
                "content": "You are a test case generator. You MUST follow instructions exactly and NEVER include thinking process or explanations in your output. Start your response directly with Test Case 1 and end with the last test case."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1
    }
    
    try:
        response = requests.post(OPENAI_ENDPOINT, headers=headers, json=data, timeout=120)
        response.raise_for_status()
        result = response.json()
        
        # Extract the content from OpenAI's response format
        content = result['choices'][0]['message']['content']
        return parse_test_cases(content)
    except requests.exceptions.RequestException as e:
        if hasattr(e, 'response') and e.response is not None:
            if e.response.status_code == 401:
                raise Exception("Invalid OpenAI API key. Please check your API key.")
            elif e.response.status_code == 429:
                raise Exception("OpenAI API rate limit exceeded. Please try again later.")
        raise Exception(f"Error calling OpenAI API: {str(e)}")

def generate_test_cases_gemini(story: dict, prompt: str, api_key: str) -> List[Dict]:
    """
    Generate test cases using Google Gemini API.
    """
    # Try different model names in order of preference
    model_names = [
        "gemini-2.5-flash",  # Latest flash model
    ]
    
    # Try both v1beta and v1 API versions
    api_versions = ["v1beta", "v1"]
    
    last_error = None
    
    for api_version in api_versions:
        for model_name in model_names:
            try:
                GEMINI_ENDPOINT = f"https://generativelanguage.googleapis.com/{api_version}/models/{model_name}:generateContent?key={api_key}"
                
                data = {
                    "contents": [{
                        "parts": [{
                            "text": prompt
                        }]
                    }],
                    "generationConfig": {
                        "temperature": 0.1,
                        "topK": 40,
                        "topP": 0.95,
                        "maxOutputTokens": 4096
                    }
                }
                
                print(f"\n[DEBUG] Trying Gemini API with model: {model_name}, version: {api_version}")
                print(f"[DEBUG] Endpoint: {GEMINI_ENDPOINT.split('?')[0]}")
                
                response = requests.post(GEMINI_ENDPOINT, json=data, timeout=120)
                response.raise_for_status()
                result = response.json()
                
                if 'candidates' in result and len(result['candidates']) > 0:
                    candidate = result['candidates'][0]
                    if 'content' in candidate and 'parts' in candidate['content']:
                        content = candidate['content']['parts'][0].get('text', '')
                        
                        print(f"\n[DEBUG] Raw Gemini response length: {len(content)} characters")
                        print(f"[DEBUG] First 500 chars: {content[:500]}")
                        
                        if not content:
                            raise Exception("Received empty response from Gemini API")
                        
                        test_cases = parse_test_cases(content)
                        print(f"[DEBUG] Successfully parsed {len(test_cases)} test cases using {model_name}")
                        
                        if len(test_cases) == 0:
                            print(f"[DEBUG] No test cases parsed. Full response:\n{content[:2000]}")
                        
                        return test_cases
                    else:
                        raise Exception("Unexpected response format from Gemini API")
                else:
                    if 'error' in result:
                        error_msg = result['error'].get('message', 'Unknown Gemini API error')
                        raise Exception(f"Gemini API error: {error_msg}")
                    raise Exception("No response from Gemini API")
                    
            except requests.exceptions.RequestException as e:
                if hasattr(e, 'response') and e.response is not None:
                    status_code = e.response.status_code
                    if status_code == 404:
                        print(f"[DEBUG] Model {model_name} not found (404) with {api_version}, trying next...")
                        last_error = f"Model '{model_name}' not found (404) with {api_version}"
                        continue
                    else:
                        try:
                            error_data = e.response.json()
                            error_msg = error_data.get('error', {})
                            if isinstance(error_msg, dict):
                                error_message = error_msg.get('message', f'Error {status_code}')
                                error_status = error_msg.get('status', 'UNKNOWN')
                                raise Exception(f"Gemini API error ({error_status}): {error_message}")
                            else:
                                raise Exception(f"Gemini API error: {error_msg}")
                        except:
                            if status_code == 400:
                                raise Exception("Invalid Gemini API request. Check your API key and request format.")
                            elif status_code == 401:
                                raise Exception("Invalid Gemini API key. Please check your API key.")
                            elif status_code == 403:
                                raise Exception("Permission denied. Check your Gemini API key permissions.")
                            else:
                                raise Exception(f"Gemini API error (Status {status_code}): {str(e)}")
                else:
                    last_error = f"Network error: {str(e)}"
                    print(f"[DEBUG] Network error with {model_name}: {str(e)}, trying next...")
                    continue
            except Exception as e:
                last_error = str(e)
                print(f"[DEBUG] Exception with {model_name}: {str(e)}, trying next...")
                continue
    
    available_models = ", ".join(model_names)
    raise Exception(f"All Gemini models and API versions failed. Tried: {available_models} with versions: {', '.join(api_versions)}. Last error: {last_error}. Verify your API key at: https://ai.google.dev/models/gemini")

def generate_test_cases(story: dict, llm_provider: str = "local", api_key: str = None) -> List[Dict]:
    """
    Generate test cases using the specified LLM provider.
    """
    prompt = f"""
    Please act as an experienced QA Engineer and generate comprehensive test cases based on this user story:
    {story['description']}

    You MUST use this EXACT format for each test case (including all colons and newlines):

    Test Case 1:
    Description: Verify user can successfully complete the primary action
    Precondition: User has valid credentials and required permissions
    Steps:
    1. Navigate to the application/login page
    2. Perform the required actions as described in the story
    3. Verify the expected behavior occurs
    Expected Result: The functionality works as expected according to the user story
    Label: Functional

    Generate comprehensive test cases covering all aspects of the user story, including but not limited to:
    - Positive test cases (happy path scenarios)
    - Negative test cases (error handling, invalid inputs)
    - Boundary value test cases
    - UI/UX verification test cases
    - Data validation test cases
    - Integration test cases (if applicable)
    - Security and permission test cases (if applicable)
    - Performance-related test cases (if applicable)

    Rules:
    1. Use EXACTLY the format shown above
    2. Include all sections: Description, Precondition, Steps, Expected Result, Label
    3. Number steps starting from 1
    4. Keep steps clear, actionable, and specific to the user story
    5. Make expected results verifiable and aligned with the story requirements
    6. Use appropriate labels (Functional, UI Verification, Data Validation, Security, Performance, Integration)
    7. Generate at least 10 test cases covering different scenarios
    8. Do not add any extra text or explanations
    9. Do not use markdown formatting
    10. Do not use bold or italic text
    11. Start each test case with "Test Case N:" where N is the test case number
    12. CRITICAL: Do not include any thinking process, planning, or explanations in your output
    13. CRITICAL: Start your response directly with "Test Case 1:" and end with the last test case
    14. Base your test cases solely on the provided user story description

    Generate all possible test cases now:
    """
    
    # Route to the appropriate LLM provider
    if llm_provider == "openai":
        if not api_key:
            raise Exception("OpenAI API key is required")
        return generate_test_cases_openai(story, prompt, api_key)
    elif llm_provider == "gemini":
        if not api_key:
            raise Exception("Gemini API key is required")
        return generate_test_cases_gemini(story, prompt, api_key)
    else:  # local (Ollama)
        return generate_test_cases_ollama(story, prompt)

def create_excel_file(story_id: str, story_desc: str, test_cases: List[Dict]) -> str:
    """
    Create an Excel file with test cases for a single story and return the file path.
    """
    filename = f"{story_id}_testcases.xlsx"
    filepath = os.path.join(tempfile.gettempdir(), filename)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Test Cases"

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    headers = ["Story ID", "Story Description", "Test Case Description", "Precondition", "Steps", "Expected Result", "Label"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical='top')

    row = 2
    for test_case in test_cases:
        desc = test_case.get("description", "")
        precond = test_case.get("precondition", "")
        
        ws.cell(row=row, column=1, value=story_id)
        ws.cell(row=row, column=2, value=story_desc)
        ws.cell(row=row, column=3, value=desc)
        ws.cell(row=row, column=4, value=precond)
        ws.cell(row=row, column=5, value=test_case.get("steps", ""))
        ws.cell(row=row, column=6, value=test_case.get("expected_result", ""))
        ws.cell(row=row, column=7, value=test_case.get("label", "Functional"))
        
        for col in range(1, 8):
            cell = ws.cell(row=row, column=col)
            cell.alignment = Alignment(wrap_text=True, vertical='top')
        
        row += 1

    column_widths = [15, 30, 40, 30, 40, 40, 15]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64 + col)].width = width

    for row in ws.rows:
        max_length = 0
        for cell in row:
            if cell.value:
                max_length = max(max_length, len(str(cell.value).split('\n')))
        ws.row_dimensions[row[0].row].height = max(max_length * 15, 20)

    wb.save(filepath)
    return filepath

def create_excel_file_multiple_stories(stories: List[Dict], test_cases: List[Dict]) -> str:
    """
    Create an Excel file with test cases for multiple stories and return the file path.
    """
    # Create filename from story IDs
    story_ids = [s['id'] for s in stories]
    if len(story_ids) == 1:
        filename = f"{story_ids[0]}_testcases.xlsx"
    elif len(story_ids) <= 3:
        filename = f"{'_'.join(story_ids)}_testcases.xlsx"
    else:
        filename = f"{story_ids[0]}_and_{len(story_ids)-1}_more_testcases.xlsx"
    
    filepath = os.path.join(tempfile.gettempdir(), filename)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Test Cases"

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    headers = ["Story ID", "Story Description", "Test Case Description", "Precondition", "Steps", "Expected Result", "Label"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical='top')

    row = 2
    for test_case in test_cases:
        desc = test_case.get("description", "")
        precond = test_case.get("precondition", "")
        story_id = test_case.get("story_id", "Unknown")
        story_desc = test_case.get("story_description", "")
        
        # Find the matching story description if not in test case
        if not story_desc:
            matching_story = next((s for s in stories if s['id'] == story_id), None)
            story_desc = matching_story.get('description', '') if matching_story else ''
        
        ws.cell(row=row, column=1, value=story_id)
        ws.cell(row=row, column=2, value=story_desc)
        ws.cell(row=row, column=3, value=desc)
        ws.cell(row=row, column=4, value=precond)
        ws.cell(row=row, column=5, value=test_case.get("steps", ""))
        ws.cell(row=row, column=6, value=test_case.get("expected_result", ""))
        ws.cell(row=row, column=7, value=test_case.get("label", "Functional"))
        
        for col in range(1, 8):
            cell = ws.cell(row=row, column=col)
            cell.alignment = Alignment(wrap_text=True, vertical='top')
        
        row += 1

    column_widths = [15, 30, 40, 30, 40, 40, 15]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64 + col)].width = width

    for row in ws.rows:
        max_length = 0
        for cell in row:
            if cell.value:
                max_length = max(max_length, len(str(cell.value).split('\n')))
        ws.row_dimensions[row[0].row].height = max(max_length * 15, 20)

    wb.save(filepath)
    return filepath

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/fetch-story', methods=['POST'])
def fetch_story():
    """
    API endpoint to fetch a JIRA story.
    """
    try:
        data = request.json
        story_id = data.get('story_id', '').strip()
        jira_token = data.get('jira_token', '').strip()
        jira_email = data.get('jira_email', '').strip()
        jira_domain = data.get('jira_domain', '').strip().replace("https://", "").replace("http://", "")
        
        # Clean up token - remove any surrounding quotes
        if jira_token:
            jira_token = jira_token.strip('"').strip("'").strip()
        
        # Clean up email - remove any surrounding quotes
        if jira_email:
            jira_email = jira_email.strip('"').strip("'").strip()
        
        if not all([story_id, jira_token, jira_email, jira_domain]):
            return jsonify({'error': 'Missing required fields. Please fill in all fields.'}), 400
        
        # Validate domain format
        if '.' not in jira_domain:
            return jsonify({'error': 'Invalid JIRA domain format. Use format like: yourcompany.atlassian.net'}), 400
        
        # Validate token format (JIRA tokens typically start with ATATT or ATAA)
        if jira_token and not (jira_token.startswith('ATATT') or jira_token.startswith('ATAA')):
            return jsonify({'error': 'Invalid JIRA API token format. Token should start with ATATT or ATAA. Make sure to remove any quotes around the token.'}), 400
        
        # Debug: Print token info (first 10 chars only for security)
        print(f"Token received (first 10 chars): {jira_token[:10]}...")
        print(f"Token length: {len(jira_token)}")
        print(f"Email: {jira_email}")
        print(f"Domain: {jira_domain}")
        print(f"Story ID: {story_id}")
        
        stories = get_user_story_descriptions([story_id], jira_email, jira_token, jira_domain)
        
        if not stories:
            return jsonify({'error': f'Story {story_id} not found. Please verify the story ID exists.'}), 404
        
        return jsonify({
            'success': True,
            'story': stories[0]
        })
    except Exception as e:
        error_message = str(e)
        # Determine appropriate status code based on error message
        if 'not found' in error_message.lower() or '404' in error_message:
            status_code = 404
        elif 'authentication' in error_message.lower() or '401' in error_message:
            status_code = 401
        elif 'permission' in error_message.lower() or '403' in error_message:
            status_code = 403
        else:
            status_code = 500
        return jsonify({'error': error_message}), status_code

@app.route('/api/generate-test-cases', methods=['POST'])
def generate_test_cases_api():
    """
    API endpoint to generate test cases for a story.
    """
    try:
        data = request.json
        story = data.get('story')
        llm_provider = data.get('llm_provider', 'local')
        api_key = data.get('api_key') or ''
        
        # Convert to string and strip if not None/empty
        if api_key:
            api_key = str(api_key).strip()
            # Clean up API key if provided (remove quotes)
            api_key = api_key.strip('"').strip("'").strip()
        else:
            api_key = None
        
        if not story:
            return jsonify({'error': 'Story data is required'}), 400
        
        # Validate API key format for OpenAI
        if llm_provider == 'openai':
            if not api_key:
                return jsonify({'error': 'OpenAI API key is required'}), 400
            if not api_key.startswith('sk-'):
                return jsonify({'error': 'Invalid OpenAI API key format. Key should start with "sk-"'}), 400
        
        # Validate API key for Gemini
        if llm_provider == 'gemini':
            if not api_key:
                return jsonify({'error': 'Gemini API key is required'}), 400
        
        test_cases = generate_test_cases(story, llm_provider, api_key)
        
        if len(test_cases) == 0:
            return jsonify({
                'error': 'No test cases were generated. The LLM response may have been empty or in an unexpected format. Check server logs for details.',
                'provider': llm_provider
            }), 400
        
        return jsonify({
            'success': True,
            'test_cases': test_cases,
            'count': len(test_cases),
            'provider': llm_provider
        })
    except Exception as e:
        import traceback
        print(f"\n[ERROR] Exception in generate_test_cases_api: {str(e)}")
        print(f"[ERROR] Traceback:\n{traceback.format_exc()}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-excel', methods=['POST'])
def download_excel():
    """
    API endpoint to create and download Excel file.
    Supports both single story and multiple stories.
    """
    try:
        data = request.json
        
        # Check if it's the new format with multiple stories
        stories = data.get('stories', [])
        test_cases = data.get('test_cases', [])
        
        if stories and test_cases:
            # Multiple stories format
            if len(stories) == 0:
                return jsonify({'error': 'No stories provided'}), 400
            filepath = create_excel_file_multiple_stories(stories, test_cases)
            filename = f"{stories[0]['id']}_and_{len(stories)-1}_more_testcases.xlsx" if len(stories) > 1 else f"{stories[0]['id']}_testcases.xlsx"
        else:
            # Legacy single story format
            story_id = data.get('story_id')
            story_desc = data.get('story_desc')
            test_cases = data.get('test_cases')
            
            if not all([story_id, story_desc, test_cases]):
                return jsonify({'error': 'Missing required data'}), 400
            
            filepath = create_excel_file(story_id, story_desc, test_cases)
            filename = f"{story_id}_testcases.xlsx"
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Only run directly if not in Vercel environment
if __name__ == '__main__':
    # Check if running on Vercel
    if not os.getenv('VERCEL'):
        app.run(debug=True, host='0.0.0.0', port=5000)
