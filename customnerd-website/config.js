const baseURL = 'http://127.0.0.1:8000';  // Adjust the base URL as needed

let initialConfig;  // Variable to store the initial frontend configuration
let initialBackendConfig;  // Variable to store the initial backend configuration
let initialEnvConfig;  // Variable to store the initial environment configuration
let initialBackendFilesConfig;  // Variable to store the initial backend files configuration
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
    const response = await fetch(`${baseURL}/fetch_frontend_config`);
    const frontendConfig = await response.json();
    const userFlow = frontendConfig.USER_FLOW;
    console.log(document.getElementById('disclaimer').value);
    const updatedConfig = {
        FRONTEND_FLOW: {
        SITE_NAME: document.getElementById('site_name').value,
        // SITE_LOGO: document.getElementById('site_logo').value,
        SITE_LOGO: "assets/customnerd_logo.png",
        SITE_ICON: document.getElementById('site_icon').value,
        SITE_TAGLINE: document.getElementById('site_tagline').value,
        DISCLAIMER: document.getElementById('disclaimer').value,
        QUESTION_PLACEHOLDER: document.getElementById('question_placeholder').value,
        STYLES: {
            BACKGROUND_COLOR: document.getElementById('background_color').value,
            FONT_FAMILY: document.getElementById('font_family').value,
            SUBMIT_BUTTON_BG: document.getElementById('submit_button_bg').value,
            // EXAMPLE_QUESTION_BG: document.getElementById('example_question_bg').value,
            // SIMILAR_QUESTION_BG: document.getElementById('similar_question_bg').value
        },
        API_URL: "http://127.0.0.1:8000"
    },
    USER_FLOW: userFlow
    };

    try {
        const response = await fetch(`${baseURL}/update_frontend_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedConfig)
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
        disclaimer: document.getElementById('backend_disclaimer').value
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

        // Local Document Search Section
        document.getElementById('local_document_search_hint_text_area').value = initialConfig.USER_FLOW.searchStrategies[0].tooltip ?? '';
        document.getElementById('local_document_search_text').value = initialConfig.USER_FLOW.searchStrategies[0].label ?? '';
        document.getElementById('edit_local_document_search').checked = initialConfig.USER_FLOW.searchStrategies[0].visible;

        // Reference Section
        document.getElementById('edit_reference_section_visible').checked = initialConfig.USER_FLOW.reference_section.visible ?? '';
        // Update line numbers for code editors
        updateLineNumbers('normal_search');
        updateLineNumbers('id_specific_search');
        toggleEdit('normal_search', 'edit_normal_search');
        toggleEdit('id_specific_search', 'edit_id_specific_search');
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
    const updatedBackendFilesConfig = {
        normal_search: document.getElementById('normal_search').value,
        id_specific_search: document.getElementById('id_specific_search').value
    };
    const frontendResponse = await fetch(`${baseURL}/fetch_frontend_config`);
    initialConfig = await frontendResponse.json();  // Store the initial config
    initialConfig.USER_FLOW.searchStrategies[0].label = document.getElementById('local_document_search_text').value;
    initialConfig.USER_FLOW.searchStrategies[0].tooltip = document.getElementById('local_document_search_hint_text_area').value;
    initialConfig.USER_FLOW.searchStrategies[0].visible = document.getElementById('edit_local_document_search').checked;

    initialConfig.USER_FLOW.searchStrategies[1].label = document.getElementById('id_specific_search_text').value;
    initialConfig.USER_FLOW.searchStrategies[1].tooltip = document.getElementById('id_specific_search_hint_text_area').value;
    initialConfig.USER_FLOW.searchStrategies[1].visible = document.getElementById('edit_id_specific_search').checked;

    initialConfig.USER_FLOW.searchStrategies[2].label = document.getElementById('normal_search_text').value;
    initialConfig.USER_FLOW.searchStrategies[2].tooltip = document.getElementById('normal_search_hint_text_area').value;
    initialConfig.USER_FLOW.searchStrategies[2].visible = document.getElementById('edit_normal_search').checked;

    initialConfig.USER_FLOW.reference_section.visible = document.getElementById('edit_reference_section_visible').checked;
    try {
        const backendResponse = await fetch(`${baseURL}/update_backend_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedBackendFilesConfig)
        });

        const frontendResponse = await fetch(`${baseURL}/update_frontend_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(initialConfig)
        });

        if (backendResponse.ok && frontendResponse.ok) {
            showNotification('success', 'User Flow updated successfully!');
        } else {
            showNotification('error', 'Error updating configurations.');
        }
    } catch (error) {
        console.error('Error updating configurations:', error);
        showNotification('error', 'Error connecting to server.');
    }
}

function resetAllBackendFiles() {
    if (initialBackendFilesConfig) {
        document.getElementById('normal_search').value = initialBackendFilesConfig.normal_search;
        document.getElementById('id_specific_search').value = initialBackendFilesConfig.id_specific_search;
        
        showNotification('info', 'Reset to original backend files configuration.');
    } else {
        showNotification('error', 'Cannot reset: original backend files configuration not loaded.');
    }
}

// Reset individual field to default
function resetToDefault(field) {
    const activeTab = document.querySelector('.tab-content.active').id;

    if (activeTab === 'frontend-tab') {
        if (initialConfig) {
            if (field === 'SITE_NAME') {
                document.getElementById('site_name').value = initialConfig.SITE_NAME;
            } else if (field === 'SITE_ICON') {
                document.getElementById('site_icon').value = initialConfig.SITE_ICON;
            } else if (field === 'SITE_TAGLINE') {
                document.getElementById('site_tagline').value = initialConfig.SITE_TAGLINE;
            } else if (field === 'DISCLAIMER') {
                // Reset disclaimer in rich text editor
                const editor = document.getElementById('disclaimer-editor');
                const hiddenTextarea = document.getElementById('disclaimer');
                if (editor && hiddenTextarea) {
                    hiddenTextarea.value = initialConfig.DISCLAIMER;
                    editor.innerHTML = initialConfig.DISCLAIMER;
                }
            } else if (field === 'QUESTION_PLACEHOLDER') {
                document.getElementById('question_placeholder').value = initialConfig.QUESTION_PLACEHOLDER;
            } else if (field === 'BACKGROUND_COLOR') {
                document.getElementById('background_color').value = initialConfig.STYLES.BACKGROUND_COLOR;
            } else if (field === 'FONT_FAMILY') {
                document.getElementById('font_family').value = initialConfig.STYLES.FONT_FAMILY;
            } else if (field === 'SUBMIT_BUTTON_BG') {
                document.getElementById('submit_button_bg').value = initialConfig.STYLES.SUBMIT_BUTTON_BG;
            }
            showNotification('info', `Reset to default.`);
        } else {
            showNotification('error', 'Cannot reset: original frontend configuration not loaded.');
        }
    } else if (activeTab === 'backend-tab') {
        if (initialBackendConfig) {
            if (field === 'DETERMINE_QUESTION_VALIDITY_PROMPT') {
                document.getElementById('DETERMINE_QUESTION_VALIDITY_PROMPT').value = initialBackendConfig.DETERMINE_QUESTION_VALIDITY_PROMPT;
            } else if (field === 'GENERAL_QUERY_PROMPT') {
                document.getElementById('GENERAL_QUERY_PROMPT').value = initialBackendConfig.GENERAL_QUERY_PROMPT;
            } else if (field === 'QUERY_CONTENTION_PROMPT') {
                document.getElementById('QUERY_CONTENTION_PROMPT').value = initialBackendConfig.QUERY_CONTENTION_PROMPT;
            } else if (field === 'RELEVANCE_CLASSIFIER_PROMPT') {
                document.getElementById('RELEVANCE_CLASSIFIER_PROMPT').value = initialBackendConfig.RELEVANCE_CLASSIFIER_PROMPT;
            } else if (field === 'ARTICLE_TYPE_PROMPT') {
                document.getElementById('ARTICLE_TYPE_PROMPT').value = initialBackendConfig.ARTICLE_TYPE_PROMPT;
            } else if (field === 'ABSTRACT_EXTRACTION_PROMPT') {
                document.getElementById('ABSTRACT_EXTRACTION_PROMPT').value = initialBackendConfig.ABSTRACT_EXTRACTION_PROMPT;
            } else if (field === 'REVIEW_SUMMARY_PROMPT') {
                document.getElementById('REVIEW_SUMMARY_PROMPT').value = initialBackendConfig.REVIEW_SUMMARY_PROMPT;
            } else if (field === 'STUDY_SUMMARY_PROMPT') {
                document.getElementById('STUDY_SUMMARY_PROMPT').value = initialBackendConfig.STUDY_SUMMARY_PROMPT;
            } else if (field === 'RELEVANT_SECTIONS_PROMPT') {
                document.getElementById('RELEVANT_SECTIONS_PROMPT').value = initialBackendConfig.RELEVANT_SECTIONS_PROMPT;
            } else if (field === 'FINAL_RESPONSE_PROMPT') {
                document.getElementById('FINAL_RESPONSE_PROMPT').value = initialBackendConfig.FINAL_RESPONSE_PROMPT;
            } else if (field === 'DISCLAIMER_TEXT') {
                document.getElementById('DISCLAIMER_TEXT').value = initialBackendConfig.DISCLAIMER_TEXT;
            } else if (field === 'disclaimer') {
                document.getElementById('backend_disclaimer').value = initialBackendConfig.disclaimer;
            }
            showNotification('info', `Reset to default.`);
        } 
        else {
            showNotification('error', 'Cannot reset: original backend configuration not loaded.');
        }
    }
        else if (activeTab === 'env-tab') {
            if (initialEnvConfig) {
                const predefinedKeys = [
                    'NCBI_API_KEY', 'OPENAI_API_KEY', 'ELSEVIER_API_KEY', 
                    'SPRINGER_API_KEY', 'WILEY_API_KEY', 'ENTREZ_EMAIL', 
                    'OXFORD_API_KEY', 'OXFORD_APP_HEADER'
                ];
                
                if (predefinedKeys.includes(field)) {
                    // Reset a predefined key
                    document.getElementById(field).value = initialEnvConfig[field] || '';
                    showNotification('info', `Reset ${field} to default.`);
                } else {
                    // Check if this is a custom key
                    const customKeyIndex = customApiKeys.findIndex(key => key.name === field);
                    if (customKeyIndex !== -1) {
                        // Find the original value in initialEnvConfig
                        const originalValue = initialEnvConfig[field] || '';
                        
                        // Update the custom key value
                        customApiKeys[customKeyIndex].value = originalValue;
                        
                        // Update the input field
                        const inputElement = document.getElementById(`custom_key_${customKeyIndex}`);
                        if (inputElement) {
                            inputElement.value = originalValue;
                        }
                        
                        showNotification('info', `Reset ${field} to default.`);
                    }
                }
            } else {
                showNotification('error', 'Cannot reset: original environment configuration not loaded.');
            }
        }
        else if (activeTab === 'backend-files-tab') {
            console.log(initialBackendFilesConfig);
            console.log(field);
            if (initialBackendFilesConfig) {
                if (field === 'normal_search') {
                    document.getElementById('normal_search').value = initialBackendFilesConfig.normal_search;
                } else if (field === 'id_specific_search') {
                    document.getElementById('id_specific_search').value = initialBackendFilesConfig.id_specific_search;
                }
                showNotification('info', `Reset to default.`);
            } else {
                showNotification('error', 'Cannot reset: original backend files configuration not loaded.');
            }
        }
        
}

async function loadEnvConfig() {
    try {
        const response = await fetch(`${baseURL}/fetch_env_config`);
        initialEnvConfig = await response.json();  // Store the initial config
        
        // Clear custom API keys array
        customApiKeys = [];
        
        for (const key in initialEnvConfig) {
            if (initialEnvConfig.hasOwnProperty(key)) {
                const trimmedKey = key.trim();
                initialEnvConfig[trimmedKey] = initialEnvConfig[key];
                if (trimmedKey !== key) {
                    delete initialEnvConfig[key];
                }
                
                // Check if this is a custom API key (not one of the predefined ones)
                const predefinedKeys = [
                    'NCBI_API_KEY', 'OPENAI_API_KEY', 'ELSEVIER_API_KEY', 
                    'SPRINGER_API_KEY', 'WILEY_API_KEY', 'ENTREZ_EMAIL', 
                    'OXFORD_API_KEY', 'OXFORD_APP_HEADER'
                ];
                
                if (!predefinedKeys.includes(trimmedKey)) {
                    // This is a custom API key
                    customApiKeys.push({
                        name: trimmedKey,
                        value: initialEnvConfig[trimmedKey]
                    });
                }
            }
        }
        
        // Set values for predefined keys
        document.getElementById('NCBI_API_KEY').value = initialEnvConfig['NCBI_API_KEY'.trim()] || '';
        document.getElementById('OPENAI_API_KEY').value = initialEnvConfig['OPENAI_API_KEY'.trim()] || '';
        document.getElementById('ELSEVIER_API_KEY').value = initialEnvConfig['ELSEVIER_API_KEY'.trim()] || '';
        document.getElementById('SPRINGER_API_KEY').value = initialEnvConfig['SPRINGER_API_KEY'.trim()] || '';
        document.getElementById('WILEY_API_KEY').value = initialEnvConfig['WILEY_API_KEY'.trim()] || '';
        document.getElementById('ENTREZ_EMAIL').value = initialEnvConfig['ENTREZ_EMAIL'.trim()] || '';
        document.getElementById('OXFORD_API_KEY').value = initialEnvConfig['OXFORD_API_KEY'.trim()] || '';
        document.getElementById('OXFORD_APP_HEADER').value = initialEnvConfig['OXFORD_APP_HEADER'.trim()] || '';
        
        // Render custom API keys
        renderCustomApiKeys();
    } catch (error) {
        console.error('Error loading environment config:', error);
        showNotification('error', 'Error loading environment configuration.');
    }
}

// Function to render custom API keys in the container
function renderCustomApiKeys() {
    const container = document.getElementById('custom_api_keys_container');
    container.innerHTML = '';
    
    if (customApiKeys.length === 0) {
        container.innerHTML = '<p style="color: #666; font-style: italic;">No custom API keys added yet.</p>';
        return;
    }
    
    customApiKeys.forEach((key, index) => {
        const keyElement = document.createElement('div');
        keyElement.className = 'custom-api-key-item';
        keyElement.style.display = 'flex';
        keyElement.style.alignItems = 'center';
        keyElement.style.marginBottom = '10px';
        keyElement.style.padding = '10px';
        keyElement.style.backgroundColor = '#f5f5f5';
        keyElement.style.borderRadius = '4px';
        
        keyElement.innerHTML = `
            <div style="flex: 8;">
                <label style="font-weight: bold;">${key.name}</label>
                <input type="text" id="custom_key_${index}" value="${key.value}" style="width: 100%; padding: 8px; margin-top: 5px; border: 1px solid #ccc; border-radius: 4px;">
            </div>
            <button type="button" onclick="removeCustomApiKey(${index})" style="flex: 1; margin-left: 10px; background-color: #dc3545; color: white; border: none; padding: 8px 12px; border-radius: 4px; cursor: pointer;">
                <i class="fas fa-trash"></i>
            </button>
        `;
        
        container.appendChild(keyElement);
    });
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
    // Create the base config object with predefined keys
    const updatedEnvConfig = {
        NCBI_API_KEY: document.getElementById('NCBI_API_KEY').value,
        OPENAI_API_KEY: document.getElementById('OPENAI_API_KEY').value,
        ELSEVIER_API_KEY: document.getElementById('ELSEVIER_API_KEY').value,
        SPRINGER_API_KEY: document.getElementById('SPRINGER_API_KEY').value,
        WILEY_API_KEY: document.getElementById('WILEY_API_KEY').value,
        ENTREZ_EMAIL: document.getElementById('ENTREZ_EMAIL').value,
        OXFORD_API_KEY: document.getElementById('OXFORD_API_KEY').value,
        OXFORD_APP_HEADER: document.getElementById('OXFORD_APP_HEADER').value
    };
    
    // Update custom API keys from the DOM
    customApiKeys.forEach((key, index) => {
        const valueElement = document.getElementById(`custom_key_${index}`);
        if (valueElement) {
            key.value = valueElement.value;
        }
    });
    
    // Add custom API keys to the config object
    customApiKeys.forEach(key => {
        updatedEnvConfig[key.name] = key.value;
    });

    try {
        const response = await fetch(`${baseURL}/update_env_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedEnvConfig)
        });

        if (response.ok) {
            showNotification('success', 'Environment Configuration updated successfully!');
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
        // Reset predefined keys
        document.getElementById('NCBI_API_KEY').value = initialEnvConfig.NCBI_API_KEY || '';
        document.getElementById('OPENAI_API_KEY').value = initialEnvConfig.OPENAI_API_KEY || '';
        document.getElementById('ELSEVIER_API_KEY').value = initialEnvConfig.ELSEVIER_API_KEY || '';
        document.getElementById('SPRINGER_API_KEY').value = initialEnvConfig.SPRINGER_API_KEY || '';
        document.getElementById('WILEY_API_KEY').value = initialEnvConfig.WILEY_API_KEY || '';
        document.getElementById('ENTREZ_EMAIL').value = initialEnvConfig.ENTREZ_EMAIL || '';
        document.getElementById('OXFORD_API_KEY').value = initialEnvConfig.OXFORD_API_KEY || '';
        document.getElementById('OXFORD_APP_HEADER').value = initialEnvConfig.OXFORD_APP_HEADER || '';
        
        // Reset custom API keys
        customApiKeys = [];
        const predefinedKeys = [
            'NCBI_API_KEY', 'OPENAI_API_KEY', 'ELSEVIER_API_KEY', 
            'SPRINGER_API_KEY', 'WILEY_API_KEY', 'ENTREZ_EMAIL', 
            'OXFORD_API_KEY', 'OXFORD_APP_HEADER'
        ];
        
        for (const key in initialEnvConfig) {
            if (!predefinedKeys.includes(key) && initialEnvConfig.hasOwnProperty(key)) {
                customApiKeys.push({
                    name: key,
                    value: initialEnvConfig[key]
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

// Function to show a pretty notification
function showNotification(type, message) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    // Set icon based on notification type
    let icon = '';
    if (type === 'success') {
        icon = '<i class="fas fa-check-circle"></i>';
    } else if (type === 'error') {
        icon = '<i class="fas fa-exclamation-circle"></i>';
    } else if (type === 'info') {
        icon = '<i class="fas fa-info-circle"></i>';
    }
    
    // Set notification content
    notification.innerHTML = `
        <div class="notification-content">
            <div class="notification-icon">${icon}</div>
            <div class="notification-message">${message}</div>
            <div class="notification-close" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </div>
        </div>
    `;
    
    // Add to document
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        notification.classList.add('fade-out');
        setTimeout(() => {
            notification.remove();
        }, 500);
    }, 5000);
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

// Function to reset all frontend settings
function resetAllFrontend() {
    resetFrontendToDefault();
}

// Function to reset all backend settings
function resetAllBackend() {
    resetBackendToDefault();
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
async function generateAICode(textareaId) {
    try {
        // Show loading notification
        showNotification('info', 'Generating code with AI...');
        
        // Get the content from the textarea
        const textarea = document.getElementById(textareaId);
        const content = textarea.value;
        
        // Add loading animation to the button
        const button = document.querySelector(`button[onclick="generateAICode('${textareaId}')"]`);
        button.classList.add('ai-button-loading');
        
        // Show the spinner
        const spinner = button.querySelector('.ai-button-spinner');
        if (spinner) {
            spinner.style.display = 'block';
        }
        
        // Create particle effect
        createParticleEffect(button);
        
        // Send the content to the backend API
        const response = await fetch(`${baseURL}/generate_code_endpoint`, {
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
    // ... existing code ...
}

// Add CSS styles for the AI button animations
function addAIButtonStyles() {
    const styleElement = document.createElement('style');
    styleElement.textContent = `
        .ai-code-btn {
            position: relative;
            overflow: hidden;
            transition: all 0.3s ease;
        }
        
        .ai-code-btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 6px 20px rgba(0, 123, 255, 0.4);
        }
        
        .ai-code-btn:hover .ai-button-glow {
            opacity: 1;
        }
        
        .ai-code-btn:active {
            transform: translateY(1px);
            box-shadow: 0 2px 10px rgba(0, 123, 255, 0.3);
        }
        
        .ai-button-loading {
            animation: pulse 1.5s infinite;
        }
        
        .ai-button-loading::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            animation: loading-shine 1.5s infinite;
        }
        
        .ai-button-success {
            animation: success-pulse 0.5s;
            background: linear-gradient(135deg, #00c853 0%, #64dd17 100%) !important;
        }
        
        .ai-button-error {
            animation: error-shake 0.5s;
            background: linear-gradient(135deg, #d50000 0%, #ff1744 100%) !important;
        }
        
        .ai-particle {
            position: fixed;
            pointer-events: none;
            z-index: 9999;
        }
        
        .ai-info-icon:hover .ai-info-tooltip {
            visibility: visible;
            opacity: 1;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        
        @keyframes loading-shine {
            0% { transform: translateX(-100%); }
            100% { transform: translateX(100%); }
        }
        
        @keyframes success-pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }
        
        @keyframes error-shake {
            0%, 100% { transform: translateX(0); }
            10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
            20%, 40%, 60%, 80% { transform: translateX(5px); }
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        @keyframes fadeInOut {
            0% { opacity: 0; transform: translate(-50%, -10px); }
            10% { opacity: 1; transform: translate(-50%, 0); }
            80% { opacity: 1; transform: translate(-50%, 0); }
            100% { opacity: 0; transform: translate(-50%, -10px); }
        }
    `;
    document.head.appendChild(styleElement);
}

// Initialize tooltips for AI info icons
function initAITooltips() {
    const infoIcons = document.querySelectorAll('.ai-info-icon');
    
    infoIcons.forEach(icon => {
        const tooltip = icon.querySelector('.ai-info-tooltip');
        
        // Show tooltip on hover
        icon.addEventListener('mouseenter', () => {
            tooltip.style.visibility = 'visible';
            tooltip.style.opacity = '1';
        });
        
        // Hide tooltip when mouse leaves
        icon.addEventListener('mouseleave', () => {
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
        'Hard Reset Configuration',
        'WARNING: This will reset ALL configurations to their original state. This action cannot be undone. Are you sure you want to proceed?',
        async () => {
            try {
                // Show loading notification
                showNotification('info', 'Performing hard reset...');

                // Call the hard reset endpoint
                const response = await fetch(`${baseURL}/fetch_hard_backup_config`);
                
                if (response.ok) {
                    // Reload all configurations
                    await loadConfig();
                    await loadPromptsConfig();
                    await loadEnvConfig();
                    await loadBackendFilesConfig();
                    
                    showNotification('success', 'Configuration has been reset to original state.');
                } else {
                    throw new Error('Failed to reset configuration');
                }
            } catch (error) {
                console.error('Error performing hard reset:', error);
                showNotification('error', 'Error performing hard reset. Please try again.');
            }
        }
    );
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
