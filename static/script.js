document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('jiraForm');
    const llmForm = document.getElementById('llmForm');
    const fetchBtn = document.getElementById('fetchBtn');
    const loadingSection = document.getElementById('loadingSection');
    const storySection = document.getElementById('storySection');
    const errorSection = document.getElementById('errorSection');
    const loadingText = document.getElementById('loadingText');
    const errorMessage = document.getElementById('errorMessage');
    const apiKeyGroup = document.getElementById('apiKeyGroup');
    const apiKeyInput = document.getElementById('api_key');
    const apiKeyHelp = document.getElementById('apiKeyHelp');
    
    let currentStory = null;
    let currentTestCases = null;
    let currentAllStories = [];

    // Handle LLM provider selection
    // Check if running on Vercel (hosted) - hide local Ollama option
    const isHosted = window.location.hostname.includes('vercel.app') || 
                     window.location.hostname.includes('vercel.com') ||
                     (window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1');
    
    if (isHosted) {
        // Hide local Ollama option on hosted version
        const localRadio = document.querySelector('input[name="llm_provider"][value="local"]');
        if (localRadio) {
            localRadio.parentElement.style.display = 'none';
        }
        // Default to OpenAI on hosted version
        const openaiRadio = document.querySelector('input[name="llm_provider"][value="openai"]');
        if (openaiRadio) {
            openaiRadio.checked = true;
            apiKeyGroup.style.display = 'block';
            apiKeyInput.setAttribute('required', 'required');
            apiKeyHelp.textContent = 'Enter your OpenAI API key (starts with sk-)';
            apiKeyInput.placeholder = 'sk-...';
        }
    } else {
        // Default to local (Ollama) when running locally
        const localRadio = document.querySelector('input[name="llm_provider"][value="local"]');
        if (localRadio && !document.querySelector('input[name="llm_provider"]:checked')) {
            localRadio.checked = true;
        }
    }
    
    const llmProviders = document.querySelectorAll('input[name="llm_provider"]');
    llmProviders.forEach(radio => {
        radio.addEventListener('change', function() {
            const selectedProvider = this.value;
            if (selectedProvider === 'local') {
                apiKeyGroup.style.display = 'none';
                apiKeyInput.removeAttribute('required');
            } else {
                apiKeyGroup.style.display = 'block';
                apiKeyInput.setAttribute('required', 'required');
                if (selectedProvider === 'openai') {
                    apiKeyHelp.textContent = 'Enter your OpenAI API key (starts with sk-)';
                    apiKeyInput.placeholder = 'sk-...';
                } else if (selectedProvider === 'gemini') {
                    apiKeyHelp.textContent = 'Enter your Google Gemini API key';
                    apiKeyInput.placeholder = 'Enter your Gemini API key';
                }
            }
        });
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Hide previous results
        storySection.style.display = 'none';
        errorSection.style.display = 'none';
        
        // Get form values and clean them
        let jiraDomain = document.getElementById('jira_domain').value.trim();
        let jiraEmail = document.getElementById('jira_email').value.trim();
        let jiraToken = document.getElementById('jira_token').value.trim();
        const storyIdsInput = document.getElementById('story_id').value.trim();
        
        // Clean up token - remove any surrounding quotes that might be copied accidentally
        jiraToken = jiraToken.replace(/^["']|["']$/g, '');
        
        // Clean up email
        jiraEmail = jiraEmail.replace(/^["']|["']$/g, '');
        
        // Clean up domain - remove protocol if present
        jiraDomain = jiraDomain.replace(/^https?:\/\//, '').replace(/\/$/, '');
        
        // Parse multiple story IDs (comma-separated)
        const storyIds = storyIdsInput.split(',')
            .map(id => id.trim())
            .filter(id => id.length > 0);
        
        // Validate
        if (!jiraDomain || !jiraEmail || !jiraToken || storyIds.length === 0) {
            showError('Please fill in all required fields and at least one story ID');
            return;
        }
        
        // Disable button and show loading
        fetchBtn.disabled = true;
        loadingSection.style.display = 'block';
        
        try {
            // Get LLM provider and API key
            const llmProvider = document.querySelector('input[name="llm_provider"]:checked').value;
            const apiKey = apiKeyInput.value.trim();
            
            // Validate API key if needed
            if (llmProvider !== 'local' && !apiKey) {
                showError(`API key is required for ${llmProvider === 'openai' ? 'OpenAI' : 'Gemini'}`);
                loadingSection.style.display = 'none';
                fetchBtn.disabled = false;
                return;
            }

            // Process multiple stories
            const allStories = [];
            const allTestCases = [];
            
            for (let i = 0; i < storyIds.length; i++) {
                const storyId = storyIds[i];
                
                // Step 1: Fetch story from JIRA
                loadingText.textContent = `Fetching story ${i + 1}/${storyIds.length}: ${storyId}...`;
                const storyResponse = await fetch('/api/fetch-story', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        story_id: storyId,
                        jira_token: jiraToken,
                        jira_email: jiraEmail,
                        jira_domain: jiraDomain
                    })
                });
                
                const storyData = await storyResponse.json();
                
                if (!storyResponse.ok) {
                    console.error(`Error fetching story ${storyId}:`, storyData);
                    // Continue with other stories even if one fails
                    loadingText.textContent = `Skipped story ${storyId} due to error. Continuing...`;
                    await new Promise(resolve => setTimeout(resolve, 1000));
                    continue;
                }
                
                const story = storyData.story;
                allStories.push(story);
                
                // Step 2: Generate test cases for this story
                loadingText.textContent = `Generating test cases for ${storyId} (${i + 1}/${storyIds.length}) using ${llmProvider === 'local' ? 'Ollama' : llmProvider === 'openai' ? 'OpenAI' : 'Gemini'}...`;
                
                const testCasesResponse = await fetch('/api/generate-test-cases', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        story: story,
                        llm_provider: llmProvider,
                        api_key: apiKey || null
                    })
                });
                
                const testCasesData = await testCasesResponse.json();
                
                if (!testCasesResponse.ok) {
                    console.error(`Error generating test cases for ${storyId}:`, testCasesData);
                    // Continue with other stories even if one fails
                    loadingText.textContent = `Skipped generating test cases for ${storyId}. Continuing...`;
                    await new Promise(resolve => setTimeout(resolve, 1000));
                    continue;
                }
                
                // Add test cases with story ID for identification
                const testCases = testCasesData.test_cases.map(tc => ({
                    ...tc,
                    story_id: storyId,
                    story_description: story.description
                }));
                allTestCases.push(...testCases);
            }
            
            if (allStories.length === 0) {
                throw new Error('No stories were successfully fetched. Please check the story IDs and try again.');
            }
            
            if (allTestCases.length === 0) {
                throw new Error('No test cases were generated. Please try again.');
            }
            
            // Store data for download
            currentStory = allStories[0]; // For backward compatibility
            currentTestCases = allTestCases;
            currentAllStories = allStories; // Store all stories
            
            // Display all stories and test cases
            displayAllStoriesAndTestCases(allStories, allTestCases);
            
            // Show success
            loadingSection.style.display = 'none';
            storySection.style.display = 'block';
            
        } catch (error) {
            console.error('Error:', error);
            showError(error.message || 'An error occurred. Please try again.');
            loadingSection.style.display = 'none';
        } finally {
            fetchBtn.disabled = false;
        }
    });
    
    function displayAllStoriesAndTestCases(stories, testCases) {
        const storySectionElement = document.getElementById('storySection');
        const testCasesList = document.getElementById('testCasesList');
        const testCasesCount = document.getElementById('testCasesCount');
        const downloadBtn = document.getElementById('downloadBtn');
        const storyIdElement = document.getElementById('storyId');
        const storySummaryElement = document.getElementById('storySummary');
        const storyDescriptionElement = document.getElementById('storyDescription');
        
        // Display first story info (or combined if multiple)
        if (stories.length === 1) {
            storyIdElement.textContent = stories[0].id;
            storySummaryElement.textContent = stories[0].summary || '';
            storyDescriptionElement.textContent = stories[0].description || 'No description available';
        } else {
            storyIdElement.textContent = stories.map(s => s.id).join(', ');
            storySummaryElement.textContent = `${stories.length} stories processed`;
            // Combine all descriptions
            const combinedDescription = stories.map((s, idx) => 
                `=== Story ${s.id} ===\n${s.description || 'No description'}\n`
            ).join('\n');
            storyDescriptionElement.textContent = combinedDescription || 'No descriptions available';
        }
        
        testCasesCount.textContent = `Generated ${testCases.length} test case(s) from ${stories.length} story/stories`;
        
        if (testCases.length > 0) {
            downloadBtn.style.display = 'inline-block';
        }
        
        testCasesList.innerHTML = '';
        
        // Group test cases by story ID
        const testCasesByStory = {};
        testCases.forEach(tc => {
            const storyId = tc.story_id || 'Unknown';
            if (!testCasesByStory[storyId]) {
                testCasesByStory[storyId] = [];
            }
            testCasesByStory[storyId].push(tc);
        });
        
        // Display test cases grouped by story
        let globalIndex = 1;
        Object.keys(testCasesByStory).forEach(storyId => {
            const storyTestCases = testCasesByStory[storyId];
            
            // Add story header if multiple stories
            if (stories.length > 1) {
                const storyHeader = document.createElement('div');
                storyHeader.className = 'story-header-separator';
                storyHeader.innerHTML = `<h3>Story: ${storyId} (${storyTestCases.length} test cases)</h3>`;
                testCasesList.appendChild(storyHeader);
            }
            
            storyTestCases.forEach((testCase) => {
                const card = document.createElement('div');
                card.className = 'test-case-card';
                
                const description = testCase.description || 'No description';
                const steps = testCase.steps || 'No steps defined';
                const expectedResult = testCase.expected_result || 'No expected result';
                const label = testCase.label || 'Functional';
                const precondition = testCase.precondition || 'None';
                
                card.innerHTML = `
                    <div class="test-case-header">
                        <span class="test-case-title">Test Case ${globalIndex}</span>
                        <span class="test-case-label">${label}</span>
                    </div>
                    ${stories.length > 1 ? `<div class="test-case-field"><strong>Story ID:</strong> <span>${storyId}</span></div>` : ''}
                    <div class="test-case-field">
                        <strong>Description:</strong>
                        <p>${description}</p>
                    </div>
                    <div class="test-case-field">
                        <strong>Precondition:</strong>
                        <p>${precondition}</p>
                    </div>
                    <div class="test-case-field">
                        <strong>Steps:</strong>
                        <pre>${steps}</pre>
                    </div>
                    <div class="test-case-field">
                        <strong>Expected Result:</strong>
                        <p>${expectedResult}</p>
                    </div>
                `;
                
                testCasesList.appendChild(card);
                globalIndex++;
            });
        });
    }
    
    function displayTestCases(testCases) {
        // Legacy function for backward compatibility
        displayAllStoriesAndTestCases([currentStory], testCases);
    }
    
    // Download Excel button handler
    document.getElementById('downloadBtn').addEventListener('click', async function() {
        if (!currentTestCases || currentTestCases.length === 0) {
            showError('No test cases to download');
            return;
        }
        
        try {
            // Prepare data for download - handle multiple stories
            const downloadData = {
                stories: currentAllStories.length > 0 ? currentAllStories : (currentStory ? [currentStory] : []),
                test_cases: currentTestCases
            };
            
            const response = await fetch('/api/download-excel', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(downloadData)
            });
            
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Failed to download file');
            }
            
            // Get the blob and create download link
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            
            // Get filename from Content-Disposition header or generate one
            const contentDisposition = response.headers.get('Content-Disposition');
            let filename = 'testcases.xlsx';
            if (contentDisposition) {
                const filenameMatch = contentDisposition.match(/filename="?(.+?)"?$/i);
                if (filenameMatch) {
                    filename = filenameMatch[1];
                }
            } else {
                // Generate filename based on stories
                const stories = currentAllStories.length > 0 ? currentAllStories : (currentStory ? [currentStory] : []);
                if (stories.length === 1) {
                    filename = `${stories[0].id}_testcases.xlsx`;
                } else if (stories.length > 1) {
                    const storyIds = stories.map(s => s.id).join('_');
                    filename = storyIds.length < 50 ? `${storyIds}_testcases.xlsx` : `Multiple_Stories_testcases.xlsx`;
                }
            }
            
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
        } catch (error) {
            console.error('Download error:', error);
            showError(error.message || 'Failed to download file');
        }
    });
    
    function showError(message) {
        // Handle multi-line error messages
        errorMessage.innerHTML = message.replace(/\n/g, '<br>');
        errorSection.style.display = 'block';
        storySection.style.display = 'none';
    }
});

