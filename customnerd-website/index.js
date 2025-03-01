const baseURL = window.env.API_URL;  // Adjust the base URL as needed
const disclaimer = `
DietNerd is an exploratory tool designed to enrich your conversations with a registered dietitian or registered dietitian nutritionist, who can then review your profile before providing recommendations.
Please be aware that the insights provided by DietNerd may not fully take into consideration all potential medication interactions or pre-existing conditions.
To find a local expert near you, use this website: https://www.eatright.org/find-a-nutrition-expert
`


document.addEventListener("DOMContentLoaded", () => {

    // Set Page Title
    document.title = window.env.SITE_NAME;

    // Set Tagline
    const taglineElement = document.getElementById("site-tagline");
    if (taglineElement) {
        taglineElement.textContent = window.env.SITE_TAGLINE;
    }

    // Set Disclaimer
    const disclaimerElement = document.querySelector(".disclaimer");
    if (disclaimerElement) {
        disclaimerElement.innerHTML = window.env.DISCLAIMER;
    }
});



/**
 * Asynchronously checks if a given user query is valid.
 *
 * @param {string} userQuery - The user query to be checked.
 * @return {Promise<Object>} A Promise that resolves to the response object.
 * @throws {Error} If the network response is not ok.
 */
async function check_valid(userQuery) {
    console.log("Checking valid");
    try {
        const response = await fetch(`${baseURL}/check_valid/${userQuery}`);
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        const result = await response.json();
        console.log('Check if valid response:', result);
        return result;
    } catch (error) {
        console.error('Error in query_generation:', error);
    }
}


/**
 * Generates an answer based on the given question.
 *
 * @param {string} question - The question to generate an answer for.
 * @return {Promise<Object>} A Promise that resolves to the generated answer.
 * @throws {Error} If the network response is not ok.
 */
const generate = async (question) => {
    try {
        const queryUrl = `${baseURL}/generate/${encodeURIComponent(question)}`;
        const response = await fetch(queryUrl);
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }

        const result = await response.json();
        return result;
    } catch (err) {
        console.error('Fetch error:', err);
        throw err;
    }
};

/**
 * Retrieves a similarity search result from the server based on the provided question.
 *
 * @param {string} question - The question to be searched.
 * @return {Promise<Object>} A promise that resolves to the similarity search result object.
 * @throws {Error} If the network response is not ok.
 */
const get_sim = async (question) => {
    console.log("Getting Sim")
    try {
        const queryUrl = `${baseURL}/db_sim_search/${encodeURIComponent(question)}`;
        const response = await fetch(queryUrl);
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }

        const result = await response.json();
        return result;
    } catch (err) {
        console.error('Fetch error:', err);
        throw err;
    }
};

/**
 * Split the citation into its components using regex
 *
 * @param {string} citation - The citation to be parsed
 * @return {Array} An array containing the authors, title, and journal of the citation
 */
function parseCitation(citation) {
    // Split the citation into its components using regex
    citation = citation.slice(1);
    const firstDotIndex = citation.indexOf('.');
    const secondDotIndex = citation.indexOf('.', firstDotIndex + 1);
    const authors = citation.substring(3, firstDotIndex).trim();
    const title = citation.substring(firstDotIndex + 1, secondDotIndex).trim();
    const journal = citation.substring(secondDotIndex + 1).trim();
    return [authors, title, journal];
}



/**
 * Formats references in the given output as clickable links.
 *
 * @param {string} output - The output containing references.
 * @return {string} The formatted references as a string.
 */
const formatReferences = (output) => {
    const citations = JSON.parse(localStorage.getItem('citations'));
    const citationObj = JSON.parse(localStorage.getItem('referenceObject'));
    const references = extractReferences(output);
    if (references.length === 0) {
        return 'No references available.';
    }

    const seenReferences = new Set();
    const referenceList = references
        .map((ref) => {
            // Normalize the reference number
            const normalizedRef = normalizeReference(ref);

            // Skip if we've already seen this normalized reference
            if (seenReferences.has(normalizedRef)) {
                return null;
            }
            seenReferences.add(normalizedRef);

            const citation = findCitation(ref, citations);
            if (!citation) {
                return null;
            }

            // Check if citationObj[citation] exists before accessing it
            if (!citationObj[citation]) {
                return null;
            }

            const pmcid = citationObj[citation]["PMCID"];
            const fullText = pmcid !== 'None';
            const analysisText = getAnalysisText(fullText);

            const [authors, title, journal] = parseCitation(citation);
            const citationToDisplay = `<strong>${ref} ${title}</br>${authors}<br>${journal}</strong>`;

            return `<a href="reference.html?ref=${ref}" target="_blank">${citationToDisplay}</a> - ${analysisText}`;
        })
        .filter(Boolean)
        .join('<br><br>');

    return `<b>References:</b><br><br> ${referenceList}`;
};
  
  // Function to normalize reference numbers
  const normalizeReference = (ref) => {
    // Remove any non-digit characters and convert to a number
    return parseInt(ref.replace(/\D/g, ''), 10);
  };

/**
 * Extracts references from the given output.
 *
 * @param {string} output - The output containing references.
 * @return {Array} An array of references.
 */
const extractReferences = (output) => {
    const referenceMarkers = [
        "References:", 
        "References", 
        "Reference:", 
        "### References", 
        "### References:", 
        "#### References", 
        "#### References:", 
        "**References:**", 
        "**References**:", 
        "**References**", 
        "Reference"
      ];
      
      // Initialize referencePart as undefined
      let referencePart = undefined;
      
      // Loop through each marker and try to find a match
      for (const marker of referenceMarkers) {
        if (output.includes(marker)) {
          // Split using the first matching marker and break the loop
          referencePart = output.split(marker)[1];
          break;
        }
      }
    
    if (!referencePart) return [];
  
    // Use a regex that matches both [n] and n. formats
    const referenceRegex = /(\[\d+\]|\d+\.)/g;
    
    // Find all matches
    const matches = referencePart.match(referenceRegex) || [];
    
    // Normalize and deduplicate the matches
    const uniqueReferences = [...new Set(matches.map(normalizeReference))];
    
    // Convert back to original format, preferring [n] over n.
    return uniqueReferences.map(num => matches.find(ref => normalizeReference(ref) === num) || `[${num}]`);
  };

/**
 * Finds the citation corresponding to the given reference.
 *
 * @param {string} ref - The reference.
 * @param {Array} citations - The array of citations.
 * @return {string|undefined} The citation corresponding to the reference, or undefined if not found.
 */
const findCitation = (ref, citations) => {
  const refNumber = ref.match(/\d+/)[0];
  return citations.find((citation) => citation.startsWith(`[${refNumber}]`) || citation.startsWith(`${refNumber}.`));
};


/**
 * Returns the analysis text based on whether the citation has full text or not.
 *
 * @param {boolean} fullText - Indicates whether the citation has full text.
 * @return {string} The analysis text.
 */
const getAnalysisText = (fullText) => {
  const iconStyle = 'width: 16px; height: 16px; vertical-align: middle; margin-right: 4px;';
  const analysisText = fullText ? 'Full Text Analysis' : 'Abstract Only Analysis';
  const imageUrl = fullText ? 'assets/full_text.png' : 'assets/abstract.png';
  return `<span style="color: black; font-weight: bold; border: 1px solid ${fullText ? 'green' : 'yellow'}; padding: 2px 4px; background-color: rgba(${fullText ? '0, 128, 0' : '255, 255, 0'}, 0.1); display: inline-flex; align-items: center;"><img src="${imageUrl}" alt="${analysisText}" style="${iconStyle}"><img src="${imageUrl}" alt="${analysisText}" style="${iconStyle}">${analysisText}</span>`;
};


/**
 * Formats the input text by replacing newline characters with `<br>`,
 * double asterisks with `<strong>`, triple hashes with `<strong>`,
 * and hyphens or asterisks with `<li>`.
 *
 * @param {string} input - The input text to be formatted.
 * @param {string} disclaimer - The disclaimer to be appended to the formatted text.
 * @return {string} The formatted text.
 */
const formatText = (input,disclaimer) => {
    // Replace \n with <br>
    let formattedText = input.replace(/\n/g, '<br>');
    // Replace **text** with <strong>text</strong>
    formattedText = formattedText.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Replace ###
    formattedText = formattedText.replace(/### (.*?)(<br>|$)/g, '<strong>$1</strong>$2');
    // Replace "-" with <li> 
    formattedText = formattedText.replace(/[-*] (.*?)(<br>|$)/g, '<li>$1</li>');
    return formattedText;
}

/**
 * Generates a PDF document based on the formatted text content.
 */
const generatePDF = () => {
    const question = document.getElementById('question').value.trim();
    const script = document.createElement('script');
    const text = localStorage.getItem("rawOutput");
    const citationObj = JSON.parse(localStorage.getItem('referenceObject'));
    script.src = 'https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js';
    document.body.appendChild(script);

    script.onload = function() {
        const { jsPDF } = window.jspdf;
        const doc = new jsPDF();

        const lineHeight = 7;
        let y = 20;
        const listItemIndent = 10;
        const maxWidth = 180;
        const pageHeight = doc.internal.pageSize.height;

        // Function to add formatted text with word wrap
        const addFormattedText = (text, startX, fontSize = 12) => {
            let x = startX;
            const lines = text.split('\n');

            lines.forEach(line => {
                x = startX;
                const isListItem = line.trim().startsWith('-');
                if (isListItem) {
                    x += listItemIndent;
                    line = line.substring(line.indexOf('-') + 1).trim();
                    doc.setFont("helvetica", "normal");
                    doc.setFontSize(fontSize);
                    doc.text('•', startX, y);
                }

                const parts = line.split(/(\*\*.*?\*\*)/);

                parts.forEach(part => {
                    if (part.startsWith('**') && part.endsWith('**')) {
                        doc.setFont("helvetica", "bold");
                        part = part.slice(2, -2);
                    } else {
                        doc.setFont("helvetica", "normal");
                    }

                    doc.setFontSize(fontSize);
                    const words = part.split(' ');
                    let currentLine = '';

                    words.forEach(word => {
                        const testLine = currentLine + (currentLine ? ' ' : '') + word;
                        const testWidth = doc.getTextWidth(testLine);

                        if (testWidth > maxWidth - x + 15) {
                            if (y > pageHeight - 20) {
                                doc.addPage();
                                y = 20;
                            }
                            doc.text(currentLine, x, y);
                            y += lineHeight;
                            currentLine = word;
                            x = isListItem ? startX + listItemIndent : startX;
                        } else {
                            currentLine = testLine;
                        }
                    });

                    if (currentLine) {
                        if (y > pageHeight - 20) {
                            doc.addPage();
                            y = 20;
                        }
                        doc.text(currentLine, x, y);
                        x += doc.getTextWidth(currentLine) + 1;
                    }
                });

                y += lineHeight;
                if (y > pageHeight - 20) {
                    doc.addPage();
                    y = 20;
                }
            });
        };

        // Add the question as a title
        doc.setFontSize(16);
        doc.setFont("helvetica", "bold");
        const titleLines = doc.splitTextToSize(question, maxWidth);
        titleLines.forEach(line => {
            doc.text(line, 15, y);
            y += 10;
        });
        y += 10;

        // Add the main content
        addFormattedText(text, 15);

        // Add citation summaries
        doc.addPage();
        y = 20;
        doc.setFontSize(16);
        doc.setFont("helvetica", "bold");
        doc.text("Citation Summaries", 15, y);
        y += 20;

        Object.entries(citationObj).forEach(([citation, data], index) => {
            if (index > 0) {  
                doc.addPage();
                y = 20;
            }

            addFormattedText(`**Citation:** ${citation}`, 15, 14);
            y += lineHeight;
            addFormattedText(`**Summary:**`, 15, 14);
            y += lineHeight;
            addFormattedText(data.Summary, 15);
            y += lineHeight; 
            addFormattedText(`**PMID:** ${data.PMID}`, 15);
            y += lineHeight;
            addFormattedText(`**PMCID:** ${data.PMCID}`, 15);
            y += lineHeight;
            addFormattedText(`**URL:** ${data.URL}`, 15);
            y += lineHeight * 2;
        });

        doc.save("Dietnerd.pdf"); //ADD DATE AND TIME
    };
};

async function runGeneration(userQuery, uploadArticles, insertPMIDs, searchPubmed, pmids, pdfFiles) {
    const answerElement = document.getElementById('output');
    answerElement.innerText = 'Connecting...\n';

    const cleanedPmids = pmids.map(pmid => pmid.trim()).filter(pmid => pmid !== '');
    const formData = new FormData();
    formData.append('user_query', userQuery);
    formData.append('search_pubmed', searchPubmed);
    formData.append('search_pmid', insertPMIDs);
    formData.append('search_pdf', uploadArticles);
    formData.append('pmids', JSON.stringify(cleanedPmids));
    pdfFiles.forEach((file) => formData.append('files', file));
    return new Promise(async (resolve, reject) => {
        try {
            const response = await fetch(`${baseURL}/process_detailed_combined_query`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

            const data = await response.json();
            const sessionId = data.session_id;

            answerElement.innerText += `Got session_id: ${sessionId}\nAnalyzing the user question...\n`;

            const eventSource = new EventSource(`${baseURL}/sse?session_id=${sessionId}`);
            eventSource.onmessage = (event) => {
                const data = JSON.parse(event.data);
                if (data.update) {
                    answerElement.innerText += `${data.update}\n`;

                    if (data.update.end_output) {
                        console.log("Storing the generated answer...");
                        localStorage.setItem('generatedAnswer', JSON.stringify(data.update)); // Store answer
                        eventSource.close();
                        resolve();
                    }
                }
            };

            eventSource.onerror = (error) => {
                console.error('EventSource failed:', error);
                answerElement.innerText += 'Error: EventSource failed\n';
                eventSource.close();
                reject(error);
            };

        } catch (error) {
            console.error('Error:', error);
            answerElement.innerText += `Error: ${error.message}\n`;
            reject(error);
        }
    });
}

/**
 * Retrieves an answer, either from stored generation results or from the database.
 *
 * @param {string} question - The question to retrieve an answer for.
 * @return {Promise<string>} The answer.
 */
const getAnswer = async (question) => {
    // **Check if an answer was already generated and stored**
    const storedAnswer = localStorage.getItem('generatedAnswer');
    if (storedAnswer) {
        const parsedAnswer = JSON.parse(storedAnswer);
        let output = parsedAnswer.end_output;
        output = output.replace(/(^|\n)(\d+)\.\s/g, '\n\n$2. ');
        // Store the citations and reference data
       
        const citations_obj = parsedAnswer.citations_obj;
        const allArticles = parsedAnswer.relevant_articles;
        let citations = parsedAnswer;
        citations = JSON.stringify(citations.citations);

        localStorage.setItem('referenceObject', JSON.stringify(citations_obj));
        localStorage.setItem('citations', citations);
        localStorage.setItem('allArticles', JSON.stringify(allArticles));
        return output;
    }

    return 'No stored answer found';
};

/**
 * Handles processing and displaying the retrieved answer.
 */
async function handleProcessQuery(question) {
    console.log("Processing query with selected search options...");
    document.getElementById('confirmation-container').style.display = 'none';
    
    const resultsElement = document.getElementById('results');
    resultsElement.style.display = 'flex';

    const answerElement = document.getElementById('output');
    const referencesElement = document.getElementById('references');

    answerElement.innerHTML = `<textarea readonly placeholder="Answer will load here, please wait. This may take a minute..."></textarea>`;
    referencesElement.innerHTML = `<textarea readonly placeholder="References will appear here..."></textarea>`;

    try {
        const checkValid = await check_valid(question);
        if (checkValid["response"] !== "good") {
            answerElement.innerText = checkValid["response"];
            return;
        }

        // Create sample PDF and add it to pdfFiles
        const { jsPDF } = window.jspdf;
        const samplePdfDocument = new jsPDF();
        const samplePdfBlob = samplePdfDocument.output('blob');
        const samplePdfFile = new File([samplePdfBlob], 'sample.pdf', { type: 'application/pdf' });
        pdfFiles.unshift(samplePdfFile);

        // Prepare form data for the request
        const formData = new FormData();
        formData.append('user_query', userQuery);
        formData.append('search_pubmed', searchPubmed);
        formData.append('search_pmid', insertPMIDs);
        formData.append('search_pdf', uploadArticles);
        formData.append('pmids', JSON.stringify(cleanedPmids));
        pdfFiles.forEach((file) => formData.append('files', file));

        await runGeneration(question, uploadArticles, insertPMIDs, searchPubmed, pmids, pdfFiles);

        // Fetch and format the answer **from stored data instead of calling the database**
        console.log("Retrieving stored answer...");
        const answer = await getAnswer(question);
        if (answer) {
            console.log("Displaying answer...");
            resultsElement.style.display = 'flex';
            const formattedAnswer = formatText(answer);
            const formattedReferences = formatReferences(answer);
            console.log("Formatted Answer:", formattedAnswer);

            function decodeHTML(html) {
                const txt = document.createElement("textarea");
                txt.innerHTML = html;
                return txt.value;
            }
            answerElement.innerHTML = decodeHTML(formattedAnswer);
            referencesElement.innerHTML = decodeHTML(formattedReferences);

            document.getElementById('generate-pdf-button').classList.remove("hidden");
        } else {
            answerElement.innerHTML = `<textarea readonly>Sorry, we couldn't retrieve an answer at this time.</textarea>`;
        }
    } catch (error) {
        console.error("Error processing query:", error);
        answerElement.innerHTML = `<textarea readonly>Error generating the answer. Please try again.</textarea>`;
    }
}


/**
 * Handles the click event of the submit button.
 * 
 * @returns {Promise<void>} A Promise that resolves when the function completes.
 */
document.getElementById('submit').addEventListener('click', async () => {
    console.log("submit button clicked");
    const submitButton = document.getElementById('submit');
    submitButton.style.backgroundColor = "#ccc";  // Grey out button
    submitButton.style.cursor = "not-allowed";

    const question = document.getElementById('question').value.trim();
    console.log("question: " + question);

    const answerElement = document.getElementById('output');
    const referencesElement = document.getElementById('references');
    const resultsElement = document.getElementById('results');
    const hintElement = document.querySelector('.hint');
    const generatePdfButton = document.getElementById('generate-pdf-button');
    const exampleQuestions = document.getElementById('example-questions');
    
    // Hide example questions and show "Did you know" section
    // exampleQuestions.classList.add('hidden');
    let currentFactIndex = Math.floor(Math.random() * facts.length);
    
    // Set initial content
    // exampleQuestions.innerHTML = `
    //     <h3>Did You Know?</h3>
    //     <div style="text-align: center">
    //         <div class="fact-display">${facts[currentFactIndex]}</div>
    //         <div style="padding: 20px"></div>
    //     </div>
    // `;
    
    // Update fact every second
    setInterval(() => {
        currentFactIndex = (currentFactIndex + 1) % facts.length;
        const factElement = exampleQuestions.querySelector('.fact-display');
        if (factElement) {
            factElement.textContent = facts[currentFactIndex];
        }
    }, 2000);

    // Reset UI
    resultsElement.style.display = 'none';
    generatePdfButton.classList.add("hidden");

    if (!question) {
        answerElement.innerHTML = '<textarea readonly placeholder="Please enter a question."></textarea>';
        return;
    }

    answerElement.innerHTML = '';
    referencesElement.innerHTML = '';

    // **Directly Show Search Strategy Selection (PMID, PDF, PubMed)**
    displaySearchStrategy(question);
});

/**
 * Show search strategy selection (PMID, PDF, PubMed)
 */
function displaySearchStrategy(question) {
    // Remove existing confirmation container if any
    const existingContainer = document.getElementById('confirmation-container');
    if (existingContainer) existingContainer.remove();

    const confirmationContainer = document.createElement('div');
    confirmationContainer.id = 'confirmation-container';
    confirmationContainer.style.padding = '40px';
    confirmationContainer.style.border = '1px solid #ccc';
    confirmationContainer.style.marginTop = '30px';
    confirmationContainer.style.backgroundColor = 'white';
    confirmationContainer.style.width = '80%';
    confirmationContainer.style.maxWidth = '800px';
    confirmationContainer.style.margin = '30px auto';

    confirmationContainer.innerHTML = `
        <h3 style="font-size: 24px; margin-bottom: 20px;">Choose an article search strategy:</h3>
        <h4 style="font-size: 18px; margin-bottom: 15px;">Choose all that apply:</h4>

        <!-- PDF Upload -->
        <div style="margin-bottom: 20px;">
            <input type="checkbox" id="upload-articles" name="search-strategy" style="transform: scale(1.2);">
            <label for="upload-articles" style="font-size: 16px; margin-left: 10px;">Include articles from your computer</label>
            <span class="tooltip" data-tooltip="Only accepts PDF file formats." 
                style="font-size: 16px; margin-left: 10px; border: 1px solid black; border-radius: 50%; 
                display: inline-block; width: 20px; height: 20px; text-align: center; line-height: 20px;">?</span>
        </div>
        <div id="pdf-upload-area" style="display: none; margin-bottom: 20px;">
            <p style="font-size: 14px; margin-bottom: 10px;">(Only PDF files allowed)</p>
            <input type="file" id="pdf-file-input" accept=".pdf" style="display: none;" multiple>
            <div style="display: flex; justify-content: center; align-items: flex-start;">
                <div id="pdf-drop-area" 
                    style="margin-top: 5px; width: 250px; height: 150px; border: 2px solid #007bff; border-radius: 10px;
                    display: flex; flex-direction: column; align-items: center; justify-content: center; box-sizing: border-box;">
                    <label for="pdf-file-input" class="button-style" style="margin-top: 20px; width: 100px;">Browse</label>
                    <p style="margin-top: 10px; color: #888;">or</p>
                    <p style="margin-top: 0px; color: #888;">drop files here</p>
                </div>
                <div id="pdf-file-list" 
                    style="display: flex; flex-wrap: wrap; justify-content: flex-start; align-items: flex-start; 
                    margin-left: 20px; max-width: 350px; max-height: 150px; overflow-y: auto;"></div>
            </div>
        </div>

        <!-- PMID Input -->
        <div style="margin-bottom: 20px;">
            <input type="checkbox" id="insert-pmids" name="search-strategy" style="transform: scale(1.2);">
            <label for="insert-pmids" style="font-size: 16px; margin-left: 10px;">Include particular PubMed Identifiers (PMIDs)</label>
        </div>
        <div id="pmid-input-container" style="display: none; margin-top: 10px;">
            <input type="text" id="pmid-input" placeholder="Enter PMIDs separated by semicolons" style="width: 100%;">
        </div>

        <!-- PubMed Search -->
        <div style="margin-bottom: 20px;">
            <input type="checkbox" id="search-pubmed" name="search-strategy" style="transform: scale(1.2);" checked>
            <label for="search-pubmed" style="font-size: 16px; margin-left: 10px;">Search using PubMed</label>
        </div>

        <div style="display: flex; justify-content: center; margin-top: 20px;">
            <button id="confirm-submit" class="button-style">Submit</button>
        </div>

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

    document.getElementById('container').appendChild(confirmationContainer);

    // Event Listeners for dynamic elements
    document.getElementById('upload-articles').addEventListener('change', (e) => {
        document.getElementById('pdf-upload-area').style.display = e.target.checked ? 'block' : 'none';
    });

    document.getElementById('insert-pmids').addEventListener('change', (e) => {
        document.getElementById('pmid-input-container').style.display = e.target.checked ? 'block' : 'none';
    });

    document.getElementById('confirm-submit').addEventListener('click', async () => {
        handleProcessQuery(question);
    });

    // PDF Upload Feature
    const pdfFileInput = document.getElementById('pdf-file-input');
    const pdfDropArea = document.getElementById('pdf-drop-area');
    const pdfFileList = document.getElementById('pdf-file-list');

    pdfFileInput.addEventListener('change', handleFileSelect);

    pdfDropArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.stopPropagation();
        pdfDropArea.style.backgroundColor = '#f0f0f0';
    });

    pdfDropArea.addEventListener('dragleave', (e) => {
        e.preventDefault();
        e.stopPropagation();
        pdfDropArea.style.backgroundColor = '';
    });

    pdfDropArea.addEventListener('drop', (e) => {
        e.preventDefault();
        e.stopPropagation();
        pdfDropArea.style.backgroundColor = '';
        handleFileSelect(e);
    });

    function handleFileSelect(e) {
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
                pdfFileList.appendChild(fileElement);

                fileElement.querySelector('.delete-file').addEventListener('click', () => {
                    pdfFileList.removeChild(fileElement);
                });
            }
        }
    }
}


/**
 * Process the query after selecting the search strategy
 */
async function handleProcessQuery(question) {
    console.log("Processing query with selected search options...");

    // Hide search strategy selection
    document.getElementById('confirmation-container').style.display = 'none';

    // Show results section
    const resultsElement = document.getElementById('results');
    resultsElement.style.display = 'flex';

    const answerElement = document.getElementById('output');
    const referencesElement = document.getElementById('references');
    const hintElement = document.querySelector('.hint');

    // Show loading message
    answerElement.innerHTML = `<textarea readonly placeholder="Answer will load here, please wait. This may take a minute..."></textarea>`;
    referencesElement.innerHTML = `<textarea readonly placeholder="References will appear here..."></textarea>`;

    try {
        // Check if the question is valid
        const checkValid = await check_valid(question);
        if (checkValid["response"] !== "good") {
            answerElement.innerText = checkValid["response"];
            return;
        }

        // Gather selected search options
        const uploadArticles = document.getElementById('upload-articles').checked;
        const insertPMIDs = document.getElementById('insert-pmids').checked;
        const searchPubmed = document.getElementById('search-pubmed').checked;
        const pmids = document.getElementById('pmid-input').value.split(';').map(pmid => pmid.trim());
        const pdfFiles = Array.from(document.getElementById('pdf-file-input').files);

        // Run the generation process
        await runGeneration(question, uploadArticles, insertPMIDs, searchPubmed, pmids, pdfFiles);

        // Fetch the answer
        console.log("Fetching the answer...");
        const answer = await getAnswer(question);

        if (answer) {
            console.log("Retrieved Answer:", answer);

            // **Update the UI with the answer**
            resultsElement.style.display = 'flex';
            const formattedAnswer = formatText(answer);
            const formattedReferences = formatReferences(answer);
            function decodeHTML(html) {
                const txt = document.createElement("textarea");
                txt.innerHTML = html;
                return txt.value;
            }
            answerElement.innerHTML = decodeHTML(formattedAnswer);
            referencesElement.innerHTML = decodeHTML(formattedReferences);
            
            // Ensure PDF button appears
            const generatePdfButton = document.getElementById('generate-pdf-button');
            generatePdfButton.classList.remove("hidden");

        } else {
            answerElement.innerHTML = `<textarea readonly>Sorry, we couldn't retrieve an answer at this time.</textarea>`;
        }

    } catch (error) {
        console.error("Error processing query:", error);
        answerElement.innerHTML = `<textarea readonly>Error generating the answer. Please try again.</textarea>`;
    }
}



document.getElementById('generate-pdf-button').addEventListener('click', async(event) => {
    generatePDF();
});

// Event listener for the enter key on the input field
document.getElementById('question').addEventListener('keydown', (event) => {
    if (event.key === 'Enter') {
        event.preventDefault(); // Prevent the default form submission behavior
        document.getElementById('submit').click();
    }
});

document.addEventListener('DOMContentLoaded', function() {
    const questionInput = document.getElementById('question');
    const submitButton = document.getElementById('submit');
    const exampleQuestions = document.querySelectorAll('.example-question');

    exampleQuestions.forEach(question => {
        question.addEventListener('click', function() {
            questionInput.value = this.textContent;
            submitButton.click();
        });
    });
});



// Add facts as list
const facts = [
   "The word 'diet' comes from the Greek word 'diaita,' meaning 'way of life.'",
      "Your metabolism slows down by about 2% per decade after your 20s.",
      "Eating too fast can lead to overeating because your brain takes about 20 minutes to register fullness.",
      "Drinking water before meals can reduce calorie intake and aid weight loss.",
      "80% of weight loss is diet-related, while exercise contributes to about 20%.",
      "Eating smaller plates can trick your brain into eating less without feeling deprived.",
      "Skipping breakfast doesn’t slow metabolism, but it may increase cravings later in the day.",
      "Ultra-processed foods make up over 50% of the average American diet.",
      "Your gut contains more bacteria than the total number of cells in your body!",
      "Dark chocolate (85% or higher) can improve brain function and reduce stress.",
      "Spicy foods can slightly boost metabolism due to capsaicin in chili peppers.",
      "Muscle burns more calories than fat, even at rest.",
      "Cold exposure (like ice baths) can activate brown fat, increasing calorie burn.",
      "Sleep deprivation leads to higher cravings for sugary and fatty foods.",
      "Fidgeting throughout the day can burn up to 350 extra calories.",
      "Protein has the highest thermic effect, meaning your body burns more calories digesting it than carbs or fat.",
      "Intermittent fasting can enhance fat burning and improve insulin sensitivity.",
      "Chewing gum burns about 11 calories per hour.",
      "Drinking green tea can boost metabolism and fat burning.",
      "People who track their food intake are more likely to lose weight and keep it off.",
      "Eggs are one of the most nutrient-dense foods, containing almost every vitamin except Vitamin C.",
      "Avocados are technically berries.",
      "Coconut water is similar to human blood plasma and was once used as an IV fluid.",
      "Bananas are naturally radioactive due to their potassium-40 content.",
      "Carrots were originally purple, not orange.",
      "Peppers and kiwis have more vitamin C than oranges.",
      "Salmon gets its pink color from eating krill, which contains astaxanthin.",
      "Oysters contain more zinc than any other food.",
      "Pineapples take nearly 3 years to grow!",
      "Honey never spoils—archaeologists found edible honey in Egyptian tombs.",
      "Humans can survive without food for over a month but only a few days without water.",
      "Cheese is addictive because it contains casein, which triggers opioid receptors.",
      "There’s a disease called 'maple syrup urine disease' that causes urine to smell sweet.",
      "McDonald's salads can contain more calories than a Big Mac.",
      "Cucumber is 96% water, making it one of the most hydrating foods.",
      "The smell of dark chocolate can trigger relaxation.",
      "Ketchup was once sold as medicine in the 1800s.",
      "An apple has more caffeine-like effects than coffee due to its natural sugars.",
      "Rice has been cultivated for over 10,000 years.",
      "There’s a fruit called the 'Miracle Berry' that makes sour foods taste sweet.",
      "The average American consumes 22 teaspoons of sugar per day!",
      "Artificial sweeteners can be 100–700 times sweeter than sugar.",
      "Potato chips are one of the most addictive foods due to their fat-carb combo.",
      "White bread has a higher glycemic index than table sugar!",
      "French fries were invented in Belgium, not France.",
      "Diet sodas can still trigger cravings due to their sweet taste.",
      "Fast food fries used to be fried in beef fat, making them tastier but less healthy.",
      "Sugary drinks are the leading source of added sugar in the modern diet.",
      "Junk food can shrink your brain’s learning and memory center.",
      "Processed meats like bacon and hot dogs are classified as carcinogens.",
      "Eating more fiber reduces the risk of heart disease, diabetes, and obesity.",
      "Fermented foods (like yogurt and kimchi) support gut health and digestion.",
      "The Mediterranean diet is one of the healthiest in the world.",
      "Mindful eating can reduce binge eating and improve digestion.",
      "Eating with others promotes healthier choices.",
      "Drinking coffee before exercise can improve performance and fat-burning.",
      "Nuts are calorie-dense but don’t cause weight gain when eaten in moderation.",
      "Dark leafy greens provide more calcium per calorie than milk!",
      "Healthy fats (like those in olive oil & nuts) improve brain function.",
      "Eating late at night can disrupt sleep and digestion.",
      "Fat doesn’t make you fat—excess calories do.",
      "Eggs don’t raise cholesterol in most people.",
      "Low-fat foods often contain more sugar.",
      "Carbs aren’t inherently bad—quality matters.",
      "You don’t need 8 glasses of water daily—hydration needs vary.",
      "Gluten is only harmful if you have celiac disease or sensitivity.",
      "Microwaving food doesn’t destroy nutrients.",
      "Organic food isn’t always more nutritious.",
      "Fruit sugar is not the same as added sugar.",
      "Detox diets are mostly marketing—your liver detoxes naturally.",
      "Blueberries improve brain function.",
      "Turmeric’s active compound, curcumin, has anti-inflammatory properties.",
      "Chia seeds absorb up to 12 times their weight in water.",
      "Mushrooms are the only plant source of Vitamin D.",
      "Eating fish twice a week reduces heart disease risk.",
      "Green tea may reduce the risk of Alzheimer's.",
      "Ginger can relieve nausea and aid digestion.",
      "Pomegranates contain powerful antioxidants.",
      "Walnuts are the best nut for brain health.",
      "A plant-based diet can extend lifespan.",
      "Chewing food properly aids digestion.",
      "Standing burns 50 more calories per hour than sitting.",
      "Prolonged sitting increases disease risk, even with exercise.",
      "Food cravings can be linked to deficiencies.",
      "Soda taxes have reduced consumption in some countries.",
      "Fasting can improve cell regeneration.",
      "Eating local and seasonal foods benefits health and sustainability.",
      "Some people have a genetic preference for bitter foods.",
      "MSG doesn’t actually cause headaches—it’s a myth.",
      "Cooking with cast iron increases iron intake.",
      "Your body can survive longer without food than sleep.",
      "Celery burns more calories than it provides.",
      "Butter was once considered healthier than margarine.",
      "Most sushi in the U.S. uses farmed fish.",
      "Activated charcoal in food has no real detox benefits.",
      "Your body needs fat to absorb vitamins A, D, E, and K.",
      "Eating too little can slow weight loss.",
      "A glass of red wine has antioxidants but also sugar.",
      "Cooking tomatoes increases their lycopene content.",
      "Variety in diet improves gut health."
];