# Custom-Nerd

![Custom-Nerd Logo](customnerd-website/assets/customnerd_logo.png)

Custom-Nerd is a web-based LLM-powered tool that answers domain-specific questions by extracting and summarizing information from academic papers sourced from multiple academic databases including PubMed, IEEE Xplore, Springer, Wiley, and Oxford Academic. Users can ask questions on various topics within their chosen domain and receive detailed, evidence-based responses based on the latest research. It utilizes a unique article search strategy and is built with multiple safety-motivated touchpoints, including a safety analysis that evaluates the pros, cons, and risks of the topics in question.

The tool is designed to provide reliable and up-to-date information for individuals, professionals, and researchers alike. Our mission is to enrich domain knowledge and equip users with evidence-based information from academic literature.

## Features

- Query-based domain-specific information
- Evidence-based answers backed by scientific research
- Similar question suggestions
- PDF generation of answers
- Reference analysis with links to full articles
- Multi-database academic paper sourcing

## Technology Stack

- Frontend: HTML, CSS, JavaScript
- Backend: FastAPI, Python
- Databases: MySQL
- LLM Integration: OpenAI GPT

## Project Structure

- `customnerd-website/`: Frontend application files
  - `index.html`: Main page of the application
  - `index.js`: Core functionality for querying and displaying answers
  - `index.css`: Styles for the main page
  - `reference.html`: Page for displaying detailed reference information
  - `reference.js`: Functionality for the reference page
  - `reference.css`: Styles for the reference page
  - `about.html`: Information about Custom-Nerd and the team
  - `about.css`: Styles for the about page
  - `contact.html`: Contact form for user feedback
  - `contact.css`: Styles for the contact page
  - `env.js`: Environment variables for API endpoints
  - `user_env.js`: User-specific environment variables (site name, logo, icons)
  - `user_based.js`: User-specific based on user input

- `customnerd-backend/`: Backend application files
  - `main.py`: Main FastAPI application file
  - `helper_functions.py`: Helper functions for the backend
  - `openai_functions.py`: OpenAI prompts for the backend for user to configure

  - API endpoints
  - Database connections
  - LLM integration
  - Academic database interfaces


## Getting Started

Follow these steps to set up and run Custom-Nerd locally:

1. Navigate inside the repository and run the following commands:
   ```bash
   chmod +x setup_and_run.sh
   chmod +x run_uvicorn.sh
   ```

2. Then, execute the script:
   ```bash
   ./setup_and_run.sh
   ```
   This will install all the necessary dependencies.

3. Finally, run:
   ```bash
   ./run_uvicorn.sh
   ```

4. In your browser, open:
   ```
   customnerd-website/index.html
   ```
   Test the frontend by entering a question. If it doesn't work initially, press Ctrl+C (or Command+C on Mac) in the terminal to stop the server, then run `./run_uvicorn.sh` again to restart the backend.

5. Wait for the following message to appear in the terminal:
   ```
   INFO:     Application startup complete
   ```
   This indicates that the backend server is fully initialized and ready to handle requests.

6. Only then proceed to open:
   ```
   customnerd-website/index.html
   ```
   in your browser to start using Custom-Nerd.

7. Click on the "Configuration" button at the top right corner. 

**Make sure to update your keys in the Environment Configuration to be able to run the system. This is most important, please ensure you do this.**




## Using Custom-Nerd

Once you have opened the index.html, the homepage will look like this initially:

![Custom-Nerd Home page](customnerd-website/assets/HomePage.png)

### Running Queries

To run a query:
1. Type your question in the search box
2. You can search using:
   - PMID/PubMed identifiers (e.g., "PMID:12345678")
   - Or upload your own PDF research papers for analysis
3. Click the search button or press Enter
4. Wait for the system to process your query and display results

### Configuring Custom-Nerd

To customize the application:

1. Click on the "Configuration" button at the top right of the home page
2. You will see two configuration tabs:

#### Frontend Configuration
![Frontend Configuration](customnerd-website/assets/Config1.png)

This tab allows you to configure frontend parameters such as:
- **Site Name**: Change the name of your application
- **Site Icon**: Set a custom emoji icon (e.g., "🥗")
- **Site Tagline**: Modify the tagline that appears on the homepage
- **Disclaimer**: Edit the disclaimer text shown to users
- **Question Placeholder**: Change the placeholder text in the search box
- **Styling**:
  - Background color (e.g., "#faf7e8")
  - Font family (e.g., "'Roboto', sans-serif")
  - Submit button color (e.g., "#007bff")

#### Backend Configuration
![Backend Configuration](customnerd-website/assets/Config2.png)


This tab allows you to configure backend parameters such as:
- **DETERMINE_QUESTION_VALIDITY_PROMPT**: Configure prompt for validating questions
- **GENERAL_QUERY_PROMPT**: Set prompt for general query processing
- **QUERY_CONTENTION_PROMPT**: Customize handling of contentious queries
- **RELEVANCE_CLASSIFIER_PROMPT**: Adjust relevance classification parameters
- **ARTICLE_TYPE_PROMPT**: Modify article type classification prompt
- **ABSTRACT_EXTRACTION_PROMPT**: Configure abstract extraction process
- **REVIEW_SUMMARY_PROMPT**: Set prompt for summarizing review articles
- **STUDY_SUMMARY_PROMPT**: Customize study summary generation
- **RELEVANT_SECTIONS_PROMPT**: Adjust prompt for identifying relevant sections
- **FINAL_RESPONSE_PROMPT**: Configure final response generation template
- **DISCLAIMER_TEXT**: Edit the disclaimer text for responses
- **disclaimer**: Modify the general disclaimer message

#### Environment Configuration
![Environment Configuration](customnerd-website/assets/Config3.png)

This tab allows you to update all your API keys and environment variables:
- **NCBI_API_KEY**: Update your NCBI API key here. [Get API Key](https://support.nlm.nih.gov/kbArticle/?pn=KA-05317)
- **OPENAI_API_KEY**: Update your OpenAI API key here. [Get API Key](https://openai.com/index/openai-api/)
- **ELSEVIER_API_KEY**: Update your Elsevier API key here. [Get API Key](https://dev.elsevier.com/apikey/manage)
- **SPRINGER_API_KEY**: Update your Springer API key here. [Get API Key](https://dev.springernature.com/docs/quick-start/api-access/)
- **WILEY_API_KEY**: Update your Wiley API key here. [Get API Key](https://onlinelibrary.wiley.com/library-info/resources/text-and-datamining)
- **ENTREZ_EMAIL**: Update your Entrez email here.
- **OXFORD_API_KEY**: Update your Oxford API key here.
- **OXFORD_APP_HEADER**: Update your Oxford app header here.

After making changes, click "Save" to apply your configurations or "Reset to Default" to revert to original settings.



After making changes, click "Save" to apply your configurations or "Reset to Default" to revert to original settings.


## Disclaimer

Custom-Nerd is an exploratory tool designed to assist research and learning in specific domains. While we strive to provide accurate information from academic sources, users should verify critical information and consult domain experts for professional advice.
