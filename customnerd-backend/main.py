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

import logging

#Sim search
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from collections import defaultdict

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

disclaimer = """
DietNerd is an exploratory tool designed to enrich your conversations with a registered dietitian or registered dietitian nutritionist, who can then review your profile before providing recommendations.
Please be aware that the insights provided by DietNerd may not fully take into consideration all potential medication interactions or pre-existing conditions.
To find a local expert near you, use this website: https://www.eatright.org/find-a-nutrition-expert
"""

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
        loop.run_until_complete(send_update(session_id, "Searching PubMed..."))
        _, _, query_list = query_generation(user_query)
        print("Generated PubMed queries:", query_list)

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

    loop.run_until_complete(send_update(session_id, f"Classified {len(relevant_articles)} relevant articles..."))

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

    final_output = generate_final_response(all_relevant_articles, user_query)
    loop.run_until_complete(send_update(session_id, "Generated final response..."))

    # Step 7: Extract Citations
    print("Extracting citations from final output...")
    try:
        main_output, citations = split_end_output(final_output)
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

    # Debug Prints to Validate Output
    with open('test.json', 'w') as f:
        f.write(json.dumps(return_obj, indent=2))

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
   
   
 
return_sample_obj={
    "end_output": "The review of research articles on diabetes management, specifically focusing on the use of basal insulin therapy in individuals with type 2 diabetes mellitus (T2DM), provides valuable insights into the factors influencing the effectiveness of this treatment approach. The key findings from the selected study [5] are summarized below:\n\n* **Effectiveness of Basal Insulin Therapy**: The study identified baseline glycated hemoglobin A1c (HbA1c) as the strongest predictor for achieving the target HbA1c of <7.0% with the use of insulin glargine 100 U/mL (Gla-100). Lower baseline HbA1c levels were associated with a higher likelihood of reaching this target.\n\n* **Other Influencing Factors**: Besides baseline HbA1c, sex, body mass index (BMI), and post-prandial plasma glucose were also identified as predictors of achieving desired glycemic control. However, age and baseline C-peptide levels did not significantly predict the glycemic response to basal insulin therapy.\n\n* **Risks Associated with Basal Insulin Therapy**: The primary risk noted was hypoglycemia, particularly in those who responded well to the therapy and achieved lower HbA1c levels.\n\n* **Benefits of Basal Insulin Therapy**: Effective glycemic control was achieved in participants, especially those with lower initial HbA1c levels. This control is crucial for preventing long-term complications of diabetes, such as cardiovascular disease, neuropathy, and retinopathy.\n\n* **Research Quality and Funding**: The pooled analysis was based on data from 16 randomized, treat-to-target clinical trials, ensuring a high level of data consistency and reliability. However, it is important to note that the funding for the trials and data analysis was provided by Sanofi, the manufacturer of Gla-100, which could introduce a potential conflict of interest.\n\nIn conclusion, basal insulin therapy, particularly with insulin glargine 100 U/mL, is an effective option for achieving glycemic control in individuals with T2DM, especially when initiated at lower baseline HbA1c levels. Patients considering this therapy should be aware of the potential risk of hypoglycemia and discuss it with their healthcare provider to ensure it is appropriately managed.\n\nReferences:\n[5] Owens DR, Landgraf W, Frier BM, et al. Commencing insulin glargine 100 U/mL therapy in individuals with type 2 diabetes: Determinants of achievement of HbA1c goal less than 7.0. Diabetes Obes Metab. February 2019;21(2):321-329. doi:10.1111/dom.13607\n\nDietNerd is an exploratory tool designed to enrich your conversations with a registered dietitian or registered dietitian nutritionist, who can then review your profile before providing recommendations.\nPlease be aware that the insights provided by DietNerd may not fully take into consideration all potential medication interactions or pre-existing conditions.\nTo find a local expert near you, use this website: https://www.eatright.org/find-a-nutrition-expert\n",
    "relevant_articles": [
        {
            "article_id": "28973573",
            "url": "https://pubmed.ncbi.nlm.nih.gov/28973573/",
            "title": "NA",
            "PMID": "28973573",
            "PMCID": "PMC5779310",
            "summary": "1. **Purpose**\n   - **Addressing/Answering**: The review addresses the taxonomic relationship between Helicoverpa zea and the \"H. stombleri form\" by analyzing morphological and genetic characteristics.\n   - **Methods Used**: Morphological examination involved dissecting moth genitalia and observing under a microscope; genetic analyses included DNA extraction, PCR amplification, and sequencing of mitochondrial and nuclear genes. Phylogenetic analysis was performed using MEGA7 software.\n\n2. **Main Conclusions**\n   - **Conclusions/Claims**: The study concludes that H. stombleri and H. zea are the same species based on both morphological and genetic data. The distinct genital morphology observed in some specimens, previously thought to denote a different species (\"H. stombleri form\"), is instead a form of polymorphism within H. zea.\n   - **Implications**: This finding suggests that what was considered a separate species is a variation within a species, impacting taxonomic classification and potentially pest management strategies.\n\n3. **Risks**\n   - No explicit risks such as addiction or death are mentioned in this study.\n\n4. **Benefits**\n   - **Purported Benefits**: Clarifying the taxonomic status of H. zea and the \"H. stombleri form\" aids in accurate identification for research and pest control, which is crucial for managing these agricultural pests effectively.\n\n5. **Search Methodology and Scope**\n   - **Search Strategy**: The paper does not detail a literature search strategy but focuses on primary research involving field sampling and laboratory analyses.\n   - **Scope**: The study appears comprehensive in its approach to resolving the taxonomic question using both morphological and genetic analyses.\n\n6. **Selection Criteria**\n   - **Included Studies**: The study is primary research rather than a literature review; hence, it does not include or exclude studies but generates new data.\n   - **Diverse Perspectives**: The study integrates morphological and genetic data to provide a comprehensive understanding of the species in question.\n\n7. **Quality Assessment of Included Studies**\n   - **Quality Assessment Methods**: The study itself conducts rigorous morphological examinations and genetic analyses, indicating high methodological quality, though no external quality assessment is mentioned.\n\n8. **Synthesis and Analysis**\n   - **Synthesis Methodology**: Findings from morphological and genetic analyses are synthesized to conclude the taxonomic status of the species.\n   - **Statistical Tests**: Phylogenetic trees constructed using maximum likelihood estimation with 1000 bootstrap replicates, indicating high confidence in the clustering of sequences.\n   - **Statistical Metrics Interpretation**: High bootstrap support values (>70% and 100%) indicate strong statistical confidence in the phylogenetic groupings observed.\n\n9. **Sources of Funding or Conflict of Interest**\n   - **Funding**: The study was funded by Instituto Nacional de Tecnología Agropecuaria (Argentina).\n   - **Conflict of Interest**: No conflicts of interest are reported; the funding source is an academic/institutional body, suggesting the research is intended for scientific contribution rather than profit-driven motives.",
            "citation": "Balbi EI, Flores FM, Tosto DS, Arneodo JD. Further Description of Helicoverpa zea (Lepidoptera: Noctuidae) Male Genitalia and New Genetic Evidence of Synonymy With Respect to the Anomalous Form, \"Heliothis stombleri\". Journal of insect science (Online). May 01, 2017;17(3):. 10.1093/jisesa/iex049",
            "article_type": [
                "Journal Article"
            ],
            "abstract": "NA",
            "full_text": "NA",
            "strength_of_claim_total_score": "NA",
            "strength_of_claim_category": "NA",
            "purpose_and_design_score": "NA",
            "methodology_and_analysis_score": "NA",
            "results_and_conclusions_score": "NA",
            "quality_and_limitations_score": "NA",
            "funding_and_conflicts_score": "NA",
            "strength_of_claim_reasoning": "NA"
        },
        {
            "article_id": "9672758",
            "url": "https://pubmed.ncbi.nlm.nih.gov/9672758/",
            "title": "NA",
            "PMID": "9672758",
            "PMCID": "None",
            "summary": "1. Purpose:\n   - The review addresses the dual role of Interleukin-2 (IL-2) as both an immunoregulatory and neuroregulatory molecule. It seeks to explore its effects on the central nervous system (CNS), including its potential analgesic properties. The methods mentioned include both in vivo and in vitro investigations. Specific dosages are not detailed in the provided text.\n\n2. Main Conclusions:\n   - IL-2 and its receptors are present in the brain, influencing various neurological functions such as neuron survival, neurite extension, oligodendrocyte proliferation, hypothalamic-pituitary functions, and behavioral changes. IL-2 also has an analgesic effect in the CNS, which is mediated by a molecular domain distinct from that involved in immunoregulation.\n\n3. Risks:\n   - No specific risks such as addiction or death related to IL-2 are mentioned in the provided text.\n\n4. Benefits:\n   - Benefits include promoting neuron survival and neurite extension, stimulating oligodendrocyte proliferation, and providing analgesic effects within the CNS.\n\n5. Search Methodology and Scope:\n   - The search strategy and scope are not explicitly outlined in the provided text. Thus, it's unclear whether the review encompasses a comprehensive range of relevant research or the breadth of literature reviewed.\n\n6. Selection Criteria:\n   - The criteria for selecting studies are not specified in the provided text, making it difficult to evaluate the inclusivity of diverse perspectives or how contradictory findings are addressed.\n\n7. Quality Assessment of Included Studies:\n   - There is no mention of specific quality assessment methods applied to evaluate the methodologies, results, or reliability of the included studies.\n\n8. Synthesis and Analysis:\n   - The synthesis and analysis of findings from different studies are not described in detail. There is no mention of specific statistical tests, significance levels, confidence intervals, t-test scores, or effect sizes, making it challenging to assess the rigor or interpret the findings quantitatively.\n\n9. Sources of Funding or Conflict of Interest:\n   - The provided text does not disclose any sources of funding or potential conflicts of interest.",
            "citation": "Jiang CL, Lu CL. Interleukin-2 and its effects in the central nervous system. Biological signals and receptors. 1998;7(3):148-56. 10.1159/000014541",
            "article_type": [
                "Journal Article",
                "Research Support, Non-U.S. Gov't"
            ],
            "abstract": "NA",
            "full_text": "NA",
            "strength_of_claim_total_score": "NA",
            "strength_of_claim_category": "NA",
            "purpose_and_design_score": "NA",
            "methodology_and_analysis_score": "NA",
            "results_and_conclusions_score": "NA",
            "quality_and_limitations_score": "NA",
            "funding_and_conflicts_score": "NA",
            "strength_of_claim_reasoning": "NA"
        },
        {
            "article_id": "31557234",
            "url": "https://pubmed.ncbi.nlm.nih.gov/31557234/",
            "title": "NA",
            "PMID": "31557234",
            "PMCID": "PMC6762086",
            "summary": "1. **Purpose**: The study aimed to evaluate the biomechanical effectiveness of percutaneous pedicle screw (PPS) fixation augmented with hydroxyapatite (HA) granules in an osteoporotic bone model. The methods involved inserting screws into synthetic bone with and without HA augmentation, measuring uniaxial pullout strength, insertion torque, and conducting cyclic toggle tests under increasing loads until a screwhead displacement of 2 mm occurred.\n\n2. **Main Conclusions**: The study concluded that HA granule augmentation significantly enhances the rigidity of PPS fixation in osteoporotic bone models. Augmented screws demonstrated higher pullout strength, insertion torque, and better performance in cyclic loading tests.\n\n3. **Risks**: The paper does not discuss specific risks related to the use of HA granules for screw augmentation. However, it contrasts with risks associated with other augmentation methods like cement, which can cause complications such as cement extravasation, bone necrosis, and increased risk of vertebral fracture during screw removal.\n\n4. **Benefits**: Benefits of HA granule augmentation include increased pullout strength, higher insertion torque, and improved resistance to mechanical loading, suggesting better fixation stability. HA is biocompatible and promotes osteoconduction and osteointegration, potentially reducing complications associated with other materials.\n\n5. **Search Methodology and Scope**: The paper does not explicitly detail the search strategy for literature review but focuses on comparing mechanical properties of PPS fixation with and without HA augmentation using a synthetic osteoporotic bone model and cadaveric spines.\n\n6. **Selection Criteria**: The study included mechanical tests on synthetic bone and cadaveric spines to assess PPS fixation with HA augmentation. It excludes detailed comparisons with other augmentation methods directly in the text, focusing primarily on HA granules.\n\n7. **Quality Assessment of Included Studies**: The paper does not describe specific quality assessment methods for the studies reviewed but mentions standardized protocols for mechanical testing and synthetic bone models to ensure consistent and reliable results.\n\n8. **Synthesis and Analysis**: The study used unpaired t-tests to compare metrics like pullout strength and insertion torque between augmented and non-augmented screws, with statistical significance considered at p < 0.05. Augmented screws showed significantly greater pullout strength and insertion torque, with p-values < 0.0001 indicating strong statistical significance.\n\n9. **Sources of Funding or Conflict of Interest**: The study explicitly states that no specific funding was received for the work, and no conflicts of interest are reported, suggesting an unbiased approach to the research.",
            "citation": "Kanno H, Aizawa T, Hashimoto K, Itoi E. Enhancing percutaneous pedicle screw fixation with hydroxyapatite granules: A biomechanical study using an osteoporotic bone model. PloS one. 2019;14(9):e0223106. 10.1371/journal.pone.0223106",
            "article_type": [
                "Journal Article"
            ],
            "abstract": "NA",
            "full_text": "NA",
            "strength_of_claim_total_score": "NA",
            "strength_of_claim_category": "NA",
            "purpose_and_design_score": "NA",
            "methodology_and_analysis_score": "NA",
            "results_and_conclusions_score": "NA",
            "quality_and_limitations_score": "NA",
            "funding_and_conflicts_score": "NA",
            "strength_of_claim_reasoning": "NA"
        },
        {
            "article_id": "32127969",
            "url": "https://pubmed.ncbi.nlm.nih.gov/32127969/",
            "title": "NA",
            "PMID": "32127969",
            "PMCID": "PMC7048364",
            "summary": "1. **Purpose**\n   - **Objective**: To prepare and evaluate the stability and efficacy of sunflower oil nanoemulsions as sunscreens.\n   - **Methods**: Sunflower oil nanoemulsions were created using the spontaneous emulsification method with varying concentrations of Tween 80 and sorbitol, and 5% sunflower oil. They were assessed for stability under different temperatures and a centrifugation test, along with measurements of particle size, viscosity, pH, and sun protection factor (SPF) value.\n\n2. **Main Conclusions**\n   - The nanoemulsion with a Tween 80 to sorbitol ratio of 38:22 (Formula F1) exhibited the best results in terms of smallest particle size and stability across various temperatures over a 12-week period. Nanoemulsions demonstrated higher SPF values compared to traditional emulsions, suggesting they might be more effective as sunscreens.\n\n3. **Risks**\n   - The review does not explicitly mention risks such as potential skin irritation, allergic reactions, or systemic absorption which are common considerations in topical formulations.\n\n4. **Benefits**\n   - Benefits include higher SPF values indicating better protection against UV radiation, stable formulation over a range of temperatures, and effectiveness maintained throughout 12 weeks of storage.\n\n5. **Search Methodology and Scope**\n   - The scope includes the formulation and evaluation of sunflower oil-based nanoemulsions using in vitro methods. However, the review does not detail the search strategy for identifying relevant literature or indicate if broader research fields were considered.\n\n6. **Selection Criteria**\n   - The criteria for selecting studies or formulation methods are not explicitly discussed. The focus is primarily on the formulation and evaluation of three specific nanoemulsion formulas, without comparison to other potential formulations or inclusion of diverse perspectives.\n\n7. **Quality Assessment of Included Studies**\n   - Quality assessment methods are not detailed; the study focuses on the experimental setup and outcomes without an explicit evaluation of the methodologies or reliability assessment of the studies or data sources referenced.\n\n8. **Synthesis and Analysis**\n   - Findings from the nanoemulsion preparations were synthesized based on their physical and chemical properties over time and under different conditions. No statistical tests or specific metrics like p-values, confidence intervals, or effect sizes are mentioned, limiting the detailed interpretation of the results.\n\n9. **Sources of Funding or Conflict of Interest**\n   - No information on funding sources or potential conflicts of interest is provided, which is crucial for assessing the bias and credibility of the research outcomes.",
            "citation": "Arianto A, Cindy C. Preparation and Evaluation of Sunflower Oil Nanoemulsion as a Sunscreen. Open access Macedonian journal of medical sciences. Nov 30, 2019;7(22):3757-3761. 10.3889/oamjms.2019.497",
            "article_type": [
                "Journal Article"
            ],
            "abstract": "NA",
            "full_text": "NA",
            "strength_of_claim_total_score": "NA",
            "strength_of_claim_category": "NA",
            "purpose_and_design_score": "NA",
            "methodology_and_analysis_score": "NA",
            "results_and_conclusions_score": "NA",
            "quality_and_limitations_score": "NA",
            "funding_and_conflicts_score": "NA",
            "strength_of_claim_reasoning": "NA"
        },
        {
            "article_id": "30520217",
            "url": "https://pubmed.ncbi.nlm.nih.gov/30520217/",
            "title": "NA",
            "PMID": "30520217",
            "PMCID": "PMC6590355",
            "summary": "1. Purpose:\n   - The review aims to identify factors associated with achieving glycated hemoglobin A1c (HbA1c) targets in individuals with type 2 diabetes mellitus (T2DM) after beginning basal insulin therapy.\n   - Methods used include post-hoc pooled analysis of data from 16 randomized, treat-to-target clinical trials involving 3415 participants inadequately controlled on oral anti-hyperglycemic drugs and initiated on once-daily insulin glargine 100 U/mL (Gla-100).\n\n2. Main Conclusions:\n   - Baseline HbA1c was identified as the strongest predictor for achieving the target HbA1c of <7.0% with supplementary Gla-100 therapy.\n   - Other predictors included sex, body mass index (BMI), and post-prandial plasma glucose.\n   - Age and baseline C-peptide levels did not predict glycemic response to basal insulin introduction.\n\n3. Risks:\n   - Hypoglycemia risk was noted, with a higher incidence in the \"good responder\" group compared to the \"poor responder\" group.\n\n4. Benefits:\n   - Effective glycemic control was achieved in participants, especially those with lower baseline HbA1c levels, through the use of basal insulin therapy.\n\n5. Search Methodology and Scope:\n   - The literature included in the review comprised 16 randomized controlled trials conducted between 2000 and 2015, specifically involving insulin-naïve patients.\n   - The scope is clearly defined, focusing on the efficacy of basal insulin therapy in achieving glycemic control in T2DM patients inadequately controlled with oral drugs.\n\n6. Selection Criteria:\n   - Included studies were randomized controlled trials with participants who were insulin-naïve and had T2DM inadequately controlled on oral medications.\n   - Studies were required to involve the initiation of once-daily Gla-100 and use a specific titration algorithm.\n\n7. Quality Assessment of Included Studies:\n   - The pooled analysis included studies that met specific inclusion criteria to ensure a high level of data consistency and reliability.\n\n8. Synthesis and Analysis:\n   - Findings were synthesized and analyzed using univariable and multivariable logistic regression analyses.\n   - Statistical significance was determined using p-values, with a significance level set at <0.05 for inclusion in the multivariable analysis.\n   - Odds ratios were used to measure the strength of association, such as the baseline HbA1c predicting HbA1c target achievement (OR 0.53, 95% CI 0.48-0.60 per 1% unit increase).\n\n9. Sources of Funding or Conflict of Interest:\n   - Funding for the trials and the data analysis was provided by Sanofi, the manufacturer of Gla-100.\n   - Potential conflicts of interest include financial ties of the authors to pharmaceutical companies including Sanofi, Boehringer Ingelheim, Eli Lilly, and others involved in diabetes medication production.",
            "citation": "Owens DR, Landgraf W, Frier BM, Zhang M, Home PD, Meneghini L, Bolli GB. Commencing insulin glargine 100 U/mL therapy in individuals with type 2 diabetes: Determinants of achievement of HbA1c goal less than 7.0. Diabetes, obesity & metabolism. Feb 2019;21(2):321-329. 10.1111/dom.13607",
            "article_type": [
                "Journal Article",
                "Meta-Analysis",
                "Research Support, Non-U.S. Gov't"
            ],
            "abstract": "NA",
            "full_text": "NA",
            "strength_of_claim_total_score": "NA",
            "strength_of_claim_category": "NA",
            "purpose_and_design_score": "NA",
            "methodology_and_analysis_score": "NA",
            "results_and_conclusions_score": "NA",
            "quality_and_limitations_score": "NA",
            "funding_and_conflicts_score": "NA",
            "strength_of_claim_reasoning": "NA"
        }
    ],
    "total_runtime": 33.363908529281616,
    "citations_obj": {
        "[5] Owens DR, Landgraf W, Frier BM, et al. Commencing insulin glargine 100 U/mL therapy in individuals with type 2 diabetes: Determinants of achievement of HbA1c goal less than 7.0. Diabetes Obes Metab. February 2019;21(2):321-329. doi:10.1111/dom.13607": {
            "PMID": "30520217",
            "PMCID": "PMC6590355",
            "URL": "https://pubmed.ncbi.nlm.nih.gov/30520217/",
            "Summary": "1. Purpose:\n   - The review aims to identify factors associated with achieving glycated hemoglobin A1c (HbA1c) targets in individuals with type 2 diabetes mellitus (T2DM) after beginning basal insulin therapy.\n   - Methods used include post-hoc pooled analysis of data from 16 randomized, treat-to-target clinical trials involving 3415 participants inadequately controlled on oral anti-hyperglycemic drugs and initiated on once-daily insulin glargine 100 U/mL (Gla-100).\n\n2. Main Conclusions:\n   - Baseline HbA1c was identified as the strongest predictor for achieving the target HbA1c of <7.0% with supplementary Gla-100 therapy.\n   - Other predictors included sex, body mass index (BMI), and post-prandial plasma glucose.\n   - Age and baseline C-peptide levels did not predict glycemic response to basal insulin introduction.\n\n3. Risks:\n   - Hypoglycemia risk was noted, with a higher incidence in the \"good responder\" group compared to the \"poor responder\" group.\n\n4. Benefits:\n   - Effective glycemic control was achieved in participants, especially those with lower baseline HbA1c levels, through the use of basal insulin therapy.\n\n5. Search Methodology and Scope:\n   - The literature included in the review comprised 16 randomized controlled trials conducted between 2000 and 2015, specifically involving insulin-naïve patients.\n   - The scope is clearly defined, focusing on the efficacy of basal insulin therapy in achieving glycemic control in T2DM patients inadequately controlled with oral drugs.\n\n6. Selection Criteria:\n   - Included studies were randomized controlled trials with participants who were insulin-naïve and had T2DM inadequately controlled on oral medications.\n   - Studies were required to involve the initiation of once-daily Gla-100 and use a specific titration algorithm.\n\n7. Quality Assessment of Included Studies:\n   - The pooled analysis included studies that met specific inclusion criteria to ensure a high level of data consistency and reliability.\n\n8. Synthesis and Analysis:\n   - Findings were synthesized and analyzed using univariable and multivariable logistic regression analyses.\n   - Statistical significance was determined using p-values, with a significance level set at <0.05 for inclusion in the multivariable analysis.\n   - Odds ratios were used to measure the strength of association, such as the baseline HbA1c predicting HbA1c target achievement (OR 0.53, 95% CI 0.48-0.60 per 1% unit increase).\n\n9. Sources of Funding or Conflict of Interest:\n   - Funding for the trials and the data analysis was provided by Sanofi, the manufacturer of Gla-100.\n   - Potential conflicts of interest include financial ties of the authors to pharmaceutical companies including Sanofi, Boehringer Ingelheim, Eli Lilly, and others involved in diabetes medication production."
        }
    },
    "citations": [
        "[5] Owens DR, Landgraf W, Frier BM, et al. Commencing insulin glargine 100 U/mL therapy in individuals with type 2 diabetes: Determinants of achievement of HbA1c goal less than 7.0. Diabetes Obes Metab. February 2019;21(2):321-329. doi:10.1111/dom.13607"
    ]
}