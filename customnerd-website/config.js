// Configuration
const BACKEND_URL = 'http://localhost:8000';

const baseURL = 'http://127.0.0.1:8000';  // Adjust the base URL as needed

let initialConfig;  // Variable to store the initial frontend configuration
let initialBackendConfig;  // Variable to store the initial backend configuration
let initialEnvConfig;  // Variable to store the initial environment configuration
let initialBackendFilesConfig;  // Variable to store the initial backend files configuration
let hardBackupPrompts;  // Variable to store the hard backup prompts
let customApiKeys = [];  // Array to store custom API keys

// Frontend Configuration Functions
async function loadConfig() {
    try {
        const response = await fetch(`${baseURL}/fetch_frontend_config`);
        initialConfig = await response.json();  // Store the initial config
        document.getElementById('site_name').value = initialConfig.FRONTEND_FLOW.SITE_NAME;
        // document.getElementById('site_logo').value = initialConfig.SITE_LOGO;
        document.getElementById('site_icon').value = initialConfig.FRONTEND_FLOW.SITE_ICON;
        document.getElementById('site_tagline').value = initialConfig.FRONTEND_FLOW.SITE_TAGLINE;
        
        // Set disclaimer content in the rich text editor
        const editor = document.getElementById('disclaimer-editor');
        const hiddenTextarea = document.getElementById('disclaimer');
        if (editor && hiddenTextarea) {
            hiddenTextarea.value = initialConfig.FRONTEND_FLOW.DISCLAIMER;
            editor.innerHTML = initialConfig.FRONTEND_FLOW.DISCLAIMER;
        }
        
        document.getElementById('question_placeholder').value = initialConfig.FRONTEND_FLOW.QUESTION_PLACEHOLDER;
        document.getElementById('background_color').value = initialConfig.FRONTEND_FLOW.STYLES.BACKGROUND_COLOR;
        document.getElementById('font_family').value = initialConfig.FRONTEND_FLOW.STYLES.FONT_FAMILY;
        document.getElementById('submit_button_bg').value = initialConfig.FRONTEND_FLOW.STYLES.SUBMIT_BUTTON_BG;
        // document.getElementById('example_question_bg').value = initialConfig.STYLES.EXAMPLE_QUESTION_BG;
        // document.getElementById('similar_question_bg').value = initialConfig.STYLES.SIMILAR_QUESTION_BG;
        // document.getElementById('API_URL').value = initialConfig.API_URL;
    } catch (error) {
        console.error('Error loading config:', error);
        showNotification('error', 'Error loading frontend configuration.');
    }
}

async function updateConfig() {
    const emojiValue = document.getElementById('site_icon').value;
    
    const response = await fetch(`${baseURL}/fetch_frontend_config`);
    const frontendConfig = await response.json();
    const userFlow = frontendConfig.USER_FLOW;

    // Create FormData for file upload
    const formData = new FormData();
    
    // Get the logo file if one is selected
    const logoFile = document.getElementById('site_logo').files[0];
    if (logoFile) {
        formData.append('logo_file', logoFile);
    }

    // Create the config object
    const updatedConfig = {
        FRONTEND_FLOW: {
            SITE_NAME: document.getElementById('site_name').value,
            SITE_LOGO: document.getElementById('site_logo').value,
            LOGO_NAME: document.getElementById('logo_name').value,
            SITE_ICON: emojiValue,
            SITE_TAGLINE: document.getElementById('site_tagline').value,
            DISCLAIMER: document.getElementById('disclaimer').value,
            QUESTION_PLACEHOLDER: document.getElementById('question_placeholder').value,
            STYLES: {
                BACKGROUND_COLOR: document.getElementById('background_color').value,
                FONT_FAMILY: document.getElementById('font_family').value,
                SUBMIT_BUTTON_BG: document.getElementById('submit_button_bg').value,
            },
            API_URL: "http://127.0.0.1:8000",
        },
        USER_FLOW: userFlow
    };

    // If no new logo is uploaded, keep the existing logo path
    if (!logoFile && frontendConfig.FRONTEND_FLOW.SITE_LOGO) {
        updatedConfig.FRONTEND_FLOW.SITE_LOGO = frontendConfig.FRONTEND_FLOW.SITE_LOGO;
    }

    // Add the config JSON as a string
    formData.append('config', JSON.stringify(updatedConfig));
    try {
        const response = await fetch(`${baseURL}/update_frontend_config`, {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            showNotification('success', 'Frontend Configuration updated successfully!');
        } else {
            showNotification('error', 'Error updating configuration.');
        }
    } catch (error) {
        console.error('Error updating config:', error);
        showNotification('error', 'Error connecting to server.');
    }
}

function resetFrontendToDefault() {
    if (initialConfig) {
        document.getElementById('site_name').value = initialConfig.SITE_NAME;
        // document.getElementById('site_logo').value = initialConfig.SITE_LOGO;
        document.getElementById('site_icon').value = initialConfig.SITE_ICON;
        document.getElementById('site_tagline').value = initialConfig.SITE_TAGLINE;
        document.getElementById('disclaimer').value = initialConfig.DISCLAIMER;
        document.getElementById('question_placeholder').value = initialConfig.QUESTION_PLACEHOLDER;
        document.getElementById('background_color').value = initialConfig.STYLES.BACKGROUND_COLOR;
        document.getElementById('font_family').value = initialConfig.STYLES.FONT_FAMILY;
        document.getElementById('submit_button_bg').value = initialConfig.STYLES.SUBMIT_BUTTON_BG;
        // document.getElementById('example_question_bg').value = initialConfig.STYLES.EXAMPLE_QUESTION_BG;
        // document.getElementById('similar_question_bg').value = initialConfig.STYLES.SIMILAR_QUESTION_BG;
        // document.getElementById('API_URL').value = initialConfig.API_URL;
        showNotification('info', 'Reset to original frontend configuration.');
    } else {
        showNotification('error', 'Cannot reset: original frontend configuration not loaded.');
    }
}



// Backend Configuration Functions
async function loadPromptsConfig() {
    try {
        const response = await fetch(`${baseURL}/fetch_prompts_config`);
        initialBackendConfig = await response.json();  // Store the initial config
        
        // Populate form fields with the loaded configuration
        document.getElementById('DETERMINE_QUESTION_VALIDITY_PROMPT').value = initialBackendConfig.DETERMINE_QUESTION_VALIDITY_PROMPT;
        document.getElementById('GENERAL_QUERY_PROMPT').value = initialBackendConfig.GENERAL_QUERY_PROMPT;
        document.getElementById('QUERY_CONTENTION_PROMPT').value = initialBackendConfig.QUERY_CONTENTION_PROMPT;
        document.getElementById('RELEVANCE_CLASSIFIER_PROMPT').value = initialBackendConfig.RELEVANCE_CLASSIFIER_PROMPT;
        document.getElementById('ARTICLE_TYPE_PROMPT').value = initialBackendConfig.ARTICLE_TYPE_PROMPT;
        document.getElementById('ABSTRACT_EXTRACTION_PROMPT').value = initialBackendConfig.ABSTRACT_EXTRACTION_PROMPT;
        document.getElementById('REVIEW_SUMMARY_PROMPT').value = initialBackendConfig.REVIEW_SUMMARY_PROMPT;
        document.getElementById('STUDY_SUMMARY_PROMPT').value = initialBackendConfig.STUDY_SUMMARY_PROMPT;
        document.getElementById('RELEVANT_SECTIONS_PROMPT').value = initialBackendConfig.RELEVANT_SECTIONS_PROMPT;
        document.getElementById('FINAL_RESPONSE_PROMPT').value = initialBackendConfig.FINAL_RESPONSE_PROMPT;
        document.getElementById('DISCLAIMER_TEXT').value = initialBackendConfig.DISCLAIMER_TEXT;
        document.getElementById('backend_disclaimer').value = initialBackendConfig.disclaimer;
        
        // Handle query contention toggle
        const queryContentionEnabled = initialBackendConfig.QUERY_CONTENTION_ENABLED !== undefined ? initialBackendConfig.QUERY_CONTENTION_ENABLED : true;
        document.getElementById('query_contention_enabled').checked = queryContentionEnabled;
        toggleQueryContentionFields(queryContentionEnabled);
    } catch (error) {
        console.error('Error loading backend config:', error);
        showNotification('error', 'Error loading backend configuration.');
    }
}

async function updateBackendConfig() {
    const updatedBackendConfig = {
        DETERMINE_QUESTION_VALIDITY_PROMPT: document.getElementById('DETERMINE_QUESTION_VALIDITY_PROMPT').value,
        GENERAL_QUERY_PROMPT: document.getElementById('GENERAL_QUERY_PROMPT').value,
        QUERY_CONTENTION_PROMPT: document.getElementById('QUERY_CONTENTION_PROMPT').value,
        RELEVANCE_CLASSIFIER_PROMPT: document.getElementById('RELEVANCE_CLASSIFIER_PROMPT').value,
        ARTICLE_TYPE_PROMPT: document.getElementById('ARTICLE_TYPE_PROMPT').value,
        ABSTRACT_EXTRACTION_PROMPT: document.getElementById('ABSTRACT_EXTRACTION_PROMPT').value,
        REVIEW_SUMMARY_PROMPT: document.getElementById('REVIEW_SUMMARY_PROMPT').value,
        STUDY_SUMMARY_PROMPT: document.getElementById('STUDY_SUMMARY_PROMPT').value,
        RELEVANT_SECTIONS_PROMPT: document.getElementById('RELEVANT_SECTIONS_PROMPT').value,
        FINAL_RESPONSE_PROMPT: document.getElementById('FINAL_RESPONSE_PROMPT').value,
        DISCLAIMER_TEXT: document.getElementById('DISCLAIMER_TEXT').value,
        disclaimer: document.getElementById('backend_disclaimer').value,
        QUERY_CONTENTION_ENABLED: document.getElementById('query_contention_enabled').checked
    };

    try {
        const response = await fetch(`${baseURL}/update_prompts_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedBackendConfig)
        });
        
        if (response.ok) {
            showNotification('success', 'Prompts configuration updated successfully!');
        } else {
            showNotification('error', 'Error updating prompts configuration.');
        }
    } catch (error) {
        console.error('Error updating prompts config:', error);
        showNotification('error', 'Error connecting to server.');
    }
}

function resetBackendToDefault() {
    if (initialBackendConfig) {
        document.getElementById('DETERMINE_QUESTION_VALIDITY_PROMPT').value = initialBackendConfig.DETERMINE_QUESTION_VALIDITY_PROMPT;
        document.getElementById('GENERAL_QUERY_PROMPT').value = initialBackendConfig.GENERAL_QUERY_PROMPT;
        document.getElementById('QUERY_CONTENTION_PROMPT').value = initialBackendConfig.QUERY_CONTENTION_PROMPT;
        document.getElementById('RELEVANCE_CLASSIFIER_PROMPT').value = initialBackendConfig.RELEVANCE_CLASSIFIER_PROMPT;
        document.getElementById('ARTICLE_TYPE_PROMPT').value = initialBackendConfig.ARTICLE_TYPE_PROMPT;
        document.getElementById('ABSTRACT_EXTRACTION_PROMPT').value = initialBackendConfig.ABSTRACT_EXTRACTION_PROMPT;
        document.getElementById('REVIEW_SUMMARY_PROMPT').value = initialBackendConfig.REVIEW_SUMMARY_PROMPT;
        document.getElementById('STUDY_SUMMARY_PROMPT').value = initialBackendConfig.STUDY_SUMMARY_PROMPT;
        document.getElementById('RELEVANT_SECTIONS_PROMPT').value = initialBackendConfig.RELEVANT_SECTIONS_PROMPT;
        document.getElementById('FINAL_RESPONSE_PROMPT').value = initialBackendConfig.FINAL_RESPONSE_PROMPT;
        document.getElementById('DISCLAIMER_TEXT').value = initialBackendConfig.DISCLAIMER_TEXT;
        document.getElementById('backend_disclaimer').value = initialBackendConfig.disclaimer;
        
        // Reset query contention toggle
        const queryContentionEnabled = initialBackendConfig.QUERY_CONTENTION_ENABLED !== undefined ? initialBackendConfig.QUERY_CONTENTION_ENABLED : true;
        document.getElementById('query_contention_enabled').checked = queryContentionEnabled;
        toggleQueryContentionFields(queryContentionEnabled);
        
        showNotification('info', 'Reset to original backend configuration.');
    } else {
        showNotification('error', 'Cannot reset: original backend configuration not loaded.');
    }
}

// Backend Files Configuration Functions
async function loadBackendFilesConfig() {
    try {
        const response = await fetch(`${baseURL}/fetch_backend_config`);
        initialBackendFilesConfig = await response.json();  // Store the initial config
        const frontendResponse = await fetch(`${baseURL}/fetch_frontend_config`);
        initialConfig = await frontendResponse.json();  // Store the initial config

        // Populate form fields with the loaded configuration
        // Normal Search Section
        document.getElementById('normal_search').value = initialBackendFilesConfig.normal_search || '';
        document.getElementById('normal_search_hint_text_area').value = initialConfig.USER_FLOW.searchStrategies[2].tooltip ?? '';
        document.getElementById('normal_search_text').value = initialConfig.USER_FLOW.searchStrategies[2].label ?? '';
        document.getElementById('edit_normal_search').checked = initialConfig.USER_FLOW.searchStrategies[2].visible;
        // ID Specific Search Section
        document.getElementById('id_specific_search').value = initialBackendFilesConfig.id_specific_search || '';
        document.getElementById('id_specific_search_hint_text_area').value = initialConfig.USER_FLOW.searchStrategies[1].tooltip ?? '';
        document.getElementById('id_specific_search_text').value = initialConfig.USER_FLOW.searchStrategies[1].label ?? '';
        document.getElementById('edit_id_specific_search').checked = initialConfig.USER_FLOW.searchStrategies[1].visible;

        // Query Cleaning Section
        document.getElementById('query_cleaning').value = initialBackendFilesConfig.query_cleaning || '';
        document.getElementById('edit_query_cleaning').checked = initialConfig.USER_FLOW.query_cleaning?.visible ?? false;
        
        // The query cleaning visibility is already handled by the existing edit_query_cleaning toggle
        // which controls the query_cleaning.visible setting in the frontend config
        
        // Load clean_query.py content
        loadCleanQueryContent();
        
        // No auto-save for query_cleaning - it will be saved when Update User Flow is clicked

        // Local Document Search Section
        document.getElementById('local_document_search_hint_text_area').value = initialConfig.USER_FLOW.searchStrategies[0].tooltip ?? '';
        document.getElementById('local_document_search_text').value = initialConfig.USER_FLOW.searchStrategies[0].label ?? '';
        document.getElementById('edit_local_document_search').checked = initialConfig.USER_FLOW.searchStrategies[0].visible;

        // Reference Section
        document.getElementById('edit_reference_section_visible').checked = initialConfig.USER_FLOW.reference_section.visible ?? '';
        // Chat History Section
        const chatHistoryVisible = initialConfig.USER_FLOW.chat_history?.visible ?? false;
        const chatToggle = document.getElementById('edit_chat_history_visible');
        if (chatToggle) chatToggle.checked = chatHistoryVisible;
        // Update line numbers for code editors
        updateLineNumbers('normal_search');
        updateLineNumbers('id_specific_search');
        updateLineNumbers('query_cleaning');
        toggleEdit('normal_search', 'edit_normal_search');
        toggleEdit('id_specific_search', 'edit_id_specific_search');
        toggleEdit('query_cleaning', 'edit_query_cleaning');
        toggleEdit('local_document_search', 'edit_local_document_search');
        toggleEdit('reference_section_visible', 'edit_reference_section_visible');
        // showNotification('success', 'Backend files configuration loaded successfully.');

    } catch (error) {
        console.error('Error loading backend files config:', error);
        showNotification('error', 'Error loading backend files configuration.');
    }
}
// # End of Selection

async function updateBackendFilesConfig() {
    // Create FormData for file upload
    const formData = new FormData();
    
    // Create the backend config object
    const updatedBackendFilesConfig = {
        normal_search: document.getElementById('normal_search').value,
        id_specific_search: document.getElementById('id_specific_search').value,
        query_cleaning: document.getElementById('query_cleaning').value
    };

    // Get current frontend config
    const frontendResponse = await fetch(`${baseURL}/fetch_frontend_config`);
    const frontendConfig = await frontendResponse.json();
    const userFlow = frontendConfig.USER_FLOW;

    // Update user flow configuration
    userFlow.searchStrategies[0].label = document.getElementById('local_document_search_text').value;
    userFlow.searchStrategies[0].tooltip = document.getElementById('local_document_search_hint_text_area').value;
    userFlow.searchStrategies[0].visible = document.getElementById('edit_local_document_search').checked;

    userFlow.searchStrategies[1].label = document.getElementById('id_specific_search_text').value;
    userFlow.searchStrategies[1].tooltip = document.getElementById('id_specific_search_hint_text_area').value;
    userFlow.searchStrategies[1].visible = document.getElementById('edit_id_specific_search').checked;

    userFlow.searchStrategies[2].label = document.getElementById('normal_search_text').value;
    userFlow.searchStrategies[2].tooltip = document.getElementById('normal_search_hint_text_area').value;
    userFlow.searchStrategies[2].visible = document.getElementById('edit_normal_search').checked;

    // Query Cleaning Section
    if (!userFlow.query_cleaning) {
        userFlow.query_cleaning = {};
    }
    userFlow.query_cleaning.visible = document.getElementById('edit_query_cleaning').checked;

    userFlow.reference_section.visible = document.getElementById('edit_reference_section_visible').checked;
    // Chat History Section
    if (!userFlow.chat_history) {
        userFlow.chat_history = {};
    }
    userFlow.chat_history.visible = document.getElementById('edit_chat_history_visible').checked;

    // Create the updated frontend config object
    const updatedFrontendConfig = {
        ...frontendConfig,
        USER_FLOW: userFlow
    };

    // Add the config JSON as a string
    formData.append('config', JSON.stringify(updatedFrontendConfig));

    try {
        // Update backend config
        const backendResponse = await fetch(`${baseURL}/update_backend_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedBackendFilesConfig)
        });

        // Update frontend config
        const frontendResponse = await fetch(`${baseURL}/update_frontend_config`, {
            method: 'POST',
            body: formData
        });
       
        if (backendResponse.ok && frontendResponse.ok) {
            const queryCleaningVisible = document.getElementById('edit_query_cleaning').checked;
            const refineStatus = queryCleaningVisible ? 'enabled' : 'disabled';
            showNotification('success', `User Flow updated successfully!`);
        } else {
            showNotification('error', 'Error updating configurations.');
        }
    } catch (error) {
        console.error('Error updating configurations:', error);
        showNotification('error', 'Error connecting to server.');
    }
}

async function clearChatHistory() {
    // Confirm dialog
    showModal(
        "Clear Chat History",
        "Are you sure you want to delete chat history?",
        async () => {
            try {
                const response = await fetch(`${BACKEND_URL}/clear_chat_history`, {
                    method: 'POST'
                });
                if (response.ok) {
                    showNotification('success', 'Chat history cleared successfully');
                } else {
                    const err = await response.json().catch(() => ({}));
                    showNotification('error', err.detail || 'Failed to clear chat history');
                }
            } catch (error) {
                console.error('Error clearing chat history:', error);
                showNotification('error', 'Error connecting to server.');
            }
        }
    );
}

function resetAllBackendFiles() {
    if (initialBackendFilesConfig) {
        document.getElementById('normal_search').value = initialBackendFilesConfig.normal_search;
        document.getElementById('id_specific_search').value = initialBackendFilesConfig.id_specific_search;
        document.getElementById('query_cleaning').value = initialBackendFilesConfig.query_cleaning;
        
        showNotification('info', 'Reset to original backend files configuration.');
    } else {
        showNotification('error', 'Cannot reset: original backend files configuration not loaded.');
    }
}

// Reset individual field to default
function resetToDefault(field) {
    // Check if this is a backend prompt field
    const backendPromptFields = [
        'DETERMINE_QUESTION_VALIDITY_PROMPT',
        'GENERAL_QUERY_PROMPT', 
        'QUERY_CONTENTION_PROMPT',
        'RELEVANCE_CLASSIFIER_PROMPT',
        'ARTICLE_TYPE_PROMPT',
        'ABSTRACT_EXTRACTION_PROMPT',
        'REVIEW_SUMMARY_PROMPT',
        'STUDY_SUMMARY_PROMPT',
        'RELEVANT_SECTIONS_PROMPT',
        'FINAL_RESPONSE_PROMPT',
        'DISCLAIMER_TEXT',
        'backend_disclaimer'
    ];
    
    if (backendPromptFields.includes(field)) {
        // Use hard backup prompts for backend fields
        if (hardBackupPrompts && hardBackupPrompts[field]) {
            const element = document.getElementById(field.toLowerCase());
            if (element) {
                element.value = hardBackupPrompts[field];
                showNotification('success', `Reset ${field} to hard backup default`);
            }
        } else {
            showNotification('error', 'Hard backup prompts not loaded. Please refresh the page.');
        }
        return;
    }
    
    // // Get the default configuration for frontend fields
    // const defaultConfig = {
    //     SITE_NAME: 'Custom Nerd',
    //     SITE_LOGO: '',
    //     LOGO_NAME: 'Custom Nerd Logo',
    //     SITE_ICON: '🍎',
    //     SITE_TAGLINE: 'Your AI-Powered Research Assistant',
    //     DISCLAIMER: 'This is an AI-powered research assistant. Please verify all information independently.',
    //     QUESTION_PLACEHOLDER: 'Ask your research question here...',
    //     'STYLES.BACKGROUND_COLOR': '#ffffff',
    //     'STYLES.FONT_FAMILY': "'Roboto', sans-serif",
    //     'STYLES.SUBMIT_BUTTON_BG': '#007bff',
    //     'OPENAI_API_KEY': '',
    //     'GEMINI_API_KEY': ''
    // };

    // If a specific field is provided, reset only that field
    if (field) {
        const element = document.getElementById(field.toLowerCase());
        if (element) {
            // Use fallback to empty string if field is not present
            element.value = defaultConfig[field] || '';
            
            // Special handling for logo preview
            if (field === 'SITE_LOGO') {
                const previewContainer = document.getElementById('logo_preview');
                const previewImage = document.getElementById('preview_image');
                const fileInput = document.getElementById('site_logo');
                
                // Clear the file input
                fileInput.value = '';
                
                // Hide the preview
                previewContainer.style.display = 'none';
                previewImage.src = '';
            }
            
            showNotification('success', `Reset ${field} to default value`);
        }
    } else {
        // Reset all fields
        Object.keys(defaultConfig).forEach(key => {
            const element = document.getElementById(key.toLowerCase());
            if (element) {
                // Use fallback to empty string if field is not present
                element.value = defaultConfig[key] || '';
                
                // Special handling for logo preview
                if (key === 'SITE_LOGO') {
                    const previewContainer = document.getElementById('logo_preview');
                    const previewImage = document.getElementById('preview_image');
                    const fileInput = document.getElementById('site_logo');
                    
                    // Clear the file input
                    fileInput.value = '';
                    
                    // Hide the preview
                    previewContainer.style.display = 'none';
                    previewImage.src = '';
                }
            }
        });
        showNotification('success', 'Reset all fields to default values');
    }
}

async function loadEnvConfig() {
    try {
        const response = await fetch(`${baseURL}/fetch_env_config`);
        initialEnvConfig = await response.json();  // Store the initial config
        
        // Clear custom API keys array
        customApiKeys = [];
        
        // Extract metadata about optional and required keys
        const optionalKeys = initialEnvConfig._optional_keys || [];
        const requiredKeys = initialEnvConfig._required_keys || [];
        
        // Remove metadata from the config
        delete initialEnvConfig._optional_keys;
        delete initialEnvConfig._required_keys;
        
        // Get LLM provider from config (default to OpenAI if not set)
        const llmProvider = initialEnvConfig['LLM'] || 'OpenAI';
        
        for (const key in initialEnvConfig) {
            if (initialEnvConfig.hasOwnProperty(key)) {
                const trimmedKey = key.trim();
                initialEnvConfig[trimmedKey] = initialEnvConfig[key];
                if (trimmedKey !== key) {
                    delete initialEnvConfig[key];
                }
                
                // Check if this is a predefined API key (not OpenAI or Gemini)
                const predefinedKeys = [
                    'NCBI_API_KEY', 'ELSEVIER_API_KEY', 'SPRINGER_API_KEY', 
                    'WILEY_API_KEY', 'OXFORD_API_KEY', 'OXFORD_APP_HEADER', 'ENTREZ_EMAIL'
                ];
                
                if (predefinedKeys.includes(trimmedKey)) {
                    // This is a predefined API key - add it to custom keys
                    customApiKeys.push({
                        name: trimmedKey,
                        value: initialEnvConfig[trimmedKey],
                        isPredefined: true
                    });
                } else if (trimmedKey !== 'OPENAI_API_KEY' && trimmedKey !== 'GEMINI_API_KEY' && trimmedKey !== 'LLM') {
                    // This is a custom API key
                    customApiKeys.push({
                        name: trimmedKey,
                        value: initialEnvConfig[trimmedKey],
                        isPredefined: false
                    });
                }
            }
        }
        
        // Set LLM provider based on config
        setLLMProvider(llmProvider);
        
        // Always set placeholders for both inputs first
        const openaiInput = document.getElementById('OPENAI_API_KEY');
        const geminiInput = document.getElementById('GEMINI_API_KEY');
        
        if (openaiInput) {
            openaiInput.placeholder = 'Required - Please enter your OpenAI API key';
        }
        if (geminiInput) {
            geminiInput.placeholder = 'Required - Please enter your Gemini API key';
        }
        
        // Load both API keys from the environment (preserve both)
        // Use fallback to empty string if API key is not present
        if (openaiInput) {
            openaiInput.value = initialEnvConfig['OPENAI_API_KEY'] || '';
        }
        if (geminiInput) {
            geminiInput.value = initialEnvConfig['GEMINI_API_KEY'] || '';
        }
        
        // Render custom API keys (including predefined ones)
        renderCustomApiKeys();
    } catch (error) {
        console.error('Error loading environment config:', error);
        showNotification('error', 'Error loading environment configuration.');
    }
}

// Function to update UI indicators for optional fields
function updateOptionalFieldIndicators(optionalKeys, requiredKeys) {
    // Add optional indicator to optional API key fields
    optionalKeys.forEach(key => {
        const inputElement = document.getElementById(key);
        if (inputElement) {
            // Add optional indicator to the label
            const labelElement = inputElement.previousElementSibling?.previousElementSibling;
            if (labelElement && !labelElement.querySelector('.optional-indicator')) {
                const optionalSpan = document.createElement('span');
                optionalSpan.className = 'optional-indicator';
                optionalSpan.textContent = ' (Optional)';
                optionalSpan.style.color = '#6c757d';
                optionalSpan.style.fontSize = '0.9em';
                optionalSpan.style.fontWeight = 'normal';
                labelElement.appendChild(optionalSpan);
            }
            
            // Add placeholder text to indicate it's optional
            if (!inputElement.placeholder) {
                inputElement.placeholder = 'Optional - Leave empty if not needed';
            }
        }
    });
    
    // Add required indicator to required fields
    requiredKeys.forEach(key => {
        const inputElement = document.getElementById(key);
        if (inputElement) {
            // Add required indicator to the label
            const labelElement = inputElement.previousElementSibling?.previousElementSibling;
            if (labelElement && !labelElement.querySelector('.required-indicator')) {
                const requiredSpan = document.createElement('span');
                requiredSpan.className = 'required-indicator';
                requiredSpan.textContent = ' (Required)';
                requiredSpan.style.color = '#dc3545';
                requiredSpan.style.fontSize = '0.9em';
                requiredSpan.style.fontWeight = 'normal';
                labelElement.appendChild(requiredSpan);
            }
            
            // Add placeholder text to indicate it's required
            if (!inputElement.placeholder) {
                inputElement.placeholder = 'Required - Please enter your API key';
            }
        }
    });
}

// Function to render custom API keys in the container
function renderCustomApiKeys() {
    const container = document.getElementById('custom_api_keys_container');
    container.innerHTML = '';
    
    if (customApiKeys.length === 0) {
        container.innerHTML = '<p style="color: #666; font-style: italic;">No custom API keys added yet. Use the buttons above to add predefined keys or create your own.</p>';
        return;
    }
    
    // Separate predefined and custom keys
    const predefinedKeys = customApiKeys.filter(key => key.isPredefined);
    const customKeys = customApiKeys.filter(key => !key.isPredefined);
    
    // Render predefined keys first
    if (predefinedKeys.length > 0) {
        const predefinedSection = document.createElement('div');
        predefinedSection.style.marginBottom = '20px';
        predefinedSection.innerHTML = '<h6 style="margin-bottom: 10px; color: #495057; border-bottom: 1px solid #dee2e6; padding-bottom: 5px;">Predefined API Keys</h6>';
        
        predefinedKeys.forEach((key) => {
            // Find the actual index in the customApiKeys array
            const actualIndex = customApiKeys.findIndex(k => k.name === key.name);
            const keyElement = createApiKeyElement(key, actualIndex, true);
            predefinedSection.appendChild(keyElement);
        });
        
        container.appendChild(predefinedSection);
    }
    
    // Render custom keys
    if (customKeys.length > 0) {
        const customSection = document.createElement('div');
        customSection.innerHTML = '<h6 style="margin-bottom: 10px; color: #495057; border-bottom: 1px solid #dee2e6; padding-bottom: 5px;">Custom API Keys</h6>';
        
        customKeys.forEach((key) => {
            // Find the actual index in the customApiKeys array
            const actualIndex = customApiKeys.findIndex(k => k.name === key.name);
            const keyElement = createApiKeyElement(key, actualIndex, false);
            customSection.appendChild(keyElement);
        });
        
        container.appendChild(customSection);
    }
}

// Function to create an API key element
function createApiKeyElement(key, index, isPredefined) {
    const keyElement = document.createElement('div');
    keyElement.className = 'custom-api-key-item';
    keyElement.style.display = 'flex';
    keyElement.style.alignItems = 'center';
    keyElement.style.marginBottom = '10px';
    keyElement.style.padding = '10px';
    keyElement.style.backgroundColor = isPredefined ? '#f8f9fa' : '#f5f5f5';
    keyElement.style.borderRadius = '4px';
    keyElement.style.border = isPredefined ? '1px solid #dee2e6' : '1px solid #ccc';
    
    const displayName = key.displayName || key.name;
    const keyType = isPredefined ? 'predefined' : 'custom';
    
    // Define tooltips and links for predefined keys
    const tooltipsAndLinks = {
        'NCBI_API_KEY': {
            tooltip: 'NCBI API Key for PubMed/NCBI services',
            link: 'https://support.nlm.nih.gov/kbArticle/?pn=KA-05317',
            linkText: 'Get API Key'
        },
        'ELSEVIER_API_KEY': {
            tooltip: 'Elsevier API Key for Elsevier publications',
            link: 'https://dev.elsevier.com/apikey/manage',
            linkText: 'Get API Key'
        },
        'SPRINGER_API_KEY': {
            tooltip: 'Springer API Key for Springer publications',
            link: 'https://dev.springernature.com/docs/quick-start/api-access/',
            linkText: 'Get API Key'
        },
        'WILEY_API_KEY': {
            tooltip: 'Wiley API Key for Wiley publications',
            link: 'https://onlinelibrary.wiley.com/library-info/resources/text-and-datamining',
            linkText: 'Get API Key'
        },
        'OXFORD_API_KEY': {
            tooltip: 'Oxford API Key for Oxford publications',
            link: '',
            linkText: ''
        },
        'OXFORD_APP_HEADER': {
            tooltip: 'Oxford App Header for Oxford services',
            link: '',
            linkText: ''
        },
        'ENTREZ_EMAIL': {
            tooltip: 'Just enter your email address - no need to register for PubMed searches',
            link: '',
            linkText: ''
        }
    };
    
    const tooltipInfo = tooltipsAndLinks[key.name] || { tooltip: '', link: '', linkText: '' };
    
    keyElement.innerHTML = `
        <div style="flex: 8;">
            <div style="display: flex; align-items: center; margin-bottom: 5px;">
                <label style="font-weight: bold; color: ${isPredefined ? '#495057' : '#212529'}; margin-right: 10px;">
                    ${displayName}
                    ${isPredefined ? '<span style="color: #6c757d; font-size: 0.8em; font-weight: normal;"> (Predefined)</span>' : ''}
                </label>
                ${tooltipInfo.link ? `<a href="${tooltipInfo.link}" target="_blank" style="font-family: Arial, sans-serif; color: blue; text-decoration: underline; margin-right: 10px;">${tooltipInfo.linkText}</a>` : ''}
                ${tooltipInfo.tooltip ? `
                    <span style="font-family: Arial, sans-serif; color: gray; position: relative;">
                        <i class="fas fa-question-circle" style="cursor: pointer;" onmouseover="showTooltip(this, '${tooltipInfo.tooltip}')" onmouseout="hideTooltip(this)"></i>
                    </span>
                ` : ''}
            </div>
            <div class="password-input-wrapper">
                <input type="password" id="custom_key_${index}" value="${key.value || ''}"
                       placeholder="${isPredefined ? 'Enter your ' + displayName : 'Enter your API key'}"
                       style="width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: 4px;">
                <button type="button" class="visibility-toggle" onclick="toggleVisibilityById('custom_key_${index}', this)" aria-label="Show API key">
                    <i class="fas fa-eye"></i>
                </button>
            </div>
        </div>
        <button type="button" onclick="removeCustomApiKey(${index})" 
                style="flex: 1; margin-left: 10px; background-color: #dc3545; color: white; border: none; padding: 8px 12px; border-radius: 4px; cursor: pointer;">
            <i class="fas fa-trash"></i>
        </button>
    `;
    
    return keyElement;
}

// Function to show tooltip
function showTooltip(element, text) {
    // Remove any existing tooltip
    const existingTooltip = document.querySelector('.custom-tooltip');
    if (existingTooltip) {
        existingTooltip.remove();
    }
    
    const tooltip = document.createElement('div');
    tooltip.className = 'custom-tooltip';
    tooltip.textContent = text;
    tooltip.style.cssText = `
        position: absolute;
        background-color: black;
        color: white;
        text-align: center;
        border-radius: 6px;
        padding: 5px 10px;
        font-size: 12px;
        z-index: 1000;
        max-width: 200px;
        word-wrap: break-word;
        opacity: 0;
        transition: opacity 0.3s;
    `;
    
    document.body.appendChild(tooltip);
    
    // Position the tooltip
    const rect = element.getBoundingClientRect();
    tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
    tooltip.style.top = rect.top - tooltip.offsetHeight - 5 + 'px';
    
    // Show the tooltip
    setTimeout(() => {
        tooltip.style.opacity = '1';
    }, 10);
}

// Function to hide tooltip
function hideTooltip(element) {
    const tooltip = document.querySelector('.custom-tooltip');
    if (tooltip) {
        tooltip.remove();
    }
}

// Function to add a new custom API key
function addCustomApiKey() {
    const keyName = document.getElementById('custom_key_name').value.trim();
    const keyValue = document.getElementById('custom_key_value').value.trim();
    
    if (!keyName) {
        showNotification('error', 'Please enter a key name.');
        return;
    }
    
    if (!keyValue) {
        showNotification('error', 'Please enter a key value.');
        return;
    }
    
    // Check if key name already exists
    if (customApiKeys.some(key => key.name === keyName)) {
        showNotification('error', 'A key with this name already exists.');
        return;
    }
    
    // Add the new key to the array
    customApiKeys.push({
        name: keyName,
        value: keyValue
    });
    
    // Clear the input fields
    document.getElementById('custom_key_name').value = '';
    document.getElementById('custom_key_value').value = '';
    
    // Re-render the custom API keys
    renderCustomApiKeys();
    
    showNotification('success', 'Custom API key added successfully.');
}

// Function to remove a custom API key
function removeCustomApiKey(index) {
    if (index >= 0 && index < customApiKeys.length) {
        customApiKeys.splice(index, 1);
        renderCustomApiKeys();
        showNotification('info', 'Custom API key removed.');
    }
}

async function updateEnvConfig() {
    // Get the current LLM provider from the toggle
    const llmToggle = document.getElementById('modelSwitch');
    const currentProvider = llmToggle.dataset.side === 'right' ? 'Gemini' : 'OpenAI';
    
    // Create the base config object with LLM provider
    const updatedEnvConfig = {
        LLM: currentProvider
    };
    
    // Always add both API keys to preserve them (never delete existing keys)
    // Use fallback to empty string if API key is not present or missing
    const openaiInput = document.getElementById('OPENAI_API_KEY');
    const geminiInput = document.getElementById('GEMINI_API_KEY');
    
    updatedEnvConfig.OPENAI_API_KEY = openaiInput ? (openaiInput.value || '') : '';
    updatedEnvConfig.GEMINI_API_KEY = geminiInput ? (geminiInput.value || '') : '';
    
    // Update custom API keys from the DOM
    customApiKeys.forEach((key, index) => {
        const valueElement = document.getElementById(`custom_key_${index}`);
        if (valueElement) {
            key.value = valueElement.value;
        }
    });
    
    // Add all custom API keys (including predefined ones) to the config object
    customApiKeys.forEach(key => {
        updatedEnvConfig[key.name] = key.value;
    });

    // Validate required fields based on current provider
    const requiredFields = currentProvider === 'Gemini' ? ['GEMINI_API_KEY'] : ['OPENAI_API_KEY'];
    const missingFields = requiredFields.filter(field => !updatedEnvConfig[field] || updatedEnvConfig[field].trim() === '');
    
    if (missingFields.length > 0) {
        const providerName = currentProvider === 'Gemini' ? 'Gemini' : 'OpenAI';
        showNotification('error', `Required ${providerName} API key is missing. Please enter your ${providerName} API key.`);
        return;
    }

    try {
        const response = await fetch(`${baseURL}/update_env_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedEnvConfig)
        });

        if (response.ok) {
            showNotification('success', `Environment Configuration updated successfully! `);
        } else {
            showNotification('error', 'Error updating environment configuration.');
        }
    } catch (error) {
        console.error('Error updating environment config:', error);
        showNotification('error', 'Error connecting to server.');
    }
}

function resetAllEnv() {
    if (initialEnvConfig) {
        // Get the original LLM provider
        const originalProvider = initialEnvConfig['LLM'] || 'OpenAI';
        
        // Set the LLM provider
        setLLMProvider(originalProvider);
        
        // Always set placeholders for both inputs first
        const openaiInput = document.getElementById('OPENAI_API_KEY');
        const geminiInput = document.getElementById('GEMINI_API_KEY');
        
        if (openaiInput) {
            openaiInput.placeholder = 'Required - Please enter your OpenAI API key';
        }
        if (geminiInput) {
            geminiInput.placeholder = 'Required - Please enter your Gemini API key';
        }
        
        // Reset both API keys (preserve both)
        // Use fallback to empty string if API key is not present
        if (openaiInput) {
            openaiInput.value = initialEnvConfig.OPENAI_API_KEY || '';
        }
        if (geminiInput) {
            geminiInput.value = initialEnvConfig.GEMINI_API_KEY || '';
        }
        
        // Reset custom API keys (including predefined ones)
        customApiKeys = [];
        const predefinedKeys = [
            'NCBI_API_KEY', 'ELSEVIER_API_KEY', 'SPRINGER_API_KEY', 
            'WILEY_API_KEY', 'OXFORD_API_KEY', 'OXFORD_APP_HEADER', 'ENTREZ_EMAIL'
        ];
        
        for (const key in initialEnvConfig) {
            if (key !== 'OPENAI_API_KEY' && key !== 'GEMINI_API_KEY' && key !== 'LLM' && initialEnvConfig.hasOwnProperty(key)) {
                const isPredefined = predefinedKeys.includes(key);
                customApiKeys.push({
                    name: key,
                    value: initialEnvConfig[key],
                    isPredefined: isPredefined,
                    displayName: isPredefined ? key.replace('_', ' ').replace('API KEY', 'API Key').replace('APP HEADER', 'App Header') : key
                });
            }
        }
        
        // Re-render custom API keys
        renderCustomApiKeys();
        
        showNotification('info', 'Reset to original environment configuration.');
    } else {
        showNotification('error', 'Cannot reset: original environment configuration not loaded.');
    }
}

// Function to add a predefined API key
function addPredefinedApiKey(keyName, displayName) {
    // Check if this key already exists
    const existingKey = customApiKeys.find(key => key.name === keyName);
    if (existingKey) {
        showNotification('info', `${displayName} is already added.`);
        return;
    }
    
    // Add the predefined key
    customApiKeys.push({
        name: keyName,
        value: '',
        isPredefined: true,
        displayName: displayName
    });
    
    // Re-render the custom API keys
    renderCustomApiKeys();
    
    showNotification('success', `${displayName} added successfully.`);
}

// Function to show a pretty notification
function showNotification(type, message) {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    // Add a unique ID for stacking
    const notificationId = `notification-${Date.now()}`;
    notification.id = notificationId;
    
    // Calculate position based on existing notifications
    const existingNotifications = document.querySelectorAll('.notification');
    const topPosition = existingNotifications.length * 80; // 80px spacing between notifications
    
    notification.style.top = `${topPosition}px`;
    
    // Check if this is the refresh message and add refresh button
    const isRefreshMessage = message.includes('refresh the page manually');
    const refreshButton = isRefreshMessage ? `
        <button class="notification-refresh-btn" onclick="location.reload()">
            <i class="fas fa-sync-alt"></i> Refresh
        </button>
    ` : '';
    
    notification.innerHTML = `
        <div class="notification-content">
            <div class="notification-icon">
                ${type === 'success' ? '<i class="fas fa-check-circle"></i>' : 
                  type === 'error' ? '<i class="fas fa-exclamation-circle"></i>' : 
                  '<i class="fas fa-info-circle"></i>'}
            </div>
            <div class="notification-text">
                <div class="notification-message">${message}</div>
                ${refreshButton}
            </div>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Set different durations based on notification type
    const duration = type === 'info' ? 8000 : 3000; // 8 seconds for info, 3 seconds for others
    
    setTimeout(() => {
        notification.classList.add('fade-out');
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 500);
    }, duration);
}

// Tab functionality
function openTab(tabId) {
    // Hide all tab contents
    const tabContents = document.getElementsByClassName('tab-content');
    for (let i = 0; i < tabContents.length; i++) {
        tabContents[i].classList.remove('active');
    }
    
    // Deactivate all tab buttons
    const tabButtons = document.getElementsByClassName('tab-button');
    for (let i = 0; i < tabButtons.length; i++) {
        tabButtons[i].classList.remove('active');
    }
    
    // Show the selected tab content and activate the button
    document.getElementById(tabId).classList.add('active');
    event.currentTarget.classList.add('active');
    
    // Load appropriate configuration based on the tab
    if (tabId === 'frontend-tab') {
        loadConfig();
    } else if (tabId === 'backend-tab') {
        console.log("CHeck")
        loadPromptsConfig();
    } else if (tabId === 'env-tab') {
        loadEnvConfig();
    } else if (tabId === 'backend-files-tab') {
        loadBackendFilesConfig();
    }
}



// Function to update line numbers for code editors
function updateLineNumbers(textareaId) {
    const textarea = document.getElementById(textareaId);
    const lineNumbersContainer = textarea.parentElement.querySelector('.line-numbers');
    
    // Count the number of lines
    const lineCount = textarea.value.split('\n').length;
    
    // Generate line numbers HTML
    let lineNumbersHTML = '';
    for (let i = 1; i <= lineCount; i++) {
        lineNumbersHTML += `<div>${i}</div>`;
    }
    
    // Update the line numbers container
    lineNumbersContainer.innerHTML = lineNumbersHTML;
}

// Function to initialize code editors
function initCodeEditors() {
    const codeTextareas = ['normal_search', 'id_specific_search'];
    
    codeTextareas.forEach(textareaId => {
        const textarea = document.getElementById(textareaId);
        if (textarea) {
            // Update line numbers on load
            updateLineNumbers(textareaId);
            
            // Update line numbers when content changes
            textarea.addEventListener('input', () => {
                updateLineNumbers(textareaId);
            });
            
            // Handle tab key for indentation
            textarea.addEventListener('keydown', (e) => {
                if (e.key === 'Tab') {
                    e.preventDefault();
                    
                    // Get cursor position
                    const start = textarea.selectionStart;
                    const end = textarea.selectionEnd;
                    
                    // Insert 4 spaces at cursor position
                    textarea.value = textarea.value.substring(0, start) + '    ' + textarea.value.substring(end);
                    
                    // Move cursor after the inserted spaces
                    textarea.selectionStart = textarea.selectionEnd = start + 4;
                }
            });
        }
    });
}

// Rich Text Editor Functions
function initRichTextEditor() {
    const editor = document.getElementById('disclaimer-editor');
    const hiddenTextarea = document.getElementById('disclaimer');
    const formatButtons = document.querySelectorAll('.format-btn');
    
    if (editor && hiddenTextarea) {
        // Initialize editor with content from hidden textarea
        editor.innerHTML = hiddenTextarea.value;
        
        // Update hidden textarea when editor content changes
        editor.addEventListener('input', () => {
            updateHiddenTextarea();
        });
        
        // Handle format buttons
        formatButtons.forEach(button => {
            button.addEventListener('click', () => {
                const format = button.getAttribute('data-format');
                applyFormat(format);
            });
        });
    }
}

function applyFormat(format) {
    const editor = document.getElementById('disclaimer-editor');
    
    // Save current selection
    const selection = window.getSelection();
    const range = selection.getRangeAt(0);
    
    // Apply formatting
    document.execCommand(format, false, null);
    
    // Restore focus
    editor.focus();
    
    // Update hidden textarea
    updateHiddenTextarea();
}

function updateHiddenTextarea() {
    const editor = document.getElementById('disclaimer-editor');
    const hiddenTextarea = document.getElementById('disclaimer');
    
    if (editor && hiddenTextarea) {
        // Convert editor content to HTML and store in hidden textarea
        hiddenTextarea.value = editor.innerHTML;
    }
}

// Function to generate code using AI
async function generateAICode(textareaId, type) {
    try {
        // Show loading notification
        showNotification('info', 'Generating code with AI...');
        
        // Get the content from the textarea
        const textarea = document.getElementById(textareaId);
        const content = textarea.value;
        
        // Add loading animation to the button
        const button = document.querySelector(`button[onclick="generateAICode('${textareaId}', '${type}')"]`);
        button.classList.add('ai-button-loading');
        
        // Show the spinner
        const spinner = button.querySelector('.ai-button-spinner');
        if (spinner) {
            spinner.style.display = 'block';
        }
        
        // Create particle effect
        createParticleEffect(button);
        
        // Send the content to the backend API
        const response = await fetch(`${baseURL}/generate_code_endpoint?type=${type}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ article_content: content })
        });
        
        // Parse the response
        const data = await response.json();
        
        // Remove loading animation
        button.classList.remove('ai-button-loading');
        
        // Hide the spinner
        if (spinner) {
            spinner.style.display = 'none';
        }
        
        if (data.status === 'success') {
            // Update the textarea with the generated code
            textarea.value = data.summary;
            
            // Update line numbers
            updateLineNumbers(textareaId);
            
            // Show success notification
            showNotification('success', 'Code generated successfully!');
            
            // Add success animation
            button.classList.add('ai-button-success');
            setTimeout(() => {
                button.classList.remove('ai-button-success');
            }, 2000);
            
            // Show temporary message below the button
            showTemporaryMessage(button, 'Your code has been generated and pasted in below code area');
            
            // Highlight important notes and scroll to them
            highlightImportantNotes(textareaId);
        } else {
            // Show error notification
            showNotification('error', 'Failed to generate code: ' + data.detail);
            
            // Add error animation
            button.classList.add('ai-button-error');
            setTimeout(() => {
                button.classList.remove('ai-button-error');
            }, 2000);
        }
    } catch (error) {
        console.error('Error generating code:', error);
        showNotification('error', 'Error connecting to the server.');
        
        // Remove loading animation and add error animation
        const button = document.querySelector(`button[onclick="generateAICode('${textareaId}')"]`);
        button.classList.remove('ai-button-loading');
        
        // Hide the spinner
        const spinner = button.querySelector('.ai-button-spinner');
        if (spinner) {
            spinner.style.display = 'none';
        }
        
        button.classList.add('ai-button-error');
        setTimeout(() => {
            button.classList.remove('ai-button-error');
        }, 2000);
    }
}

// Function to highlight important notes and scroll to them
function highlightImportantNotes(textareaId) {
    // Find the search section containing the textarea
    const textarea = document.getElementById(textareaId);
    const searchSection = textarea.closest('.search-section');
    
    if (searchSection) {
        // Find all code-note elements within this search section
        const codeNotes = searchSection.querySelectorAll('.code-note');
        
        if (codeNotes.length > 0) {
            // Add highlighting animation to each code note
            codeNotes.forEach((note, index) => {
                // Add highlight class
                note.classList.add('highlight-note');
                
                // Add pulsing animation
                note.style.animation = 'pulseHighlight 2s ease-in-out';
                
                // Remove highlight after animation
                setTimeout(() => {
                    note.classList.remove('highlight-note');
                    note.style.animation = '';
                }, 2000);
            });
            
            // Scroll to the first code note
            setTimeout(() => {
                codeNotes[0].scrollIntoView({ 
                    behavior: 'smooth', 
                    block: 'center' 
                });
            }, 500);
            
            // Show a temporary notification about the notes
            setTimeout(() => {
                showNotification('info', 'Please review the highlighted notes below for important configuration details!');
            }, 1000);
        }
    }
}

// Function to show a temporary message below an element
function showTemporaryMessage(element, message) {
    // Remove any existing temporary message
    const existingMessage = document.querySelector('.temporary-message');
    if (existingMessage) {
        existingMessage.remove();
    }
    
    // Create message element
    const messageElement = document.createElement('div');
    messageElement.className = 'temporary-message';
    messageElement.textContent = message;
    messageElement.style.position = 'absolute';
    messageElement.style.left = '50%';
    messageElement.style.transform = 'translateX(-50%)';
    messageElement.style.marginTop = '10px';
    messageElement.style.padding = '8px 15px';
    messageElement.style.backgroundColor = 'rgba(40, 167, 69, 0.9)';
    messageElement.style.color = 'white';
    messageElement.style.borderRadius = '20px';
    messageElement.style.fontSize = '14px';
    messageElement.style.boxShadow = '0 2px 10px rgba(0, 0, 0, 0.1)';
    messageElement.style.zIndex = '1000';
    messageElement.style.animation = 'fadeInOut 10s forwards';
    
    // Add the message after the button
    element.parentNode.appendChild(messageElement);
    
    // Remove the message after 10 seconds
    setTimeout(() => {
        messageElement.remove();
    }, 10000);
}

// Function to create particle effect
function createParticleEffect(element) {
    // Create particles container
    const particlesContainer = document.createElement('div');
    particlesContainer.style.position = 'absolute';
    particlesContainer.style.top = '0';
    particlesContainer.style.left = '0';
    particlesContainer.style.width = '100%';
    particlesContainer.style.height = '100%';
    particlesContainer.style.pointerEvents = 'none';
    particlesContainer.style.zIndex = '1000';
    particlesContainer.style.overflow = 'hidden';
    
    // Add to the element
    element.style.position = 'relative';
    element.appendChild(particlesContainer);
    
    // Create particles
    for (let i = 0; i < 8; i++) {
        const particle = document.createElement('div');
        particle.style.position = 'absolute';
        particle.style.width = '4px';
        particle.style.height = '4px';
        particle.style.backgroundColor = '#ffffff';
        particle.style.borderRadius = '50%';
        particle.style.pointerEvents = 'none';
        
        // Random position around the button
        const angle = (i / 8) * 2 * Math.PI;
        const distance = 30;
        const startX = 50 + Math.cos(angle) * distance;
        const startY = 50 + Math.sin(angle) * distance;
        
        particle.style.left = startX + '%';
        particle.style.top = startY + '%';
        
        // Add to container
        particlesContainer.appendChild(particle);
        
        // Animate particle
        setTimeout(() => {
            particle.style.transition = 'all 0.8s ease-out';
            particle.style.transform = `translate(${Math.cos(angle) * 100}px, ${Math.sin(angle) * 100}px)`;
            particle.style.opacity = '0';
            
            // Remove particle after animation
            setTimeout(() => {
                if (particle.parentNode) {
                    particle.parentNode.removeChild(particle);
                }
            }, 800);
        }, i * 50);
    }
    
    // Remove particles container after all animations
    setTimeout(() => {
        if (particlesContainer.parentNode) {
            particlesContainer.parentNode.removeChild(particlesContainer);
        }
    }, 1200);
}

// Add CSS styles for the AI button animations
function addAIButtonStyles() {
    const style = document.createElement('style');
    style.textContent = `
        .ai-prompt-btn {
            display: flex;
            align-items: center;
            gap: 8px;
            position: relative;
            overflow: hidden;
            background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
            border: none;
            color: white;
            padding: 10px 20px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(255, 107, 107, 0.2);
        }

        .ai-prompt-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(255, 107, 107, 0.3);
            background: linear-gradient(135deg, #FF8E53 0%, #FF6B6B 100%);
        }

        .ai-prompt-btn:active {
            transform: translateY(0);
            box-shadow: 0 2px 10px rgba(255, 107, 107, 0.2);
        }

        .ai-prompt-btn .ai-button-glow {
            position: absolute;
            width: 100%;
            height: 100%;
            top: 0;
            left: 0;
            background: linear-gradient(45deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transform: translateX(-100%);
            transition: transform 0.6s ease;
        }

        .ai-prompt-btn:hover .ai-button-glow {
            transform: translateX(100%);
        }

        .ai-prompt-btn .ai-button-spinner {
            display: none;
            width: 16px;
            height: 16px;
            border: 2px solid rgba(255, 255, 255, 0.3);
            border-top-color: white;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin-left: 8px;
        }

        .ai-prompt-btn:disabled {
            background: #ccc;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }

        .ai-info-icon {
            position: relative;
            display: flex;
            align-items: center;
        }

        .ai-info-icon .fa-info-circle {
            color: #666;
            font-size: 18px;
            cursor: pointer;
            transition: color 0.3s ease;
            margin-top: 15px;
        }

        .ai-info-icon:hover .fa-info-circle {
            color: #FF6B6B;
        }

        .ai-info-tooltip {
            visibility: hidden;
            width: 250px;
            background-color: rgba(0, 0, 0, 0.9);
            color: #fff;
            text-align: center;
            border-radius: 6px;
            padding: 10px 15px;
            position: absolute;
            z-index: 1;
            left: 50%;
            margin-left: -125px;
            opacity: 0;
            transition: all 0.3s ease;
            font-size: 13px;
            line-height: 1.4;
            bottom: 100%;
            margin-bottom: 10px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
            pointer-events: none;
        }

        .ai-info-icon:hover .ai-info-tooltip {
            visibility: visible;
            opacity: 1;
        }

        .ai-info-tooltip .tooltip-arrow {
            position: absolute;
            bottom: -5px;
            left: 50%;
            margin-left: -5px;
            border-width: 5px;
            border-style: solid;
            border-color: rgba(0, 0, 0, 0.9) transparent transparent transparent;
        }

        /* Highlight animation for code notes */
        .highlight-note {
            text-decoration: underline;
            text-decoration-color: #007bff;
            text-decoration-thickness: 2px;
            text-underline-offset: 2px;
            transition: all 0.3s ease;
        }

        @keyframes pulseHighlight {
            0% {
                text-decoration-color: #007bff;
            }
            50% {
                text-decoration-color: #0056b3;
            }
            100% {
                text-decoration-color: #007bff;
            }
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        @keyframes fadeInOut {
            0% { opacity: 0; transform: translateX(-50%) translateY(-10px); }
            10% { opacity: 1; transform: translateX(-50%) translateY(0); }
            90% { opacity: 1; transform: translateX(-50%) translateY(0); }
            100% { opacity: 0; transform: translateX(-50%) translateY(-10px); }
        }
    `;
    document.head.appendChild(style);
}

// Initialize tooltips for AI info icons
function initAITooltips() {
    // Initialize tooltips for AI Code Generator
    const aiInfoIcons = document.querySelectorAll('.ai-info-icon');
    aiInfoIcons.forEach(icon => {
        const tooltip = icon.querySelector('.ai-info-tooltip');
        icon.addEventListener('mouseover', () => {
            tooltip.style.visibility = 'visible';
            tooltip.style.opacity = '1';
        });
        icon.addEventListener('mouseout', () => {
            tooltip.style.visibility = 'hidden';
            tooltip.style.opacity = '0';
        });
    });
}

// Function to show custom modal
function showModal(title, message, onConfirm) {
    // Create modal elements
    const modalOverlay = document.createElement('div');
    modalOverlay.className = 'modal-overlay';
    
    modalOverlay.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <i class="fas fa-exclamation-triangle"></i>
                <h3 class="modal-title">${title}</h3>
            </div>
            <div class="modal-body">
                ${message}
            </div>
            <div class="modal-footer">
                <button class="modal-button cancel">Cancel</button>
                <button class="modal-button confirm">Confirm Reset</button>
            </div>
        </div>
    `;
    
    // Add to document
    document.body.appendChild(modalOverlay);
    
    // Show modal with animation
    setTimeout(() => {
        modalOverlay.classList.add('active');
    }, 10);
    
    // Handle button clicks
    const cancelButton = modalOverlay.querySelector('.cancel');
    const confirmButton = modalOverlay.querySelector('.confirm');
    
    cancelButton.addEventListener('click', () => {
        modalOverlay.classList.remove('active');
        setTimeout(() => {
            modalOverlay.remove();
        }, 300);
    });
    
    confirmButton.addEventListener('click', () => {
        modalOverlay.classList.remove('active');
        setTimeout(() => {
            modalOverlay.remove();
            onConfirm();
        }, 300);
    });
}

// Function to perform hard reset of configuration
async function hardResetConfig() {
    showModal(
        "Hard Reset Configuration",
        "Are you sure you want to reset all configurations to their default values? This action cannot be undone.",
        async () => {
            try {
                const response = await fetch(`${BACKEND_URL}/fetch_hard_backup_config`, {
                    method: 'GET'
                });
                
                if (response.ok) {
                    showNotification('success', 'Configuration reset successfully');
                    // Show a second notification about manual refresh with longer duration
                    setTimeout(() => {
                        showNotification('info', 'If you don\'t see the changes, please refresh the page manually.');
                    }, 500);
                } else {
                    const error = await response.json();
                    showNotification('error', error.detail || 'Failed to reset configuration');
                }
            } catch (error) {
                showNotification('error', 'An error occurred while resetting configuration');
                console.error('Error resetting configuration:', error);
            }
        }
    );
}

function previewLogo(event) {
    const file = event.target.files[0];
    const previewContainer = document.getElementById('logo_preview');
    const previewImage = document.getElementById('preview_image');
    
    if (file) {
        // Check if file is an image
        if (!file.type.startsWith('image/')) {
            showNotification('error', 'Please select an image file');
            event.target.value = ''; // Clear the file input
            previewContainer.style.display = 'none';
            return;
        }

        // Check file size (max 5MB)
        if (file.size > 5 * 1024 * 1024) {
            showNotification('error', 'Image size should be less than 5MB');
            event.target.value = ''; // Clear the file input
            previewContainer.style.display = 'none';
            return;
        }

        const reader = new FileReader();
        reader.onload = function(e) {
            previewImage.src = e.target.result;
            previewContainer.style.display = 'block';
        };
        reader.readAsDataURL(file);
    } else {
        previewContainer.style.display = 'none';
    }
}

function removeLogo() {
    const fileInput = document.getElementById('site_logo');
    const previewContainer = document.getElementById('logo_preview');
    const previewImage = document.getElementById('preview_image');
    
    // Clear the file input
    fileInput.value = '';
    
    // Clear and hide the preview
    previewImage.src = '';
    previewContainer.style.display = 'none';
    
    showNotification('info', 'Logo removed successfully');
}

// Initialize emoji handling
function initEmojiHandling() {
    const siteIconInput = document.getElementById('site_icon');
    const emojiPreview = document.getElementById('emoji_preview');

    // Update preview when emoji is entered
    siteIconInput.addEventListener('input', function() {
        emojiPreview.textContent = this.value;
    });

    // Initialize preview with current value
    emojiPreview.textContent = siteIconInput.value;
}

// Load the frontend configuration when the page loads
loadConfig();
loadPromptsConfig();
loadEnvConfig();
loadBackendFilesConfig();
initCodeEditors();  // Initialize code editors
initRichTextEditor();  // Initialize rich text editor
addAIButtonStyles();  // Add AI button styles
initAITooltips();  // Initialize AI tooltips
initEmojiHandling();  // Initialize emoji handling
ensurePlaceholders();  // Ensure placeholders are set correctly

// Add event listeners to maintain placeholders
document.addEventListener('DOMContentLoaded', function() {
    const llmToggle = document.getElementById('llm_toggle');
    if (llmToggle) {
        llmToggle.addEventListener('change', function() {
            // Small delay to ensure DOM is updated
            setTimeout(() => {
                ensurePlaceholders();
            }, 200);
        });
    }
    
    // Add mutation observer to watch for input changes
    const openaiInput = document.getElementById('OPENAI_API_KEY');
    const geminiInput = document.getElementById('GEMINI_API_KEY');
    
    if (openaiInput) {
        openaiInput.addEventListener('focus', function() {
            if (!this.value || this.value === '') {
                this.placeholder = 'Required - Please enter your OpenAI API key';
            }
        });
        openaiInput.addEventListener('blur', function() {
            if (!this.value || this.value === '') {
                this.placeholder = 'Required - Please enter your OpenAI API key';
            }
        });
    }
    
    if (geminiInput) {
        geminiInput.addEventListener('focus', function() {
            if (!this.value || this.value === '') {
                this.placeholder = 'Required - Please enter your Gemini API key';
            }
        });
        geminiInput.addEventListener('blur', function() {
            if (!this.value || this.value === '') {
                this.placeholder = 'Required - Please enter your Gemini API key';
            }
        });
    }
});

// Toggle password visibility for a given input id
function toggleVisibilityById(inputId, btn) {
    const input = document.getElementById(inputId);
    if (!input) return;
    if (input.type === 'password') {
        input.type = 'text';
        if (btn && btn.querySelector('i')) {
            btn.querySelector('i').classList.remove('fa-eye');
            btn.querySelector('i').classList.add('fa-eye-slash');
        }
    } else {
        input.type = 'password';
        if (btn && btn.querySelector('i')) {
            btn.querySelector('i').classList.remove('fa-eye-slash');
            btn.querySelector('i').classList.add('fa-eye');
        }
    }
}

// Toggle Normal Search section
function toggleNormalSearchSection() {
    const content = document.getElementById('normal_search_content');
    const chevron = document.getElementById('normal_search_chevron');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        chevron.style.transform = 'rotate(180deg)';
    } else {
        content.style.display = 'none';
        chevron.style.transform = 'rotate(0deg)';
    }
}

// Toggle ID Specific Search section
function toggleIdSpecificSearchSection() {
    const content = document.getElementById('id_specific_search_content');
    const chevron = document.getElementById('id_specific_search_chevron');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        chevron.style.transform = 'rotate(180deg)';
    } else {
        content.style.display = 'none';
        chevron.style.transform = 'rotate(0deg)';
    }
}

// Toggle Local Document Search section
function toggleLocalDocumentSearchSection() {
    const content = document.getElementById('local_document_search_content');
    const chevron = document.getElementById('local_document_search_chevron');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        chevron.style.transform = 'rotate(180deg)';
    } else {
        content.style.display = 'none';
        chevron.style.transform = 'rotate(0deg)';
    }
}

// Toggle Query Cleaning section
function toggleQueryCleaningSection() {
    const content = document.getElementById('query_cleaning_content');
    const chevron = document.getElementById('query_cleaning_chevron');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        chevron.style.transform = 'rotate(180deg)';
    } else {
        content.style.display = 'none';
        chevron.style.transform = 'rotate(0deg)';
    }
}

// Toggle Show References section
function toggleShowReferencesSection() {
    const content = document.getElementById('show_references_content');
    const chevron = document.getElementById('show_references_chevron');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        chevron.style.transform = 'rotate(180deg)';
    } else {
        content.style.display = 'none';
        chevron.style.transform = 'rotate(0deg)';
    }
}

// Load clean_query.py content
async function loadCleanQueryContent() {
    try {
        const response = await fetch(`${baseURL}/fetch_clean_query`);
        if (response.ok) {
            const content = await response.text();
            document.getElementById('query_cleaning').value = content;
        } else {
            // If file doesn't exist, show instructions
            const instructions = `def clean_query(query):
    """
    Cleans and refines a query based on user needs.
    
    Parameters:
    - query (str): The query to clean and refine
    
    Returns:
    - str: The cleaned and refined query
    """
    if not query or not isinstance(query, str):
        return query
    
    # Basic cleaning - remove extra whitespace and normalize
    cleaned_query = query.strip()
    
    # Remove common query artifacts
    cleaned_query = cleaned_query.replace('"', '"').replace('"', '"')
    cleaned_query = cleaned_query.replace(''', "'").replace(''', "'")
    
    # Remove excessive punctuation
    import re
    cleaned_query = re.sub(r'[^\\w\\s\\-\\(\\)\\[\\]\\/\\:\\.\\,\\?]', ' ', cleaned_query)
    cleaned_query = re.sub(r'\\s+', ' ', cleaned_query)
    
    return cleaned_query.strip()`;
            
            document.getElementById('query_cleaning').value = instructions;
        }
    } catch (error) {
        console.error('Error loading clean_query.py:', error);
        // Show instructions if there's an error
        const instructions = `def clean_query(query):
    """
    Cleans and refines a query based on user needs.
    
    Parameters:
    - query (str): The query to clean and refine
    
    Returns:
    - str: The cleaned and refined query
    """
    if not query or not isinstance(query, str):
        return query
    
    # Basic cleaning - remove extra whitespace and normalize
    cleaned_query = query.strip()
    
    # Remove common query artifacts
    cleaned_query = cleaned_query.replace('"', '"').replace('"', '"')
    cleaned_query = cleaned_query.replace(''', "'").replace(''', "'")
    
    # Remove excessive punctuation
    import re
    cleaned_query = re.sub(r'[^\\w\\s\\-\\(\\)\\[\\]\\/\\:\\.\\,\\?]', ' ', cleaned_query)
    cleaned_query = re.sub(r'\\s+', ' ', cleaned_query)
    
    return cleaned_query.strip()`;
        
        document.getElementById('query_cleaning').value = instructions;
    }
}

// Save clean_query.py content
async function saveCleanQueryContent() {
    try {
        const content = document.getElementById('query_cleaning').value;
        const formData = new FormData();
        formData.append('content', content);
        
        const response = await fetch(`${baseURL}/save_clean_query`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        if (result.status === 'success') {
            console.log('clean_query.py saved successfully');
        } else {
            console.error('Error saving clean_query.py:', result.message);
        }
    } catch (error) {
        console.error('Error saving clean_query.py:', error);
    }
}

async function saveState() {
    const stateName = document.getElementById('state_name').value.trim();
    
    if (!stateName) {
        showNotification('error', 'Please enter a state name');
        return;
    }

    try {
        const formData = new FormData();
        formData.append('state_name', stateName);

        const response = await fetch(`${BACKEND_URL}/save_state`, {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            showNotification('success', result.message);
            document.getElementById('state_name').value = '';
        } else {
            showNotification('error', result.detail || 'Failed to save state');
        }
    } catch (error) {
        showNotification('error', 'An error occurred while saving the state');
        console.error('Error saving state:', error);
    }
}

async function loadSavedStates() {
    try {
        const response = await fetch(`${BACKEND_URL}/list_saved_states`);
        const data = await response.json();
        
        const select = document.getElementById('state_select');
        const deleteSelect = document.getElementById('delete_state_select');
        
        select.innerHTML = '<option value="">Select a state...</option>';
        deleteSelect.innerHTML = '<option value="">Select a state...</option>';
        
        data.states.forEach(state => {
            const option = document.createElement('option');
            option.value = state;
            option.textContent = state;
            select.appendChild(option);
            
            const deleteOption = document.createElement('option');
            deleteOption.value = state;
            deleteOption.textContent = state;
            deleteSelect.appendChild(deleteOption);
        });
    } catch (error) {
        showNotification('error', 'Failed to load saved states');
        console.error('Error loading saved states:', error);
    }
}

async function loadState() {
    const stateName = document.getElementById('state_select').value;
    
    if (!stateName) {
        showNotification('error', 'Please select a state to load');
        return;
    }

    showModal(
        "Load Saved State",
        `Are you sure you want to load the state "${stateName}"? This will replace your current configuration.`,
        async () => {
            try {
                const formData = new FormData();
                formData.append('state_name', stateName);

                const response = await fetch(`${BACKEND_URL}/load_state`, {
                    method: 'POST',
                    body: formData
                });

                const result = await response.json();

                if (response.ok) {
                    showNotification('success', result.message);
                    // Reload clean_query.py content after state load
                    loadCleanQueryContent();
                    // Show a second notification about manual refresh with longer duration
                    setTimeout(() => {
                        showNotification('info', 'If you don\'t see the changes, please refresh the page manually.');
                    }, 500);
                } else {
                    showNotification('error', result.detail || 'Failed to load state');
                }
            } catch (error) {
                showNotification('error', 'An error occurred while loading the state');
                console.error('Error loading state:', error);
            }
        }
    );
}

async function deleteState() {
    const stateName = document.getElementById('delete_state_select').value;
    
    if (!stateName) {
        showNotification('error', 'Please select a state to delete');
        return;
    }

    showModal(
        "Delete Saved State",
        `Are you sure you want to delete the state "${stateName}"? This action cannot be undone.`,
        async () => {
            try {
                const formData = new FormData();
                formData.append('state_name', stateName);

                const response = await fetch(`${BACKEND_URL}/delete_state`, {
                    method: 'POST',
                    body: formData
                });

                const result = await response.json();

                if (response.ok) {
                    showNotification('success', result.message);
                    // Reload the saved states to update both dropdowns
                    await loadSavedStates();
                    // Hide the delete section after successful deletion
                    toggleDeleteSection();
                } else {
                    showNotification('error', result.detail || 'Failed to delete state');
                }
            } catch (error) {
                showNotification('error', 'An error occurred while deleting the state');
                console.error('Error deleting state:', error);
            }
        }
    );
}

function toggleDeleteSection() {
    const deleteContainer = document.getElementById('delete_state_container');
    const toggleBtn = document.getElementById('toggle_delete_btn');
    const toggleIcon = document.getElementById('toggle_delete_icon');
    const toggleText = document.getElementById('toggle_delete_text');
    
    if (deleteContainer.style.display === 'none') {
        // Show delete section
        deleteContainer.style.display = 'block';
        toggleText.textContent = 'Hide Delete Options';
        toggleIcon.className = 'fas fa-eye-slash';
        toggleBtn.style.background = 'linear-gradient(135deg, #dc3545, #c82333)';
        toggleBtn.onmouseover = function() {
            this.style.transform = 'translateY(-2px)';
            this.style.boxShadow = '0 4px 12px rgba(220, 53, 69, 0.3)';
        };
        toggleBtn.onmouseout = function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = '0 2px 8px rgba(220, 53, 69, 0.2)';
        };
        
        // Add slide-down animation
        deleteContainer.style.animation = 'slideDown 0.3s ease-out';
    } else {
        // Hide delete section
        deleteContainer.style.display = 'none';
        toggleText.textContent = 'Show Delete Options';
        toggleIcon.className = 'fas fa-trash';
        toggleBtn.style.background = 'linear-gradient(135deg, #6c757d, #495057)';
        toggleBtn.onmouseover = function() {
            this.style.transform = 'translateY(-2px)';
            this.style.boxShadow = '0 4px 12px rgba(108, 117, 125, 0.3)';
        };
        toggleBtn.onmouseout = function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = '0 2px 8px rgba(108, 117, 125, 0.2)';
        };
    }
}

// Function to toggle query contention fields visibility and state
function toggleQueryContentionFields(enabled) {
    const queryContentionTextarea = document.getElementById('QUERY_CONTENTION_PROMPT');
    const queryContentionLabel = document.querySelector('label[for="QUERY_CONTENTION_PROMPT"]');
    const queryContentionResetBtn = document.querySelector('button[data-target="QUERY_CONTENTION_PROMPT"]');
    const checkbox = document.getElementById('query_contention_enabled');
    const checkboxLabel = document.querySelector('label[for="query_contention_enabled"]');
    const checkmark = checkboxLabel.querySelector('span');
    
    if (queryContentionTextarea && queryContentionLabel && queryContentionResetBtn) {
        if (enabled) {
            // Enable the field
            queryContentionTextarea.disabled = false;
            queryContentionTextarea.style.opacity = '1';
            queryContentionTextarea.style.backgroundColor = '';
            queryContentionLabel.style.opacity = '1';
            queryContentionResetBtn.disabled = false;
            queryContentionResetBtn.style.opacity = '1';
            
            // Show checkmark
            if (checkmark) {
                checkmark.style.opacity = '1';
            }
            if (checkboxLabel) {
                checkboxLabel.style.backgroundColor = '#007bff';
                checkboxLabel.style.borderColor = '#007bff';
            }
        } else {
            // Disable and grey out the field
            queryContentionTextarea.disabled = true;
            queryContentionTextarea.style.opacity = '0.5';
            queryContentionTextarea.style.backgroundColor = '#f5f5f5';
            queryContentionLabel.style.opacity = '0.5';
            queryContentionResetBtn.disabled = true;
            queryContentionResetBtn.style.opacity = '0.5';
            
            // Hide checkmark
            if (checkmark) {
                checkmark.style.opacity = '0';
            }
            if (checkboxLabel) {
                checkboxLabel.style.backgroundColor = '#fff';
                checkboxLabel.style.borderColor = '#ced4da';
            }
        }
    }
}

// Function to handle query contention toggle change
function onQueryContentionToggle() {
    const isEnabled = document.getElementById('query_contention_enabled').checked;
    toggleQueryContentionFields(isEnabled);
}

// Function to toggle LLM provider (OpenAI/Gemini)
function toggleLLMProvider(event) {
    // Prevent any default behavior
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    
    const toggle = document.getElementById('modelSwitch');
    const openaiSection = document.getElementById('openai_section');
    const geminiSection = document.getElementById('gemini_section');
    const openaiInput = document.getElementById('OPENAI_API_KEY');
    const geminiInput = document.getElementById('GEMINI_API_KEY');
    const note = document.getElementById('llm_note');
    
    // First, ensure both inputs have their placeholders set
    if (openaiInput) {
        openaiInput.placeholder = 'Required - Please enter your OpenAI API key';
    }
    if (geminiInput) {
        geminiInput.placeholder = 'Required - Please enter your Gemini API key';
    }
    
    // Toggle the side
    const currentSide = toggle.dataset.side;
    const newSide = currentSide === 'left' ? 'right' : 'left';
    toggle.dataset.side = newSide;
    toggle.setAttribute('aria-checked', newSide === 'right' ? 'true' : 'false');
    
    // Dispatch custom event
    toggle.dispatchEvent(new CustomEvent('model-change', {
        bubbles: true,
        detail: { value: newSide === 'right' ? 'Gemini' : 'OpenAI' }
    }));
    
    if (newSide === 'right') {
        // Switch to Gemini
        openaiSection.style.display = 'none';
        geminiSection.style.display = 'block';
        
        // Show note
        if (note) {
            note.style.display = 'block';
            note.style.opacity = '0';
            note.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                note.style.opacity = '1';
                note.style.transform = 'translateY(0)';
            }, 50);
            
            // Hide note after 3 seconds
            setTimeout(() => {
                note.style.opacity = '0';
                note.style.transform = 'translateY(-10px)';
                setTimeout(() => {
                    note.style.display = 'none';
                }, 300);
            }, 3000);
        }
        
        // Ensure Gemini input is focused and placeholder is visible
        setTimeout(() => {
            if (geminiInput && (!geminiInput.value || geminiInput.value === '')) {
                geminiInput.focus();
                geminiInput.blur(); // This will show the placeholder
            }
        }, 100);
    } else {
        // Switch to OpenAI
        geminiSection.style.display = 'none';
        openaiSection.style.display = 'block';
        
        // Show note
        if (note) {
            note.style.display = 'block';
            note.style.opacity = '0';
            note.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                note.style.opacity = '1';
                note.style.transform = 'translateY(0)';
            }, 50);
            
            // Hide note after 3 seconds
            setTimeout(() => {
                note.style.opacity = '0';
                note.style.transform = 'translateY(-10px)';
                setTimeout(() => {
                    note.style.display = 'none';
                }, 300);
            }, 3000);
        }
        
        // Ensure OpenAI input is focused and placeholder is visible
        setTimeout(() => {
            if (openaiInput && (!openaiInput.value || openaiInput.value === '')) {
                openaiInput.focus();
                openaiInput.blur(); // This will show the placeholder
            }
        }, 100);
    }
}

// Helper function to ensure placeholder text is set correctly
function ensurePlaceholders() {
    const openaiInput = document.getElementById('OPENAI_API_KEY');
    const geminiInput = document.getElementById('GEMINI_API_KEY');
    
    if (openaiInput) {
        openaiInput.placeholder = 'Required - Please enter your OpenAI API key';
        // Force placeholder to show if input is empty or missing
        if (!openaiInput.value || openaiInput.value === '') {
            openaiInput.focus();
            openaiInput.blur();
        }
    }
    if (geminiInput) {
        geminiInput.placeholder = 'Required - Please enter your Gemini API key';
        // Force placeholder to show if input is empty or missing
        if (!geminiInput.value || geminiInput.value === '') {
            geminiInput.focus();
            geminiInput.blur();
        }
    }
}

// Function to force placeholder visibility
function forcePlaceholderVisibility(inputElement) {
    if (inputElement && (!inputElement.value || inputElement.value === '')) {
        inputElement.focus();
        inputElement.blur();
    }
}

// Function to set LLM provider based on value
function setLLMProvider(provider) {
    const toggle = document.getElementById('modelSwitch');
    const openaiSection = document.getElementById('openai_section');
    const geminiSection = document.getElementById('gemini_section');
    const openaiInput = document.getElementById('OPENAI_API_KEY');
    const geminiInput = document.getElementById('GEMINI_API_KEY');
    
    // Always ensure both inputs have their placeholders set first
    if (openaiInput) {
        openaiInput.placeholder = 'Required - Please enter your OpenAI API key';
    }
    if (geminiInput) {
        geminiInput.placeholder = 'Required - Please enter your Gemini API key';
    }
    
    if (provider === 'Gemini') {
        toggle.dataset.side = 'right';
        toggle.setAttribute('aria-checked', 'true');
        openaiSection.style.display = 'none';
        geminiSection.style.display = 'block';
        
        // Ensure Gemini input shows placeholder if empty
        setTimeout(() => {
            if (geminiInput && (!geminiInput.value || geminiInput.value === '')) {
                geminiInput.focus();
                geminiInput.blur();
            }
        }, 100);
    } else {
        // Default to OpenAI
        toggle.dataset.side = 'left';
        toggle.setAttribute('aria-checked', 'false');
        openaiSection.style.display = 'block';
        geminiSection.style.display = 'none';
        
        // Ensure OpenAI input shows placeholder if empty
        setTimeout(() => {
            if (openaiInput && (!openaiInput.value || openaiInput.value === '')) {
                openaiInput.focus();
                openaiInput.blur();
            }
        }, 100);
    }
}


// Initialize the modern toggle with keyboard support
function initModernToggle() {
    const toggle = document.getElementById('modelSwitch');
    
    if (toggle) {
        // Add click support
        toggle.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            toggleLLMProvider(e);
        });
        
        // Add keyboard support
        toggle.addEventListener('keydown', (e) => {
            const k = e.key;
            if (k === ' ' || k === 'Enter') {
                e.preventDefault();
                e.stopPropagation();
                toggleLLMProvider(e);
            } else if (k === 'ArrowLeft') {
                e.preventDefault();
                e.stopPropagation();
                if (toggle.dataset.side === 'right') {
                    toggleLLMProvider(e);
                }
            } else if (k === 'ArrowRight') {
                e.preventDefault();
                e.stopPropagation();
                if (toggle.dataset.side === 'left') {
                    toggleLLMProvider(e);
                }
            }
        });
        
        // Add custom event listener for model changes
        toggle.addEventListener('model-change', (e) => {
            console.log('Model changed to:', e.detail.value);
        });
    }
}

// Load saved states when the page loads
document.addEventListener('DOMContentLoaded', () => {
    loadSavedStates();
    initModernToggle();
});



async function generateAIPrompt(promptType) {
    const button = event.currentTarget;
    const spinner = button.querySelector('.ai-button-spinner');
    const originalText = button.querySelector('span').textContent;
    
    try {
        // Show loading state
        button.disabled = true;
        spinner.style.display = 'block';
        button.querySelector('span').textContent = 'Generating...';
        
        // Get the current prompt text
        // Map prompt types to their corresponding textarea IDs
        const promptTypeToId = {
            'question_validity': 'DETERMINE_QUESTION_VALIDITY_PROMPT',
            'general_query': 'GENERAL_QUERY_PROMPT',
            'query_contention': 'QUERY_CONTENTION_PROMPT',
            'relevance': 'RELEVANCE_CLASSIFIER_PROMPT',
            'article_type': 'ARTICLE_TYPE_PROMPT',
            'abstract': 'ABSTRACT_EXTRACTION_PROMPT',
            'review_summary': 'REVIEW_SUMMARY_PROMPT',
            'study_summary': 'STUDY_SUMMARY_PROMPT',
            'relevant_sections': 'RELEVANT_SECTIONS_PROMPT',
            'final_response': 'FINAL_RESPONSE_PROMPT'
        };
        
        const textareaId = promptTypeToId[promptType];
        if (!textareaId) {
            throw new Error(`Invalid prompt type: ${promptType}`);
        }
        
        const promptTextarea = document.getElementById(textareaId);
        if (!promptTextarea) {
            throw new Error(`Could not find textarea with ID: ${textareaId}`);
        }
        
        const currentPrompt = promptTextarea.value;
        console.log(currentPrompt);
        console.log(promptType);
        // Call the backend endpoint
        const response = await fetch(`${BACKEND_URL}/generate_prompt_endpoint`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                article_content: currentPrompt,
                prompt_type: promptType
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to generate prompt');
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            // Update the textarea with the generated prompt
            promptTextarea.value = data.prompt;
            
            // Show success message
            showTemporaryMessage(button, 'Prompt generated successfully!');
            createParticleEffect(button);
        } else {
            throw new Error(data.detail || 'Failed to generate prompt');
        }
    } catch (error) {
        console.error('Error generating prompt:', error);
        showTemporaryMessage(button, 'Failed to generate prompt. Please try again.');
    } finally {
        // Reset button state
        button.disabled = false;
        spinner.style.display = 'none';
        button.querySelector('span').textContent = originalText;
    }
}
