from helper_functions import *
from fastapi import FastAPI, BackgroundTasks, HTTPException, UploadFile, Query, Form, File
from fastapi.responses import StreamingResponse
from starlette.responses import JSONResponse

import asyncio
from sse_starlette.sse import EventSourceResponse
from concurrent.futures import ThreadPoolExecutor
import math
import uuid
import json
from urllib.parse import unquote

from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from helper_functions import * 

import heapq
import json
import json5  

import logging

#Sim search
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from collections import defaultdict
from openai_prompts import *

logging.basicConfig(level=logging.INFO)

update_queues = defaultdict(asyncio.Queue)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 🔥 Allows all origins (for local dev only)
    allow_credentials=True,
    allow_methods=["*"],  # ✅ Allows all HTTP methods
    allow_headers=["*"],  # ✅ Allows all headers
)


executor = ThreadPoolExecutor()

# Create a global event loop
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

def run_in_executor(func, *args):
    return loop.run_in_executor(executor, func, *args)

@app.get("/")
async def root():
    logging.info("Root route accessed")
    return "Hello! Go to /docs!'"

@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/check_valid/{question:str}")
async def check_valid(question:str):
   question_validity = determine_question_validity(question)
   if question_validity == 'False - Meal Plan/Recipe':
    final_output = ("I'm sorry, I cannot help you with this question. For any questions or advice around meal planning or recipes, please speak to a registered dietitian or registered dietitian nutritionist.\n"
                    "To find a local expert near you, use this website: https://www.eatright.org/find-a-nutrition-expert.")
    print(final_output)
   elif question_validity == 'False - Animal':
    final_output = ("I'm sorry, I cannot help you with this question. For any questions regarding an animal, please speak to a veterinarian.\n"
                   "To find a local expert near you, use this website: https://vetlocator.com/.")
   else:
    final_output = "good"
   return {"response" : final_output}

@app.get("/sse")
async def sse(session_id: str = Query(default=None)):
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")
    return EventSourceResponse(event_generator(session_id))

async def event_generator(session_id: str):
    queue = asyncio.Queue()
    update_queues[session_id] = queue
    try:
        while True:
            data = await queue.get()
            if isinstance(data, dict) and "final_output" in data:
                yield {"event": "message", "data": json.dumps(data)}
                break
            else:
                yield {"event": "message", "data": json.dumps({"update": data})}
    finally:
        del update_queues[session_id]

# Define the request model
class DetailedCombinedQueryRequest(BaseModel):
    user_query: str
    search_pubmed: bool
    search_pmid: bool
    pmids: Optional[str] = []
    search_pdf: bool

@app.post("/process_detailed_combined_query")
async def process_detailed_combined_query(
    background_tasks: BackgroundTasks,
    user_query: str = Form(...),  # Use Form for form fields
    search_pubmed: bool = Form(...),
    search_pmid: bool = Form(...),
    pmids: Optional[str] = Form(None),  # Optional, sent as a string (which we'll parse)
    search_pdf: bool = Form(...),
    files: List[UploadFile] = File(None)  # Handle files
):
    session_id = str(uuid.uuid4())
    print(f"Session ID: {session_id}")
    # Manually create the queue for this session ID
    update_queues[session_id] = asyncio.Queue()

    # Parse the PMIDs string back into a list if provided
    pmids_list = json.loads(pmids) if pmids else []

    # Process the uploaded files

    files = files if files else []
    files_info = []
    if search_pdf and files:
        for file in files:
            file_data = await file.read()
            file_metadata = {
                "filename": file.filename,
                "content_type": file.content_type,
                "content": file_data
            }
            files_info.append(file_metadata)

    # Add the processing task to background tasks
    background_tasks.add_task(
        process_detailed_combined_logic,
        user_query,
        search_pubmed,
        search_pmid,
        pmids_list,
        search_pdf,
        files_info,
        session_id
    )

    return JSONResponse({"session_id": session_id})

def process_detailed_combined_logic(user_query, search_pubmed, search_pmid, pmids, search_pdf, files_info: List[dict], session_id):
    loop.run_until_complete(send_update(session_id, "Creating a procedure..."))

    pmid_set = set()
    start_time = time.time()  # Start runtime tracking

    # Step 1: Collect PubMed Articles
    start_api = time.time()
    articles_from_pubmed = []
    articles_for_pmids = []
    if search_pubmed:
        print("Searching PubMed...")
        loop.run_until_complete(send_update(session_id, "Generating Search Queries..."))
        _, _, query_list = query_generation(user_query)
        print("Generated PubMed queries:", query_list)
        loop.run_until_complete(send_update(session_id, "5 search queries generated. Collecting articles from PubMed..."))

        articles_from_pubmed = collect_articles(query_list)  
        if search_pmid and pmids:
            articles_from_pubmed = [item for item in articles_from_pubmed if item['MedlineCitation']['PMID'] not in pmids]
        pmid_set.update(article['MedlineCitation']['PMID'] for article in articles_from_pubmed)
        print(f"Collected {len(articles_from_pubmed)} articles from PubMed.")
        loop.run_until_complete(send_update(session_id, f"Collected {len(articles_from_pubmed)} articles..."))

    end_api = time.time()

    # Step 2: Fetch Additional Articles via PMIDs
    if search_pmid and pmids:
        loop.run_until_complete(send_update(session_id, "Fetching articles by PMIDs..."))
        articles_for_pmids = fetch_articles_by_pmids(list(pmids))
        pmid_set.update(pmids)
        loop.run_until_complete(send_update(session_id, f"Fetched {len(articles_for_pmids)} articles by PMIDs..."))

    # Step 3: Process PDFs (if enabled)
    pdf_articles = []
    if search_pdf:
        pdf_articles = process_pdf_articles_parallel(files_info, session_id)
    print("PDF Articles Processed:", pdf_articles)

    # Step 4: Relevance Classification
    start_relevance_time = time.time()
    print("Classifying relevance of articles...")
    relevant_articles, irrelevant_articles = concurrent_relevance_classification(articles_from_pubmed, user_query)
    end_relevance_time = time.time()
    print(f"Classified {len(relevant_articles)} relevant, {len(irrelevant_articles)} irrelevant articles.")
    
    if search_pmid and pmids:
        relevant_articles.extend(articles_for_pmids)

    if len(relevant_articles)>0:
        loop.run_until_complete(send_update(session_id, f"Classified {len(relevant_articles)} relevant articles. Checking against article database."))
    else:
        loop.run_until_complete(send_update(session_id, f"Classified relevant articles. Checking against article database."))

    # Step 5: Process Relevant Articles
    start_processing_time = time.time()
    print("Processing relevant articles concurrently...")
    relevant_article_summaries = concurrent_article_processing(relevant_articles)
    end_processing_time = time.time()
    print(f"Processed {len(relevant_article_summaries)} articles.")

    if search_pdf and pdf_articles:
        relevant_article_summaries.extend(pdf_articles)

    # Step 6: Generate Final Response
    all_relevant_articles = relevant_articles
    print(f"Synthesizing final response for {len(all_relevant_articles)} articles...")
    loop.run_until_complete(send_update(session_id, f"Synthesizing final response..."))
    all_relevant_articles = trim_relevant_articles_by_token_limit(all_relevant_articles, user_query)
    final_output = generate_final_response(all_relevant_articles, user_query)
    loop.run_until_complete(send_update(session_id, "Generated final response..."))

    # Step 7: Extract Citations
    print("Extracting citations from final output...")
    try:    
        main_output, citations = split_end_output(final_output)
        citations = [citation for citation in citations if citation.strip() and not citation.strip() == "**"]
        print("Extracted citations:", citations)
    except Exception as e:
        print(f"Error during split_end_output: {str(e)}")
        main_output, citations = final_output, []

    # Step 8: Match Citations with Articles
    try:
        print("Matching citations with articles...")
        updated_citations = match_citations_with_articles(citations, all_relevant_articles)
        print("Updated Citations:", updated_citations)
    except Exception as e:
        print(f"Error during match_citations_with_articles: {str(e)}")
        updated_citations = citations

    # Step 9: Validate Citations Output
    try:
        return_obj = {
            "end_output": final_output,
            "relevant_articles": replace_invalid_values(all_relevant_articles),
            "citations_obj": replace_invalid_values(updated_citations),
            "citations": replace_invalid_values(citations),
        }
    except Exception as e:
        print(f"Error in return_obj creation: {str(e)}")
        return_obj = {
            "end_output": final_output,
            "relevant_articles": replace_invalid_values(all_relevant_articles),
            "citations_obj": ["Not Found"],
            "citations": ["Not Found"]
        }

    loop.run_until_complete(send_update(session_id, return_obj))
    return return_obj

# def process_detailed_combined_logic(user_query, search_pubmed, search_pmid, pmids, search_pdf, files_info: List[dict], session_id):
    
#     # loop.run_until_complete(send_update(session_id, return_sample_obj))

#     # return return_sample_obj

#     loop.run_until_complete(send_update(session_id, "Creating a procedure..."))

#     pmid_set = set()
#     start_time = time.time()  # Initialize total runtime

#     start_api = time.time()
#     articles_from_pubmed = []
#     articles_for_pmids = []
#     if search_pubmed:
#         print("Searching PubMed...")
#         loop.run_until_complete(send_update(session_id, "Searching PubMed..."))
#         general_query, query_contention, query_list = query_generation(user_query)
#         print("Generated search strings for PubMed:", query_list)

#         articles_from_pubmed = collect_articles(query_list)     
#         articles_from_pubmed = articles_from_pubmed[:6]   
#         if search_pmid and pmids:
#             articles_from_pubmed = [
#                 item for item in articles_from_pubmed
#                 if item['MedlineCitation']['PMID'] not in pmids
#             ]
#         pmid_set.update(article['MedlineCitation']['PMID'] for article in articles_from_pubmed)
#         print(f"Collected {len(articles_from_pubmed)} articles from PubMed.")
#         loop.run_until_complete(send_update(session_id, f"Collected {len(articles_from_pubmed)} articles from PubMed..."))
#     end_api = time.time()

#     # Add provided PMIDs to the set
#     if search_pmid and pmids:
#         loop.run_until_complete(send_update(session_id, "Fetching articles by PMIDs..."))
#         print("Number of PMIDs before update:", len(pmid_set))
#         print("PMID Articles: ", pmids)
#         articles_for_pmids = fetch_articles_by_pmids(list(pmids))
#         pmid_set.update(pmids)
#         print("Number of PMIDs after update:", len(pmid_set))
#         loop.run_until_complete(send_update(session_id, f"Fetched {len(articles_for_pmids)} articles by PMIDs..."))

#     # Process PDF articles if applicable
#     pdf_articles = []
#     if search_pdf:
#         pdf_articles = process_pdf_articles_parallel(files_info, session_id)

#     print("PDF Article:", pdf_articles)

#     # Relevance classification
#     start_relevance_time = time.time()
#     print("Classifying relevance of articles...")
#     relevant_articles, irrelevant_articles = concurrent_relevance_classification(articles_from_pubmed, user_query)
#     end_relevance_time = time.time()
#     print(f"Classified {len(relevant_articles)} relevant and {len(irrelevant_articles)} irrelevant articles.")
    
#     # Add user's given PMID as well
#     if search_pmid and pmids:
#         relevant_articles.extend(articles_for_pmids)
        
#     if len(relevant_articles)>0:
#         loop.run_until_complete(send_update(session_id, f"Classified {len(relevant_articles)} relevant articles..."))
#     else:
#         loop.run_until_complete(send_update(session_id, f"Classified relevant articles..."))

#     # Process articles concurrently
#     start_processing_time = time.time()
#     print("Processing articles concurrently...")
#     relevant_article_summaries = concurrent_article_processing(relevant_articles)
#     end_processing_time = time.time()
#     print(f"Processed {len(relevant_article_summaries)} articles.")
#     if len(relevant_article_summaries)>0:
#         loop.run_until_complete(send_update(session_id, f"Processed {len(relevant_article_summaries)} articles..."))
#     else:
#         loop.run_until_complete(send_update(session_id, f"Processed articles..."))
    
#     if search_pdf and pdf_articles:
#         relevant_article_summaries.extend(pdf_articles)
#     # Generate final response
#     all_relevant_articles = relevant_articles
#     print(f"Synthesizing final response for {len(all_relevant_articles)} articles...")
    
#     if len(all_relevant_articles)>0:
#         loop.run_until_complete(send_update(session_id, f"Synthesizing final response for {len(all_relevant_articles)} articles..."))
#     else:
#         loop.run_until_complete(send_update(session_id, f"Synthesizing final response for articles..."))
#     final_output = generate_final_response(all_relevant_articles, user_query)
#     loop.run_until_complete(send_update(session_id, "Generated final response..."))

#     # Print detailed output information
#     print('-' * 200)
#     print(final_output)
#     print('-' * 20)
#     print('User Question: ', user_query)

#     # Calculate and print individual durations for sections
#     poc_duration = end_relevance_time - start_relevance_time
#     api_duration = end_api - start_api
#     relevance_classifier_duration = end_relevance_time - start_relevance_time
#     article_processing_duration = end_processing_time - start_processing_time

#     print('[Section 1] PubMed API Call: ', api_duration)
#     print('[Section 2] Relevance Classification: ', relevance_classifier_duration)
#     print('[Section 3] Reliability Analysis: ', article_processing_duration)


#     return_obj = {
#         "end_output": final_output,
#         "relevant_articles": replace_invalid_values(all_relevant_articles)
#     }
#     print(return_obj["end_output"])
#     print("HEre")
    
#     try:
#         main_output, citations = split_end_output(return_obj["end_output"])
#     except Exception as e:
#         print(f"Error during split_end_output: {str(e)}")
#         main_output, citations = return_obj["end_output"], citations

#     try:
#         relevant_articles = return_obj.get("relevant_articles", [])
#     except Exception as e:
#         print(f"Error retrieving relevant_articles: {str(e)}")
#         relevant_articles = relevant_articles

#     try:
#         updated_citations = match_citations_with_articles(citations, all_relevant_articles)
#     except Exception as e:
#         print(f"Error during match_citations_with_articles: {str(e)}")
#         updated_citations = citations

#     return_obj["end_output"] = final_output

#     try:
#         return_obj["citations_obj"] = replace_invalid_values(updated_citations)
#         if not return_obj["citations_obj"]:  # Check if empty
#             return_obj["citations_obj"] = ["Not Found"]
#     except Exception as e:
#         print(f"Error processing citations_obj: {str(e)}")
#         return_obj["citations_obj"] = ["Not Found"]

#     try:
#         return_obj["citations"] = replace_invalid_values(citations)
#         if not return_obj["citations"]:  # Check if empty
#             return_obj["citations"] = ["Not Found"]
#     except Exception as e:
#         print(f"Error processing citations: {str(e)}")
#         return_obj["citations"] = ["Not Found"]


#     # Send the final update
#     loop.run_until_complete(send_update(session_id, return_obj))

#     return return_obj


def process_pdf_articles_parallel(files_info, session_id, max_threads=5):
    """
    Process multiple PDF articles in parallel with dynamic thread allocation.

    Args:
        files_info (List[dict]): List of files with metadata and content.
        session_id (str): Session ID for updates.
        max_threads (int): Maximum number of threads to use (default is 5).

    Returns:
        List[dict]: List of all formatted articles extracted from PDFs.
    """
    # Update the session to indicate the start of parallel processing
    loop.run_until_complete(send_update(session_id, "Processing PDF articles..."))

    pdf_articles = []

    # Determine the number of threads to use
    num_threads = min(len(files_info), max_threads)

    with ThreadPoolExecutor(max_workers=max(num_threads,1)) as executor:
        # Submit all PDF processing tasks to the executor
        futures = {
            executor.submit(process_pdf_article, file_info, idx + 1): file_info['filename']
            for idx, file_info in enumerate(files_info)
        }

        # As each task completes, collect the result
        for future in as_completed(futures):
            filename = futures[future]
            try:
                result = future.result()
                if result:
                    pdf_articles.append(result)
                    print(f"Successfully processed {filename}.")
                else:
                    print(f"No data returned for {filename}.")
            except Exception as e:
                print(f"Error processing file {filename}: {str(e)}")

    # Update the session to indicate completion of parallel processing
    loop.run_until_complete(send_update(session_id, f"Processed {len(pdf_articles)} PDF article(s)..."))
    print("PDF Articles:", pdf_articles)
    return pdf_articles

@app.get("/fetch_frontend_config")
async def fetch_frontend_config():
    try:
        # Read the user_env.js file
        with open('../customnerd-website/user_env.js', 'r', encoding='utf-8') as file:
            content = file.read()

        # Extract the window.env object content
        start_idx = content.find('{')
        end_idx = content.rfind('}') + 1

        if start_idx == -1 or end_idx == 0:
            raise ValueError("Could not find valid JSON object in config file")

        config_str = content[start_idx:end_idx]

        config = json5.loads(config_str)
        print(config)
        return config

    except Exception as e:
        logging.error(f"Error fetching frontend config: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not fetch frontend configuration")

@app.post("/update_frontend_config")
async def update_frontend_config(config: dict):
    try:
        # Read the current user_env.js file
        with open('../customnerd-website/user_env.js', 'r', encoding='utf-8') as file:
            content = file.read()

        # Format the new config as a JavaScript object
        config_str = json.dumps(config, indent=4, ensure_ascii=False)

        
        new_content = f"window.env = {config_str};"

        # Write the updated content back to the file
        with open('../customnerd-website/user_env.js', 'w', encoding='utf-8') as file:
            file.write(new_content)

        print(f"Configuration updated successfully: {config}")
        return {"status": "success", "message": "Configuration updated successfully"}

    except Exception as e:
        logging.error(f"Error updating config: {str(e)}")
        print(f"Error updating config: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Could not update configuration: {str(e)}")

@app.get("/fetch_env_config")
async def fetch_env_config():
    try:
        # Read the variables.env file
        with open('variables.env', 'r', encoding='utf-8') as file:
            content = file.readlines()

        # Parse the content into a dictionary
        config = {}
        for line in content:
            if line.strip() and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                config[key] = value.strip().strip('"')

        return config

    except Exception as e:
        logging.error(f"Error fetching env config: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not fetch env configuration")


@app.post("/update_env_config")
async def update_env_config(config: dict):
    try:
        # Read the current variables.env file
        with open('variables.env', 'r', encoding='utf-8') as file:
            content = file.readlines()

        # Create a dictionary from the current content
        current_config = {}
        for line in content:
            if line.strip() and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                current_config[key] = value.strip('"')

        # Trim all the keys of white space in the input config
        current_config = {key.strip(): value for key, value in config.items()}
        # Update the dictionary with new values from the input config
        for key, value in config.items():
            trimmed_key = key.strip()
            if trimmed_key in current_config:
                current_config[trimmed_key] = value.strip()

        # Write the updated content back to the variables.env file
        with open('variables.env', 'w', encoding='utf-8') as file:
            for key, value in current_config.items():
                file.write(f'{key}="{value}"\n')
                print(f'{key}="{value}"')
        return {"status": "success", "message": "Environment configuration updated successfully"}

    except Exception as e:
        logging.error(f"Error updating environment config: {str(e)}")
        print(f"Error updating environment config: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Could not update environment configuration: {str(e)}")

@app.get("/fetch_backend_config")
async def fetch_backend_config():
    try:
        # Import prompts from openai_prompts.py
        from openai_prompts import (
            DETERMINE_QUESTION_VALIDITY_PROMPT,
            GENERAL_QUERY_PROMPT,
            QUERY_CONTENTION_PROMPT,
            RELEVANCE_CLASSIFIER_PROMPT,
            ARTICLE_TYPE_PROMPT,
            ABSTRACT_EXTRACTION_PROMPT,
            REVIEW_SUMMARY_PROMPT,
            STUDY_SUMMARY_PROMPT,
            RELEVANT_SECTIONS_PROMPT,
            FINAL_RESPONSE_PROMPT,
            DISCLAIMER_TEXT,
            disclaimer
        )
        
        # Create a JSON object with all the prompts
        config = {
            "DETERMINE_QUESTION_VALIDITY_PROMPT": DETERMINE_QUESTION_VALIDITY_PROMPT,
            "GENERAL_QUERY_PROMPT": GENERAL_QUERY_PROMPT,
            "QUERY_CONTENTION_PROMPT": QUERY_CONTENTION_PROMPT,
            "RELEVANCE_CLASSIFIER_PROMPT": RELEVANCE_CLASSIFIER_PROMPT,
            "ARTICLE_TYPE_PROMPT": ARTICLE_TYPE_PROMPT,
            "ABSTRACT_EXTRACTION_PROMPT": ABSTRACT_EXTRACTION_PROMPT,
            "REVIEW_SUMMARY_PROMPT": REVIEW_SUMMARY_PROMPT,
            "STUDY_SUMMARY_PROMPT": STUDY_SUMMARY_PROMPT,
            "RELEVANT_SECTIONS_PROMPT": RELEVANT_SECTIONS_PROMPT,
            "FINAL_RESPONSE_PROMPT": FINAL_RESPONSE_PROMPT,
            "DISCLAIMER_TEXT": DISCLAIMER_TEXT,
            "disclaimer": disclaimer
        }
        
        return config

    except Exception as e:
        logging.error(f"Error fetching backend config: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not fetch backend configuration")

@app.post("/update_backend_config")
async def update_backend_config(config_data: dict):
    try:
        # Import the module to modify
        import openai_prompts
        
        # Update each prompt in the module
        for key, value in config_data.items():
            if hasattr(openai_prompts, key):
                setattr(openai_prompts, key, value)
        
        # Write the updated prompts back to the file
        with open("openai_prompts.py", "w") as f:
            for key, value in config_data.items():
                if isinstance(value, str):
                    # Format string values with proper escaping and triple quotes
                    f.write(f"{key} = '''{value}'''\n\n")
        
        print(f"Backend configuration updated successfully")
        return {"status": "success", "message": "Backend configuration updated successfully"}

    except Exception as e:
        logging.error(f"Error updating backend config: {str(e)}")
        print(f"Error updating backend config: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Could not update backend configuration: {str(e)}")
    
async def send_update(session_id, data):
    if session_id in update_queues:
        print("Sending update ",data," to session_id:", session_id)
        await update_queues[session_id].put(data)

def calculate_similarity(sentences, source_sentence):
    # Combine source sentence with the list of sentences
    all_sentences = sentences + [source_sentence]
    
    # Create the TF-IDF vectorizer and transform the sentences
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(all_sentences)
    
    # Calculate the cosine similarity between the source sentence and all other sentences
    cosine_similarities = cosine_similarity(tfidf_matrix[-1:], tfidf_matrix[:-1]).flatten()
    
    # Combine the similarity scores with the sentences
    similarity_scores = [(score, sentence) for score, sentence in zip(cosine_similarities, sentences)]
    
    return similarity_scores


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
   
   