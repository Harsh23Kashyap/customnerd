window.env = {
    "FRONTEND_FLOW": {
        "SITE_NAME": "Custom Nerds",
        "SITE_LOGO": "assets/customnerd_logo.png",
        "SITE_ICON": "🥗",
        "SITE_TAGLINE": "We answer your diet and nutrition questions based on the strongest scientific evidence",
        "DISCLAIMER": "Everything on thi<b>s website is for educational purposes onl</b>y. It is not intended to be a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.",
        "QUESTION_PLACEHOLDER": "Enter your diet-related question here....",
        "STYLES": {
            "BACKGROUND_COLOR": "#faf7e8",
            "FONT_FAMILY": "'Roboto', sans-serif",
            "SUBMIT_BUTTON_BG": "#007bff"
        },
        "API_URL": "http://127.0.0.1:8000"
    },
    "USER_FLOW": {
        "searchStrategies": [
            {
                "id": "upload-articles",
                "label": "Include articles from your computer",
                "tooltip": "Only accepts PDF file formats.",
                "type": "file-upload",
                "visible": true,
                "defaultChecked": false
            },
            {
                "id": "insert-pmids",
                "label": "Include particular PubMed Identifiers (PMIDs)",
                "tooltip": "Enter PMIDs separated by semicolons",
                "type": "text-input",
                "visible": true,
                "defaultChecked": false
            },
            {
                "id": "search-pubmed",
                "label": "Search using PubMed and other Articles",
                "tooltip": "Automatically search PubMed for relevant articles",
                "type": "checkbox",
                "visible": true,
                "defaultChecked": true
            }
        ],
        "reference_section": {
            "visible": true
        }
    }
};