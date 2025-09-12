/**
 * Search strategy configuration for DietNerd
 * This file contains the functions for handling search strategies
 * that can be used to find articles for answering user queries.
 */

// Get search strategies from user_env.js
const searchStrategies = window.env.USER_FLOW.searchStrategies;
const referenceSection = window.env.USER_FLOW.reference_section;

/**
 * Generates HTML for the search strategy selection UI
 * @param {string} question - The user's question
 * @returns {string} HTML string for the search strategy selection UI
 */
function generateSearchStrategyHTML(question) {
  let html = `
    <h3 style="font-size: 24px; margin-bottom: 20px;">Choose an article search strategy:</h3>
    <h4 style="font-size: 18px; margin-bottom: 15px;">Choose all that apply:</h4>
  `;
  
  // Add each search strategy
  searchStrategies.forEach(strategy => {
    if (!strategy.visible) return;

    html += `
      <div style="margin-bottom: 20px;">
        <input type="checkbox" id="${strategy.id}" name="search-strategy" style="transform: scale(1.2);" ${strategy.defaultChecked ? 'checked' : ''}>
        <label for="${strategy.id}" style="font-size: 16px; margin-left: 10px;">${strategy.label}</label>
        ${strategy.tooltip ? `
          <span class="tooltip" data-tooltip="${strategy.tooltip}" 
              style="font-size: 16px; margin-left: 10px; border: 1px solid black; border-radius: 50%; 
              display: inline-block; width: 20px; height: 20px; text-align: center; line-height: 20px;">?</span>
        ` : ''}
      </div>
    `;

    // Add additional UI elements based on strategy type
    if (strategy.type === 'file-upload') {
      html += `
        <div id="${strategy.id}-area" style="display: none; margin-bottom: 20px;">
          <p style="font-size: 14px; margin-bottom: 10px;">(Only PDF files allowed)</p>
          <input type="file" id="${strategy.id}-file-input" accept="${strategy.accept}" style="display: none;" ${strategy.multiple ? 'multiple' : ''}>
          <div style="display: flex; justify-content: center; align-items: flex-start; gap: 24px; margin-top: 16px;">
            <div id="${strategy.id}-drop-area" 
                style="width: 280px; height: 180px; border: 2px dashed #007bff; border-radius: 16px;
                display: flex; flex-direction: column; align-items: center; justify-content: center; 
                box-sizing: border-box; background-color: #f8fafc;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); cursor: pointer; position: relative;
                overflow: hidden;">
                <div style="width: 48px; height: 48px; background-color: #007bff;
                    border-radius: 12px; display: flex; align-items: center; justify-content: center; margin-bottom: 16px;
                    box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" style="color: white;">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <polyline points="14,2 14,8 20,8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <line x1="16" y1="13" x2="8" y2="13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <line x1="16" y1="17" x2="8" y2="17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <polyline points="10,9 9,9 8,9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </div>
                <button type="button" onclick="document.getElementById('${strategy.id}-file-input').click()" 
                    style="background-color: #007bff; color: white; 
                    border: none; border-radius: 12px; padding: 12px 24px; font-size: 14px; font-weight: 600;
                    cursor: pointer; transition: all 0.3s ease; box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
                    margin-bottom: 8px; letter-spacing: 0.5px;">
                    Choose Files
                </button>
                <p style="margin: 0; color: #888; font-size: 13px; font-weight: 500;">or drag & drop here</p>
            </div>
            <div id="${strategy.id}-file-list" 
                style="display: flex; flex-wrap: wrap; justify-content: flex-start; align-items: flex-start; 
                gap: 12px; max-width: 400px; max-height: 180px; overflow-y: auto; padding: 8px;
                background-color: #f8fafc; border-radius: 12px; border: 1px solid #e2e8f0;"></div>
          </div>
        </div>
      `;
    } else if (strategy.type === 'text-input') {
      html += `
        <div id="${strategy.id}-input-container" style="display: none; margin-top: 10px;">
          <input type="text" id="${strategy.id}-input" placeholder="${strategy.tooltip}" style="width: 100%;">
        </div>
      `;
    }
  });

  // Add submit button
  html += `
    <div style="display: flex; justify-content: center; margin-top: 20px;">
      <button id="confirm-submit" class="button-style">Submit</button>
    </div>
  `;

  // Add styles
  html += `
    <style>
      .button-style {
        width: 300px;
        height: 50px;
        background-color: #007bff;
        color: #fff;
        border: none;
        border-radius: 10px;
        cursor: pointer;
        font-size: 16px;
        font-weight: bold;
        transition: background-color 0.3s ease;
      }
      .button-style:hover {
        background-color: #0056b3;
      }
      .tooltip {
        position: relative;
        cursor: pointer;
      }
      .tooltip::after {
        content: attr(data-tooltip);
        position: absolute;
        bottom: 125%;
        left: 50%;
        transform: translateX(-50%);
        background-color: rgba(128, 128, 128, 0.9);
        color: #fff;
        padding: 5px 10px;
        border-radius: 4px;
        width: 500px;
        display: block;
        white-space: pre-wrap;
        word-wrap: break-word;
        opacity: 0;
        visibility: hidden;
        transition: opacity 0.3s, visibility 0.3s;
        z-index: 1000;
      }
      .tooltip:hover::after {
        opacity: 1;
        visibility: visible;
      }
    </style>
  `;

  return html;
}

/**
 * Sets up event listeners for the search strategy UI
 * @param {string} question - The user's question
 */
function setupSearchStrategyEventListeners(question) {
  // Event Listeners for dynamic elements
  searchStrategies.forEach(strategy => {
    if (!strategy.visible) return;

    const checkbox = document.getElementById(strategy.id);
    if (!checkbox) return;

    checkbox.addEventListener('change', (e) => {
      if (strategy.type === 'file-upload') {
        document.getElementById(`${strategy.id}-area`).style.display = e.target.checked ? 'block' : 'none';
      } else if (strategy.type === 'text-input') {
        document.getElementById(`${strategy.id}-input-container`).style.display = e.target.checked ? 'block' : 'none';
      }
    });

    // Set initial visibility based on default checked state
    if (strategy.type === 'file-upload' && strategy.defaultChecked) {
      document.getElementById(`${strategy.id}-area`).style.display = 'block';
    } else if (strategy.type === 'text-input' && strategy.defaultChecked) {
      document.getElementById(`${strategy.id}-input-container`).style.display = 'block';
    }
  });

  // Submit button event listener
  document.getElementById('confirm-submit').addEventListener('click', async () => {
    handleProcessQuery(question);
  });

  // Set up file upload functionality
  setupFileUploadHandlers();
}

/**
 * Sets up file upload handlers for all file upload strategies
 */
function setupFileUploadHandlers() {
  searchStrategies.forEach(strategy => {
    if (strategy.type !== 'file-upload' || !strategy.visible) return;

    const fileInput = document.getElementById(`${strategy.id}-file-input`);
    const dropArea = document.getElementById(`${strategy.id}-drop-area`);
    const fileList = document.getElementById(`${strategy.id}-file-list`);

    if (!fileInput || !dropArea || !fileList) return;

    fileInput.addEventListener('change', (e) => handleFileSelect(e, strategy, fileList));

    dropArea.addEventListener('dragover', (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropArea.style.backgroundColor = '#f0f0f0';
    });

    dropArea.addEventListener('dragleave', (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropArea.style.backgroundColor = '';
    });

    dropArea.addEventListener('drop', (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropArea.style.backgroundColor = '';
      handleFileSelect(e, strategy, fileList);
    });
  });
}

/**
 * Handles file selection for file upload strategies
 * @param {Event} e - The event object
 * @param {Object} strategy - The search strategy object
 * @param {HTMLElement} fileList - The file list element
 */
function handleFileSelect(e, strategy, fileList) {
  const files = e.target.files || e.dataTransfer.files;
  for (let file of files) {
    if (file.type === 'application/pdf') {
      const fileElement = document.createElement('div');
      fileElement.className = 'pdf-file';
      fileElement.style.margin = '5px';
      fileElement.style.padding = '5px';
      fileElement.style.display = 'flex';
      fileElement.style.alignItems = 'center';
      fileElement.style.maxWidth = '140px';
      fileElement.innerHTML = `
        <i class="fas fa-file-pdf" style="color: #E4F8AC; margin-right: 5px;"></i>
        <span style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-right: 5px;">${file.name}</span>
        <span class="delete-file" style="margin-left: auto; cursor: pointer;">
          <i class="fas fa-trash" style="color: red; transition: color 0.3s;"></i>
        </span>
      `;
      fileElement.file = file;
      fileList.appendChild(fileElement);

      fileElement.querySelector('.delete-file').addEventListener('click', () => {
        fileList.removeChild(fileElement);
      });
    }
  }
}

/**
 * Gets the selected search strategies and their values
 * @returns {Object} Object containing the selected search strategies and their values
 */
function getSelectedSearchStrategies() {
  const result = {};
  
  searchStrategies.forEach(strategy => {
    if (!strategy.visible) return;
    
    const checkbox = document.getElementById(strategy.id);
    if (!checkbox) return;
    
    result[strategy.id] = {
      selected: checkbox.checked,
      value: null
    };
    
    if (strategy.type === 'text-input' && checkbox.checked) {
      const input = document.getElementById(`${strategy.id}-input`);
      if (input) {
        result[strategy.id].value = input.value;
      }
    } else if (strategy.type === 'file-upload' && checkbox.checked) {
      const fileList = document.getElementById(`${strategy.id}-file-list`);
      if (fileList) {
        result[strategy.id].files = Array.from(fileList.children).map(el => el.file);
      }
    }
  });
  
  return result;
}

// Export functions and objects
window.searchStrategies = searchStrategies;
window.generateSearchStrategyHTML = generateSearchStrategyHTML;
window.setupSearchStrategyEventListeners = setupSearchStrategyEventListeners;
window.getSelectedSearchStrategies = getSelectedSearchStrategies; 
window.referenceSection = referenceSection;