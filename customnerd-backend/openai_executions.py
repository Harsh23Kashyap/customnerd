from openai import OpenAI, RateLimitError, APITimeoutError, APIConnectionError, OpenAIError
import os
import time
import logging
from typing import Any, Dict, Optional

# Initialize OpenAI client with API key from environment
api_key = os.getenv('OPENAI_API_KEY')
if not api_key:
    print("Warning: OPENAI_API_KEY not found in environment variables")
    client = None
else:
    client = OpenAI(api_key=api_key)

MAX_RETRIES = 3            # network / rate-limit retries
BACKOFF_SECS = 2           # exponential back-off base

def reinitialize_openai_client():
    """
    Reinitialize the OpenAI client with the current environment variables.
    This is useful when the API key is updated through the web interface.
    """
    global client
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Warning: OPENAI_API_KEY not found in environment variables")
        client = None
    else:
        client = OpenAI(api_key=api_key)
        print("OpenAI client reinitialized successfully")

def _retryable_openai_call(*, messages, temperature=0.3, top_p=1.0,
                           response_format: Optional[Dict[str, str]] = None) -> str:
    """
    Wrapper that retries transient OpenAI errors (RateLimitError, APIError, Timeout).
    Always returns the raw `content` string; never raises upwards.
    """
    if not client:
        logging.error("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")
        return ""
    
    for attempt in range(MAX_RETRIES):
        try:
            resp = client.chat.completions.create(
                model="gpt-4-turbo",
                messages=messages,
                temperature=temperature,
                top_p=top_p,
                response_format=response_format,
            )
            return resp.choices[0].message.content or ""
        except (RateLimitError, APITimeoutError, APIConnectionError) as e:
            logging.warning(f"[OpenAI attempt {attempt+1}/{MAX_RETRIES}] {e}")
            time.sleep(BACKOFF_SECS * (2 ** attempt))
        except Exception as e:
            logging.exception(f"[OpenAI fatal] {e}")
            break
    return ""  # give up but keep pipeline alive

def determine_question_validity_openai(query, DETERMINE_QUESTION_VALIDITY_PROMPT):
    """
    OpenAI implementation for determining question validity.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")
    
    valid_question_response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": DETERMINE_QUESTION_VALIDITY_PROMPT},
            {"role": "user", "content": query},
        ],
        temperature=0.2,
        top_p=1,
    )

    return valid_question_response.choices[0].message.content

def query_generation_openai(query, GENERAL_QUERY_PROMPT, QUERY_CONTENTION_PROMPT, QUERY_CONTENTION_ENABLED):
    """
    OpenAI implementation for query generation.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")

    #### GENERAL QUERY
    general_query_response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": GENERAL_QUERY_PROMPT},
            {"role": "user", "content": query},
        ],
        temperature=0.7,
        top_p=1,
    )

    general_query = general_query_response.choices[0].message.content
    
    if QUERY_CONTENTION_ENABLED:
        #### POINTS OF CONTENTION QUERIES
        poc_response = client.chat.completions.create(
            model="gpt-4-turbo",
            messages=[
                {"role": "system", "content": QUERY_CONTENTION_PROMPT},
                {"role": "user", "content": query},
            ],
            temperature=0.6,
            top_p=1,
        )

        query_contention = poc_response.choices[0].message.content
        return general_query, query_contention
    else:
        # Skip contention queries when disabled
        query_contention = "Query contention disabled"
        return general_query, query_contention

def get_article_type_openai(abstract, ARTICLE_TYPE_PROMPT):
    """
    OpenAI implementation for determining article type.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")
    
    article_type_response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": ARTICLE_TYPE_PROMPT},
            {"role": "user", "content": f"Abstract: {abstract}"}
        ],
        temperature=0.1,
        top_p=1
    )

    article_type = article_type_response.choices[0].message.content.strip().lower()
    return article_type

def generate_content_from_pdf_openai(pdf_text, content_type="abstract", publication_type="study", 
                                   ABSTRACT_EXTRACTION_PROMPT=None, REVIEW_SUMMARY_PROMPT=None, STUDY_SUMMARY_PROMPT=None):
    """
    OpenAI implementation for generating content from PDF.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")
    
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

    # Make OpenAI API call
    response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": f"Paper: {pdf_text}"}
        ],
        temperature=0.6,
        top_p=1
    )

    return response.choices[0].message.content.strip()

def section_match_openai(list_of_strings, RELEVANT_SECTIONS_PROMPT):
    """
    OpenAI implementation for section matching.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")
    
    list_of_strings_str = ', '.join(list_of_strings)

    relevant_sections_response = client.chat.completions.create(
        model="gpt-3.5-turbo-0125",
        messages=[
            {
                "role": "system",
                "content": RELEVANT_SECTIONS_PROMPT
            },
            {
                "role": "user",
                "content": list_of_strings_str
            }
        ],
        temperature=0.1,
        top_p=1
    )

    relevant_sections = relevant_sections_response.choices[0].message.content
    return relevant_sections

def generate_final_response_openai(all_relevant_articles, query, FINAL_RESPONSE_PROMPT, DISCLAIMER_TEXT):
    """
    OpenAI implementation for generating final response.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")

    # Human prompt for OpenAI
    human_prompt_response = f"""
    Evidence and Claims: {all_relevant_articles}
    User Question: {query}
    """

    # Generate response from OpenAI API
    output_response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": FINAL_RESPONSE_PROMPT},
            {"role": "user", "content": human_prompt_response}
        ],
        temperature=0.5,
        top_p=1
    )

    # Extract response content
    output = output_response.choices[0].message.content
    final_output = f"{output}\n\n{DISCLAIMER_TEXT}"
    
    return final_output

def generate_code_from_content_openai(article_content, type, system_prompt_function_generator_list_search, system_prompt_function_generator_id_search):
    """
    OpenAI implementation for generating code from content.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")
    
    try:
        # Select the appropriate system prompt based on type
        if type == "list_search":
            system_prompt = system_prompt_function_generator_list_search
        elif type == "id_search":
            system_prompt = system_prompt_function_generator_id_search
        else:
            # Default to list_search for unknown types
            system_prompt = system_prompt_function_generator_list_search
        
        response = client.chat.completions.create(
            model="gpt-4-turbo",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": f"Code/: {article_content}"
                }
            ],
            temperature=0.6,
            top_p=1
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating summary: {e}")
        return None

def generate_prompt_from_content_openai(article_content, prompt_type, system_prompts):
    """
    OpenAI implementation for generating prompt from content.
    """
    if not client:
        raise ValueError("OpenAI client not initialized. Please check your OPENAI_API_KEY in the environment variables.")
    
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
        # Make the OpenAI API call
        response = client.chat.completions.create(
            model="gpt-4-turbo",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": f"Content: {article_content}"
                }
            ],
            temperature=0.6,
            top_p=1
        )
        if not response.choices or not response.choices[0].message.content:
            raise ValueError("Empty response from OpenAI API")
            
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error generating prompt: {e}")
        raise  # Re-raise the exception to be handled by the endpoint
