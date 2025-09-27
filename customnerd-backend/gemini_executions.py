import os
import time
import logging
from typing import Any, Dict, Optional
from google import genai

# Initialize Gemini client with API key from environment
api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    print("Warning: GEMINI_API_KEY not found in environment variables")
    client = None
else:
    client = genai.Client()

MAX_RETRIES = 3            # network / rate-limit retries
BACKOFF_SECS = 2           # exponential back-off base

def reinitialize_gemini_client():
    """
    Reinitialize the Gemini client with the current environment variables.
    This is useful when the API key is updated through the web interface.
    """
    global client
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("Warning: GEMINI_API_KEY not found in environment variables")
        client = None
    else:
        client = genai.Client()
        print("Gemini client reinitialized successfully")

def _retryable_gemini_call(*, prompt, temperature=0.3) -> str:
    """
    Wrapper that retries transient Gemini errors.
    Always returns the raw `content` string; never raises upwards.
    """
    if not client:
        logging.error("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")
        return ""
    
    for attempt in range(MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text or ""
        except Exception as e:
            logging.warning(f"[Gemini attempt {attempt+1}/{MAX_RETRIES}] {e}")
            time.sleep(BACKOFF_SECS * (2 ** attempt))
    return ""  # give up but keep pipeline alive

def determine_question_validity_gemini(query, DETERMINE_QUESTION_VALIDITY_PROMPT):
    """
    Gemini implementation for determining question validity.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")
    
    prompt = f"{DETERMINE_QUESTION_VALIDITY_PROMPT}\n\nUser Question: {query}"
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text

def query_generation_gemini(query, GENERAL_QUERY_PROMPT, QUERY_CONTENTION_PROMPT, QUERY_CONTENTION_ENABLED):
    """
    Gemini implementation for query generation.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")

    #### GENERAL QUERY
    general_prompt = f"{GENERAL_QUERY_PROMPT}\n\nUser Question: {query}"
    
    general_query_response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=general_prompt
    )
    general_query = general_query_response.text
    
    if QUERY_CONTENTION_ENABLED:
        #### POINTS OF CONTENTION QUERIES
        contention_prompt = f"{QUERY_CONTENTION_PROMPT}\n\nUser Question: {query}"
        
        poc_response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contention_prompt
        )
        query_contention = poc_response.text
        return general_query, query_contention
    else:
        # Skip contention queries when disabled
        query_contention = "Query contention disabled"
        return general_query, query_contention

def get_article_type_gemini(abstract, ARTICLE_TYPE_PROMPT):
    """
    Gemini implementation for determining article type.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")
    
    prompt = f"{ARTICLE_TYPE_PROMPT}\n\nAbstract: {abstract}"
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    article_type = response.text.strip().lower()
    return article_type

def generate_content_from_pdf_gemini(pdf_text, content_type="abstract", publication_type="study", 
                                   ABSTRACT_EXTRACTION_PROMPT=None, REVIEW_SUMMARY_PROMPT=None, STUDY_SUMMARY_PROMPT=None):
    """
    Gemini implementation for generating content from PDF.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")
    
    # Select the appropriate prompt
    if content_type == "abstract":
        prompt = ABSTRACT_EXTRACTION_PROMPT
    elif content_type == "summary":
        if publication_type == "review":
            prompt = REVIEW_SUMMARY_PROMPT
        else:
            prompt = STUDY_SUMMARY_PROMPT
    else:
        raise ValueError("Invalid content_type. Choose 'abstract' or 'summary'.")

    full_prompt = f"{prompt}\n\nPaper: {pdf_text}"
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=full_prompt
    )
    return response.text.strip()

def section_match_gemini(list_of_strings, RELEVANT_SECTIONS_PROMPT):
    """
    Gemini implementation for section matching.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")
    
    list_of_strings_str = ', '.join(list_of_strings)
    prompt = f"{RELEVANT_SECTIONS_PROMPT}\n\nSections: {list_of_strings_str}"

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    relevant_sections = response.text
    return relevant_sections

def generate_final_response_gemini(all_relevant_articles, query, FINAL_RESPONSE_PROMPT, DISCLAIMER_TEXT):
    """
    Gemini implementation for generating final response.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")

    # Human prompt for Gemini
    human_prompt_response = f"""
    Evidence and Claims: {all_relevant_articles}
    User Question: {query}
    """
    
    full_prompt = f"{FINAL_RESPONSE_PROMPT}\n\n{human_prompt_response}"
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=full_prompt
    )
    output = response.text
    final_output = f"{output}\n\n{DISCLAIMER_TEXT}"
    
    return final_output

def generate_code_from_content_gemini(article_content, type, system_prompt_function_generator_list_search, system_prompt_function_generator_id_search):
    """
    Gemini implementation for generating code from content.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")
    
    try:
        # Select the appropriate system prompt based on type
        if type == "list_search":
            system_prompt = system_prompt_function_generator_list_search
        elif type == "id_search":
            system_prompt = system_prompt_function_generator_id_search
        else:
            # Default to list_search for unknown types
            system_prompt = system_prompt_function_generator_list_search
        
        prompt = f"{system_prompt}\n\nCode/: {article_content}"
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"Error generating summary: {e}")
        return None

def generate_prompt_from_content_gemini(article_content, prompt_type, system_prompts):
    """
    Gemini implementation for generating prompt from content.
    """
    if not client:
        raise ValueError("Gemini client not initialized. Please check your GEMINI_API_KEY in the environment variables.")
    
    try:
        # Select the appropriate prompt and example based on type
        if prompt_type == "abstract":
            system_prompt = system_prompts.get("ABSTRACT_EXTRACTION_PROMPT")
            example_prompt = system_prompts.get("ABSTRACT_EXTRACTION_PROMPT_SAMPLE")
        elif prompt_type == "study_summary":
            system_prompt = system_prompts.get("STUDY_SUMMARY_PROMPT")
            example_prompt = system_prompts.get("STUDY_SUMMARY_PROMPT_SAMPLE")
        elif prompt_type == "review_summary":
            system_prompt = system_prompts.get("REVIEW_SUMMARY_PROMPT")
            example_prompt = system_prompts.get("REVIEW_SUMMARY_PROMPT_SAMPLE")
        elif prompt_type == "relevance":
            system_prompt = system_prompts.get("RELEVANCE_CLASSIFIER_PROMPT")
            example_prompt = system_prompts.get("RELEVANCE_CLASSIFIER_PROMPT_SAMPLE")
        elif prompt_type == "article_type":
            system_prompt = system_prompts.get("ARTICLE_TYPE_PROMPT")
            example_prompt = system_prompts.get("ARTICLE_TYPE_PROMPT_SAMPLE")
        elif prompt_type == "final_response":
            system_prompt = system_prompts.get("FINAL_RESPONSE_PROMPT")
            example_prompt = system_prompts.get("FINAL_RESPONSE_PROMPT_SAMPLE")
        elif prompt_type == "relevant_sections":
            system_prompt = system_prompts.get("RELEVANT_SECTIONS_PROMPT")
            example_prompt = system_prompts.get("RELEVANT_SECTIONS_PROMPT_SAMPLE")
        elif prompt_type == "question_validity":
            system_prompt = system_prompts.get("DETERMINE_QUESTION_VALIDITY_PROMPT")
            example_prompt = system_prompts.get("DETERMINE_QUESTION_VALIDITY_PROMPT_SAMPLE")
        elif prompt_type == "general_query":
            system_prompt = system_prompts.get("GENERAL_QUERY_PROMPT")
            example_prompt = system_prompts.get("GENERAL_QUERY_PROMPT_SAMPLE")
        elif prompt_type == "query_contention":
            system_prompt = system_prompts.get("QUERY_CONTENTION_PROMPT")
            example_prompt = system_prompts.get("QUERY_CONTENTION_PROMPT_SAMPLE")
        else:
            raise ValueError(f"Invalid prompt type: {prompt_type}")

        # Augment the system prompt with the expert/master prompt generator instruction and a sample example
        expert_instruction = (
            "\n\nInstruction: You are to generate a prompt as an expert in the same domain as the example provided below. "
            "You are ChatGPT acting as a *prompt-engineer*. Your sole task is to **generate** a detailed classification prompt, based on (a) the EXAMPLE PROMPT provided below and (b) the DOMAIN ARTICLE supplied by the user. "
            "You are to generate a prompt as an expert in the same domain as the example provided below. "
            "You need to be as detailed as possible in your prompt. and before starting explain the domain in a few sentences."
            "Carefully study the example to determine the specific domain it represents. "
            "Return the complete detailed prompt in the same format as the example. "
            "You must act as an expert in this exact domain—do not attempt to create a prompt for any other domain, and do not generalize or extrapolate to new areas. "
            "Your expertise and the prompt you generate should be strictly limited to the domain demonstrated in the example. "
            "Analyze the example for its structure, style, and level of detail, and use these as a guide for your own prompt. "
            "However, do not copy the content of the example; instead, create an original prompt that demonstrates deep understanding and mastery of the same domain. "
            "Your prompt should be actionable, unambiguous, comprehensive, and tailored to the needs and context relevant to the example's domain. "
            "If the user's input is unclear or incomplete, make reasonable, domain-appropriate assumptions and clearly note them in your prompt. "
            "Explicitly avoid exploring or referencing any other domains, even if the user requests it. "
            "Before finalizing, review your generated prompt to ensure it is effective, clear, and ready for use by a true expert in the same domain as the example."
            "\n\nExample Prompt for the domain Diet and Health is below:\n"
            f"{example_prompt}\n"
            "Now you are to generate a prompt for the domain given by user in the user's question based on the example prompt above. "
            "Do not return a simple true/false or yes/no answer. Instead, provide a detailed, structured prompt as shown in the example."
        )
        system_prompt = expert_instruction + system_prompt
        article_content = """
        <ARTICLE>
            You are an expert in identifying questions that require in-depth, research-based answers…
        </ARTICLE>
        """
        print("System Prompt:", system_prompt)  
        
        full_prompt = f"{system_prompt}\n\nContent: {article_content}"
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt
        )
        if not response.text:
            raise ValueError("Empty response from Gemini API")
            
        return response.text
    except Exception as e:
        print(f"Error generating prompt: {e}")
        raise  # Re-raise the exception to be handled by the endpoint
