window.env = {
    // General Website Config
    SITE_NAME: "Custom Nerd",
    SITE_LOGO: "assets/customnerd_logo.png",
    SITE_ICON: "🥗",  // Emoji-based favicon
    SITE_TAGLINE: "We answer your diet and nutrition questions based on the strongest scientific evidence",

    // Disclaimer with Markdown-like formatting
    DISCLAIMER: `
        <br><i>**Disclaimer:** Custom Nerd is an exploratory tool designed to enrich your conversations 
        with a registered dietitian or registered dietitian nutritionist, who can then review your profile before providing recommendations.
        Please be aware that the insights provided by Custom Nerd may not fully take into consideration all potential medication 
        interactions or pre-existing conditions.<br>
        ~Find a local expert near you|https://www.eatright.org/find-a-nutrition-expert~</i>
    `,

    // Input Placeholder
    QUESTION_PLACEHOLDER: "Enter your diet-related question here...",

    // Example Questions
    EXAMPLE_QUESTIONS: [
        "What diet is recommended for PCOS?",
        "What are the pros and cons of vitamin B12?",
        "Does adherence to the Mediterranean diet reduce asthma symptoms in children?"
    ],

    // Backend API URL (Adjust if needed)
    // API_URL: "https://api.dietnerd.com",
    API_URL: 'http://127.0.0.1:8000',

    // Styling Configurations (Optional Overrides)
    STYLES: {
        BACKGROUND_COLOR: "#faf7e8",  // Light blue background
        FONT_FAMILY: "'Open Sans', sans-serif",
        SUBMIT_BUTTON_BG: "#007bff",  // Blue button
        EXAMPLE_QUESTION_BG: "#faf7e8",  // Light green example questions
        SIMILAR_QUESTION_BG: "#faf7e8"  // Light green similar questions
    }
};
