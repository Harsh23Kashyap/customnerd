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
## Step 1: Download the Custom-Nerd Folder

To get started, download the `customnerd` folder from the shared Drive location. Alternatively, you can obtain the latest version directly from GitHub. Simply click the **Code** button on the repository page and select **Download ZIP** to download the project files.


## Step 2: Open the Folder in an Editor

After downloading, open the folder in **Visual Studio Code (VS Code)** or any code editor of your choice. If you don’t have an editor, you can proceed without it.

## Step 3: Open Terminal

The downloaded code should be in your **Downloads** folder or any other location where you saved it.

1. Open your terminal.
2. Navigate to the folder location using:
   ```sh
   cd path/to/downloaded/location
   cd customnerd-main
   ```

## Step 4: Grant Execution Permissions

Run the following commands to ensure the necessary scripts have the right permissions:

```sh
chmod +x setup_and_run.sh
chmod +x run_uvicorn.sh
```

## Step 5: Install Dependencies

Execute the setup script:

```sh
./setup_and_run.sh
```
This step will take approximately 20-30 minutes to complete. Please be patient while all dependencies are being installed. The installation time may vary depending on your internet connection speed and system performance.

This will install all required dependencies.

### Handling Package Installation Errors

During installation, you may see an error message like:

```sh
⚠️ Some packages failed to install.
```

If this happens, follow these steps:

1. Look at your terminal output; it will list the packages that failed.
2. Navigate to the backend directory (if not already there):
   ```sh
   cd customnerd-backend
   ```
3. Activate your virtual environment:
   - On Windows:
     ```sh
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```sh
     source venv/bin/activate
     ```
4. Manually install the failed packages:
   ```sh
   pip install <package_name>
   ```
   *(Replace `<package_name>` with the missing dependencies listed in your terminal.)*
5. If a package fails to install after 1-2 attempts:
   - Skip that package and continue with the installation process
   - Try running the system without it - many packages are optional
   - If you encounter critical errors later, you can revisit installing that specific package

6. Once all missing packages are installed, restart the server:
   ```sh
   ./run_uvicorn.sh
   ```

## Step 6: Start the Backend Server

Run the following command to start the backend server:

```sh
./run_uvicorn.sh
```

Wait for the following message in the terminal:

```sh
INFO:     Application startup complete
```

This indicates that the backend is fully initialized and ready.

## Step 7: Open the Frontend

Once the backend is running, open the frontend in your browser:

```sh
customnerd-website/index.html
```

Test the frontend by entering a question. If it doesn't work initially:

1. Press **Ctrl+C** (or **Command+C on Mac**) in the terminal to stop the server.
2. Restart the backend with:
   ```sh
   ./run_uvicorn.sh
   ```

## Step 8: Update Environment Keys (REQUIRED)

⚠️ IMPORTANT: Your setup will not work until you complete this step!


## Step 9: If Setup Doesn't Work Initially

If you encounter issues after initial setup:

1. Double-check that all API keys are entered correctly in the Configuration panel
2. Ensure the backend server is running (you should see "Application startup complete")
3. Try stopping and restarting the backend server:
   ```sh
   # Press Ctrl+C (or Command+C on Mac) to stop the server
   ./run_uvicorn.sh  # Restart the server
   ```
4. Clear your browser cache and refresh the page
5. If issues persist, check the terminal for specific error messages and troubleshoot accordingly


Once the frontend is open:

1. Click on the **Configuration** button in the top-right corner.
2. Update your API keys in the **Environment Configuration** section.
3. Follow the steps provided on that page to enter your keys correctly.

The system cannot function without valid API keys - this step is mandatory before you can use any features.

## Troubleshooting Tip

There will be moments when you might get stuck due to errors. If that happens, copy the exact terminal error message and paste it into **ChatGPT or Gemini**. These AI tools can help you quickly troubleshoot and resolve issues.


## Configuring Custom-Nerd

### Frontend Configuration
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

### Backend Configuration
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

### Environment Configuration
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

## Disclaimer

Custom-Nerd is an exploratory tool designed to assist research and learning in specific domains. While we strive to provide accurate information from academic sources, users should verify critical information and consult domain experts for professional advice.
