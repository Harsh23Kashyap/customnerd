

// Wait for the DOM to fully load before applying changes
document.addEventListener("DOMContentLoaded", function () {
    console.log("Applying site settings from user_env.js...");

    // Set Page Title
    document.title = window.env.FRONTEND_FLOW.SITE_NAME;

    // Set Favicon (Emoji-based)
    let favicon = document.createElement("link");
    favicon.rel = "icon";
    favicon.href = `data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>${window.env.FRONTEND_FLOW.SITE_ICON}</text></svg>`;
    document.head.appendChild(favicon);

    // Set Logo
    let logoElement = document.getElementById("site-logo");
    if (logoElement) {
        logoElement.src = window.env.FRONTEND_FLOW.SITE_LOGO;
        logoElement.alt = `${window.env.FRONTEND_FLOW.SITE_NAME} Logo`;
    }

    // Set Tagline
    let taglineElement = document.getElementById("site-tagline");
    if (taglineElement) {
        taglineElement.textContent = window.env.FRONTEND_FLOW.SITE_TAGLINE;
    }

    // Set Disclaimer
    let disclaimerElement = document.querySelector(".disclaimer");
    if (disclaimerElement) {
        disclaimerElement.innerHTML = formatText(window.env.FRONTEND_FLOW.DISCLAIMER);
    }

    // Set Input Placeholder
    let questionInput = document.getElementById("question");
    if (questionInput) {
        questionInput.placeholder = window.env.FRONTEND_FLOW.QUESTION_PLACEHOLDER;
    }

    // Apply Global Styles
    document.body.style.backgroundColor = window.env.FRONTEND_FLOW.STYLES.BACKGROUND_COLOR;
    document.body.style.fontFamily = window.env.FRONTEND_FLOW.STYLES.FONT_FAMILY;
    // Apply background color to container
    let container = document.getElementById("container");
    if (container) {
        container.style.backgroundColor = window.env.FRONTEND_FLOW.STYLES.BACKGROUND_COLOR;
    }

    // Apply Button Styles
    let submitButton = document.getElementById("submit");
    if (submitButton) {
        submitButton.style.backgroundColor = window.env.FRONTEND_FLOW.STYLES.SUBMIT_BUTTON_BG;
    }

    // Load Example Questions
    // let exampleQuestionsContainer = document.getElementById("example-questions");
    // if (exampleQuestionsContainer) {
    //     exampleQuestionsContainer.innerHTML = "<h3>Example Questions:</h3>";
    //     window.env.EXAMPLE_QUESTIONS.forEach((question) => {
    //         let div = document.createElement("div");
    //         div.className = "example-question";
    //         div.textContent = question;
    //         div.style.backgroundColor = window.env.STYLES.EXAMPLE_QUESTION_BG;
    //         div.addEventListener("click", function () {
    //             questionInput.value = question;
    //             submitButton.click();
    //         });
    //         exampleQuestionsContainer.appendChild(div);
    //     });
    // }

    // Apply Styling to Similar Questions Section
    let similarQuestions = document.getElementById("similarQuestions");
    if (similarQuestions) {
        similarQuestions.style.backgroundColor = window.env.FRONTEND_FLOW.STYLES.SIMILAR_QUESTION_BG;
    }
});
