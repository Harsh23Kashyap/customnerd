const baseURL = 'http://127.0.0.1:8000';  // Adjust the base URL as needed

let initialConfig;  // Variable to store the initial frontend configuration
let initialBackendConfig;  // Variable to store the initial backend configuration

// Frontend Configuration Functions
async function loadConfig() {
    try {
        const response = await fetch(`${baseURL}/fetch_frontend_config`);
        initialConfig = await response.json();  // Store the initial config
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
    } catch (error) {
        console.error('Error loading config:', error);
        showNotification('error', 'Error loading frontend configuration.');
    }
}

async function updateConfig() {
    console.log(document.getElementById('site_tagline').value);
    const updatedConfig = {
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
async function loadBackendConfig() {
     console.log("hello1")
    try {
        const response = await fetch(`${baseURL}/fetch_backend_config`);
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
        const response = await fetch(`${baseURL}/update_backend_config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedBackendConfig)
        });
        
        if (response.ok) {
            showNotification('success', 'Backend configuration updated successfully!');
        } else {
            showNotification('error', 'Error updating backend configuration.');
        }
    } catch (error) {
        console.error('Error updating backend config:', error);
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
                document.getElementById('disclaimer').value = initialConfig.DISCLAIMER;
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
        else if (activeTab === 'env-tab') {
            if (initialEnvConfig) {
                if (field === 'NCBI_API_KEY') {
                    document.getElementById('NCBI_API_KEY').value = initialEnvConfig.NCBI_API_KEY;
                }
                // else if (field === 'hf_token') {
                //     document.getElementById('hf_token').value = initialEnvConfig.hf_token;
                    
                // } 
                else if (field === 'OPENAI_API_KEY') {
                    document.getElementById('OPENAI_API_KEY').value = initialEnvConfig.OPENAI_API_KEY;
                } else if (field === 'ELSEVIER_API_KEY') {
                    document.getElementById('ELSEVIER_API_KEY').value = initialEnvConfig.ELSEVIER_API_KEY;
                } else if (field === 'SPRINGER_API_KEY') {
                    document.getElementById('SPRINGER_API_KEY').value = initialEnvConfig.SPRINGER_API_KEY;
                } else if (field === 'WILEY_API_KEY') {
                    document.getElementById('WILEY_API_KEY').value = initialEnvConfig.WILEY_API_KEY;
                } else if (field === 'ENTREZ_EMAIL') {
                    document.getElementById('ENTREZ_EMAIL').value = initialEnvConfig.ENTREZ_EMAIL;
                } else if (field === 'OXFORD_API_KEY') {
                    document.getElementById('OXFORD_API_KEY').value = initialEnvConfig.OXFORD_API_KEY;
                } else if (field === 'OXFORD_APP_HEADER') {
                    document.getElementById('OXFORD_APP_HEADER').value = initialEnvConfig.OXFORD_APP_HEADER;
                } 
                // else if (field === 'IEEEXPLORE_API_KEY') {
                //     document.getElementById('IEEEXPLORE_API_KEY').value = initialEnvConfig.IEEEXPLORE_API_KEY;
                // }
                showNotification('info', `Reset to default.`);
            } else {
                showNotification('error', 'Cannot reset: original environment configuration not loaded.');
            }
        }
        else {
            showNotification('error', 'Cannot reset: original backend configuration not loaded.');
        }
    }
}

async function loadEnvConfig() {
    try {
        const response = await fetch(`${baseURL}/fetch_env_config`);
        initialEnvConfig = await response.json();  // Store the initial config
        console.log(initialEnvConfig);
        for (const key in initialEnvConfig) {
            if (initialEnvConfig.hasOwnProperty(key)) {
                const trimmedKey = key.trim();
                initialEnvConfig[trimmedKey] = initialEnvConfig[key];
                if (trimmedKey !== key) {
                    delete initialEnvConfig[key];
                }
            }
        }
        // document.getElementById('hf_token').value = initialEnvConfig.hf_token;
        document.getElementById('NCBI_API_KEY').value = initialEnvConfig['NCBI_API_KEY'.trim()];
        document.getElementById('OPENAI_API_KEY').value = initialEnvConfig['OPENAI_API_KEY'.trim()];
        document.getElementById('ELSEVIER_API_KEY').value = initialEnvConfig['ELSEVIER_API_KEY'.trim()];
        document.getElementById('SPRINGER_API_KEY').value = initialEnvConfig['SPRINGER_API_KEY'.trim()];
        document.getElementById('WILEY_API_KEY').value = initialEnvConfig['WILEY_API_KEY'.trim()];
        document.getElementById('ENTREZ_EMAIL').value = initialEnvConfig['ENTREZ_EMAIL'.trim()];
        document.getElementById('OXFORD_API_KEY').value = initialEnvConfig['OXFORD_API_KEY'.trim()];
        document.getElementById('OXFORD_APP_HEADER').value = initialEnvConfig['OXFORD_APP_HEADER'.trim()];
        // document.getElementById('IEEEXPLORE_API_KEY').value = initialEnvConfig['IEEEXPLORE_API_KEY'.trim()];
    } catch (error) {
        console.error('Error loading environment config:', error);
        showNotification('error', 'Error loading environment configuration.');
    }
}

async function updateEnvConfig() {
    const updatedEnvConfig = {
        // hf_token: document.getElementById('hf_token').value,
        NCBI_API_KEY: document.getElementById('NCBI_API_KEY').value,
        OPENAI_API_KEY: document.getElementById('OPENAI_API_KEY').value,
        ELSEVIER_API_KEY: document.getElementById('ELSEVIER_API_KEY').value,
        SPRINGER_API_KEY: document.getElementById('SPRINGER_API_KEY').value,
        WILEY_API_KEY: document.getElementById('WILEY_API_KEY').value,
        ENTREZ_EMAIL: document.getElementById('ENTREZ_EMAIL').value,
        OXFORD_API_KEY: document.getElementById('OXFORD_API_KEY').value,
        OXFORD_APP_HEADER: document.getElementById('OXFORD_APP_HEADER').value
        // IEEEXPLORE_API_KEY: document.getElementById('IEEEXPLORE_API_KEY').value
    };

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
        // document.getElementById('hf_token').value = initialEnvConfig.hf_token;
        document.getElementById('NCBI_API_KEY').value = initialEnvConfig.NCBI_API_KEY;
        document.getElementById('OPENAI_API_KEY').value = initialEnvConfig.OPENAI_API_KEY;
        document.getElementById('ELSEVIER_API_KEY').value = initialEnvConfig.ELSEVIER_API_KEY;
        document.getElementById('SPRINGER_API_KEY').value = initialEnvConfig.SPRINGER_API_KEY;
        document.getElementById('WILEY_API_KEY').value = initialEnvConfig.WILEY_API_KEY;
        document.getElementById('ENTREZ_EMAIL').value = initialEnvConfig.ENTREZ_EMAIL;
        document.getElementById('OXFORD_API_KEY').value = initialEnvConfig.OXFORD_API_KEY;
        document.getElementById('OXFORD_APP_HEADER').value = initialEnvConfig.OXFORD_APP_HEADER;
        // document.getElementById('IEEEXPLORE_API_KEY').value = initialEnvConfig.IEEEXPLORE_API_KEY;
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
        loadBackendConfig();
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

// Load the frontend configuration when the page loads
loadConfig();
loadBackendConfig();
loadEnvConfig();
