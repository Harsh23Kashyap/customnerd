from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, Optional

import ssl
ssl._create_default_https_context = ssl._create_unverified_context
import os
# env = 'ATT81274.env'
env= 'variables.env'
load_dotenv(env)

from generic_prompts import *

# Question to Query
import pandas as pd
import random
import time
import math
import numpy as np
from openai import OpenAI
from openai import OpenAI, RateLimitError, APITimeoutError, APIConnectionError, OpenAIError

import logging

# Database
import ast
import mysql.connector
from mysql.connector import Error
from scipy import spatial # for calculating vector similarities for search
import json
import itertools
import fitz

# Information Retrieval
from Bio import Entrez
from Bio.Entrez import efetch, esearch
from metapub import PubMedFetcher
import re
import requests
from bs4 import BeautifulSoup
from openai_prompts import *

# Token Clean-Up
import tiktoken
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Summarizer
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import cycle
import string
from tenacity import retry # Exponential Backoff
# wait_random_exponential stop_after_attempt

# Output Synthesis
import textwrap
MAX_RETRIES = 3            # network / rate-limit retries
BACKOFF_SECS = 2           # exponential back-off base


client = OpenAI()

"""# Step1. Evaluate Question Validity
We do not answer questions related to meal-planning or recipe creation.
* This filter will return `FALSE` if it is not a valid question, in other words, it is a meal-planning/recipe creation question.
* This filter will return `TRUE` if it is a valid question that we will answer.
"""

def determine_question_validity(query):
    """
    Determines if the user's question is one that we can answer.

    Parameters:
    - query (str): The user's question.

    Returns:
    - question_validity (str): "True", "False - Recipe", or "False - Animal".
    """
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


"""# If Valid Question

## Step2. Query Generation
"""


def query_generation(query):
    """
    Generates a total of 5 PubMed queries that are aggregated together into a list:
    - 1 query built directly from the user's question that is meant to retrieve articles that provide general context
    - 4 queries to represent the top points of contention around the topic and retrieve articles that may provide more clarity

    Parameters:
    - query (str): The user's question.

    Returns:
    - general_query (str): The broad query that will retrieve articles related to a specific topic.
    - query_contention (str): A list of 4 queries to represent the top points of contention around the topic.
    - query_list (list): A list of all 5 queries generated.
    """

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

    #### AGGREGATE ALL 5 QUERIES
    pattern = r"Query: (.*)"
    matches = re.findall(pattern, query_contention)
    query_list = matches + [general_query]

    return general_query, query_contention, query_list


"""## Step3. Information Retrieval"""

def exponential_backoff(func, *args, **kwargs):
        retries = 5
        wait = 1 

        for i in range(retries):
            try:
                result = func(*args, **kwargs)
                if result:
                    return result
            except Exception as e:
                print(f"Attempt {i+1} failed: {str(e)}")
                time.sleep(wait)
                wait *= 2 ** i + (random.uniform(0, 1) * 0.1) 
        return None

def _retryable_openai_call(*, messages, temperature=0.3, top_p=1.0,
                           response_format: Optional[Dict[str, str]] = None) -> str:
    """
    Wrapper that retries transient OpenAI errors (RateLimitError, APIError, Timeout).
    Always returns the raw `content` string; never raises upwards.
    """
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

# --------------------------------------------------------------------------- #
# 1. helper
# --------------------------------------------------------------------------- #
def _flatten_authors(raw) -> str:
    """
    Accepts str · list[str] · list[dict] · dict  → returns a comma-separated
    author string or "".
    """
    if not raw:
        return ""

    # single string
    if isinstance(raw, str):
        return raw.strip()

    # single dict  ➜ wrap in list and recurse
    if isinstance(raw, dict):
        return _flatten_authors([raw])

    # list case
    if isinstance(raw, list):
        names = []
        for item in raw:
            if isinstance(item, str):
                names.append(item.strip())
            elif isinstance(item, dict):
                # grab the first plausible name-ish key
                for key in ("name", "full_name", "fullname", "author", "given", "family"):
                    if item.get(key):
                        names.append(str(item[key]).strip())
                        break
            else:
                # fallback – stringify whatever it is
                names.append(str(item).strip())
        return ", ".join([n for n in names if n])   # strip empties

    # anything else – stringify
    return str(raw).strip()


def _safe_json_loads(raw: str) -> Dict[str, Any]:
    """
    Attempts to parse a JSON string that may be wrapped in ``` fences,
    contain trailing commas, or be otherwise slightly malformed.
    Returns {} on failure.
    """
    if not raw:
        return {}

    # remove markdown fences and language hints
    cleaned = re.sub(r"```(?:json)?\s*|\s*```", "", raw, flags=re.IGNORECASE).strip()

    # remove common trailing commas (very permissive)
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logging.warning("[safe_json_loads] JSON decode failed; returning empty dict.")
        return {}


def _coerce_to_str(val: Any, default: str = "") -> str:
    """Return `val` as str if truthy, else default."""
    return str(val).strip() if val else default


def _ensure_fields(d: Dict[str, Any], reference: Dict[str, Any]) -> Dict[str, Any]:
    """Guarantees all keys from `reference` exist in d, filling missing with blank / None."""
    return {k: d.get(k, v) for k, v in reference.items()}


# ---------- 2. canonical defaults -------------------------------------------- #


DEFAULT_ARTICLE: Dict[str, Any] = {
    "title": "",
    "publication_type": "",
    "url": "",
    "abstract": "",
    "citations": "",
    "author_name": "",
    "summary": "",
    "is_relevant": True,
    "id": "",
    "doi": "",
    "date": "",
    "journal": "",
}

# --------------------------------------------------------------------------- #
# 3.  Low-level helpers                                                       #
# --------------------------------------------------------------------------- #
def _retryable_openai_call(
    *, messages, temperature=0.3, top_p=1.0,
    response_format: Optional[Dict[str, str]] = None
) -> str:
    """OpenAI call with retries; never re-raises."""
    for attempt in range(MAX_RETRIES):
        try:
            resp = client.chat.completions.create(
                model= "gpt-4-turbo",
                messages=messages,
                temperature=temperature,
                top_p=top_p,
                response_format=response_format,
            )
            return resp.choices[0].message.content or ""
        except (RateLimitError, APITimeoutError,
                APIConnectionError) as e:
            logging.warning(f"[OpenAI attempt {attempt+1}/{MAX_RETRIES}] {e}")
            time.sleep(BACKOFF_SECS * (2 ** attempt))
        except OpenAIError as e:
            logging.exception(f"[OpenAI fatal] {e}")
            break
    return ""


def _safe_json_loads(raw: str) -> Dict[str, Any]:
    """Parse possibly-malformed JSON; return {} on failure."""
    if not raw:
        return {}
    cleaned = re.sub(r"```(?:json)?\s*|\s*```", "", raw, flags=re.I).strip()
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)  # rm trailing commas
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logging.warning("[safe_json_loads] JSON decode failed.")
        return {}


def _coerce_to_str(val: Any, default: str = "") -> str:
    """Return a stripped string or default."""
    return str(val).strip() if val else default


def _ensure_fields(d: Dict[str, Any],
                   reference: Dict[str, Any]) -> Dict[str, Any]:
    """Guarantee all keys from reference exist in d."""
    return {k: d.get(k, v) for k, v in reference.items()}


def _flatten_authors(raw: Any) -> str:
    """Robustly flatten author data into a comma-separated string."""
    if not raw:
        return ""
    if isinstance(raw, str):
        return raw.strip()
    if isinstance(raw, dict):
        return _flatten_authors([raw])
    if isinstance(raw, list):
        names = []
        for item in raw:
            if isinstance(item, str):
                names.append(item.strip())
            elif isinstance(item, dict):
                for key in ("name", "full_name", "fullname",
                            "author", "given", "family"):
                    if item.get(key):
                        names.append(str(item[key]).strip())
                        break
            else:
                names.append(str(item).strip())
        return ", ".join(filter(None, names))
    return str(raw).strip()

# --------------------------------------------------------------------------- #
# 4.  Main orchestrator                                                       #
# --------------------------------------------------------------------------- #
def organize_database_articles(article: Any, user_query: str) -> Dict[str, Any]:
    """
    Extract & normalise metadata from an arbitrary article payload while never
    crashing.  Returns the full DEFAULT_ARTICLE schema with all non-bool fields
    stringified.
    """
    # 4.1  stringify the incoming payload ------------------------------------ #
    try:
        article_str = json.dumps(article, indent=2) if isinstance(article, dict) else str(article)
    except Exception:
        article_str = str(article) if article else ""
    if not article_str:
        logging.error("[organize] Empty article payload.")
        return DEFAULT_ARTICLE.copy()

    # 4.2  initial metadata extraction via LLM ------------------------------- #
    extraction_prompt = (
        "You are a strict JSON extractor for scientific records.\n"
        'Return ONLY a JSON object with keys: title, authors, abstract, journal, '
        'id, doi, url, date. Leave unknown fields null.'
    )
    extraction_raw = _retryable_openai_call(
        messages=[
            {"role": "system", "content": extraction_prompt},
            {"role": "user",   "content": article_str},
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    meta = _safe_json_loads(extraction_raw)

    # 4.3  populate base record --------------------------------------------- #
    article_data = DEFAULT_ARTICLE.copy()
    article_data.update({
        "title":       _coerce_to_str(meta.get("title")),
        "author_name": _flatten_authors(meta.get("authors")),
        "abstract":    _coerce_to_str(meta.get("abstract")),
        "journal":     _coerce_to_str(meta.get("journal")),
        "id":          _coerce_to_str(meta.get("id")),
        "doi":         _coerce_to_str(meta.get("doi")),
        "url":         _coerce_to_str(meta.get("url")),
        "date":        _coerce_to_str(meta.get("date")),
    })

    # 4.4  classify publication type ---------------------------------------- #
    pub_type_prompt = (
        "Classify the text as either 'review' or 'study'. "
        "Respond with exactly one lowercase word: review / study."
    )
    pub_type_raw = _retryable_openai_call(
        messages=[
            {"role": "system", "content": pub_type_prompt},
            {"role": "user",   "content": article_str},
        ],
        temperature=0.0,
    ).strip().lower()
    if pub_type_raw in {"review", "study"}:
        article_data["publication_type"] = pub_type_raw

    # 4.5  ensure abstract exists ------------------------------------------- #
    if len(article_data["abstract"]) < 40:
        abstract_prompt = (
            "Extract the abstract from the text. If absent, generate a concise "
            "abstract (≤150 words) covering objectives, methods, results, conclusion."
        )
        article_data["abstract"] = _retryable_openai_call(
            messages=[
                {"role": "system", "content": abstract_prompt},
                {"role": "user",   "content": article_str},
            ],
            temperature=0.4,
        )[:4000]

    # 4.6  user-tailored summary -------------------------------------------- #
    summary_prompt = (
        "Provide a 3-5 sentence summary tailored to the user query below. "
        "Emphasise study design & findings if this is a study, or themes if review.\n\n"
        f"User query: {user_query}"
    )
    article_data["summary"] = _retryable_openai_call(
        messages=[
            {"role": "system", "content": summary_prompt},
            {"role": "user",   "content": article_data['abstract'][:4000]},
        ],
        temperature=0.5,
    )[:2000]

    # 4.7  fallback title / author extraction -------------------------------- #
    if not article_data["title"]:
        title_prompt = "Generate a concise, descriptive title for the article."
        article_data["title"] = _retryable_openai_call(
            messages=[
                {"role": "system", "content": title_prompt},
                {"role": "user",   "content": article_str[:2000]},
            ],
            temperature=0.6,
        )[:300]

    if not article_data["author_name"]:
        author_prompt = (
            "Extract author names from the text. If none discovered, return ''."
        )
        article_data["author_name"] = _retryable_openai_call(
            messages=[
                {"role": "system", "content": author_prompt},
                {"role": "user",   "content": article_str},
            ],
            temperature=0.2,
        )[:500]

    # 4.8  final sanitation – **string-ify everything** ---------------------- #
    article_data = _ensure_fields(article_data, DEFAULT_ARTICLE)
    for k, v in article_data.items():
        if k != "is_relevant":                 # keep the bool as-is
            article_data[k] = _coerce_to_str(v)

    return article_data

#@title concurrent_organize_database_articles
def concurrent_organize_database_articles(articles, user_query):
    """
    Concurrently processes and classifies articles using multiple threads for improved performance.
    Uses ThreadPoolExecutor to parallelize the classification of articles into relevant and irrelevant categories.

    Parameters:
    - articles (list): List of article dictionaries to be classified
    - user_query (str): The user's search query used for relevance classification

    Returns:
    - all_articles (list): List of organized article dictionaries
    """
    all_articles = []

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(organize_database_articles, article, user_query) for article in articles]
        for future in as_completed(futures):
            try:
                article = future.result()
                all_articles.append(article)
            except Exception as e:
                print(f"Error processing article: {str(e)}")

    return all_articles

def relevance_classifier(article: Dict[str, Any], user_query: str) -> tuple[str, bool, Dict[str, Any]]:
    """
    Classifies a processed article as relevant or irrelevant based on its abstract.
    
    An article is considered relevant if:
    - It contains information that is helpful in answering the question.
    - It contains a safety aspect that would be important to include in the answer.
    - It is NOT an animal-based study.

    Parameters:
    - article (dict): A dictionary containing the fetched PubMed article data.
    - user_query (str): The user's original query.

    Returns:
    - pmid (str): PubMed ID of the article.
    - article_is_relevant (bool): Whether the article is relevant or not (True/False).
    - article (dict): The input article dictionary.
    """
    # 1. Safely get the ID, falling back to a default
    article_id = _coerce_to_str(article.get("id") or article.get("ID"), "Unknown ID")

    # 2. Safely get the abstract, with fallbacks to summary and title
    content_for_relevance = _coerce_to_str(article.get("abstract"))
    if not content_for_relevance or len(content_for_relevance) < 20:
        content_for_relevance = _coerce_to_str(article.get("summary"))
    if not content_for_relevance or len(content_for_relevance) < 20:
        content_for_relevance = _coerce_to_str(article.get("title"))
    if not content_for_relevance:
        content_for_relevance = "No content available."

    # 3. Classify relevance using the retryable OpenAI wrapper
    relevance_prompt = (
        "Based on the provided text, is this article relevant to the user's question? "
        "Consider that animal studies are NOT relevant. "
        "Answer with a single word: yes or no."
    )
    
    relevance_raw = _retryable_openai_call(
        messages=[
            {"role": "system", "content": RELEVANCE_CLASSIFIER_PROMPT},
            {"role": "user",   "content": f"Question: {user_query}\n\nArticle Content: {content_for_relevance}"},
        ],
        temperature=0.1
    )

    # 4. Parse the response
    first_word = relevance_raw.split()[0].strip(string.punctuation).lower() if relevance_raw else ""
    article_is_relevant = first_word not in {"no", "n"}

    return article_id, article_is_relevant, article

#@title concurrent_relevance_classification
def concurrent_relevance_classification(articles, user_query):
  """
  Concurrent classification of articles as relevant or irrelevant using the relevance_classifier function.

  Parameters:
  - articles (list): A list of article dictionaries to classify.

  Returns:
  - relevant_articles (list): A list of dictionaries of relevant articles.
  - irrelevant_articles (list): A list of dictionaries of irrelevant articles.
  """
  relevant_articles = []
  irrelevant_articles = []
  print("Arctile classification")
  with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(relevance_classifier, article_tmp, user_query) for article_tmp in articles]
        for future in as_completed(futures):
            try:
                result = future.result()
                # Bucket articles as relevant vs irrelevant
                if result[1]:
                    relevant_articles.append(result[2])
                else:
                    irrelevant_articles.append(result[2])
            except Exception as e:
                print("Error processing article:", e)

  return relevant_articles, irrelevant_articles

"""## Step4. Research Processing
* Summarization
* Relevance Ranking
* Reliability Assessment

### RAG - Reliability Analysis Match

#### MySQL Connection
"""

#@title string_to_dict
def string_to_dict(string):
  """
  Converts a string to a dictionary.
  If the conversion fails, it returns an emptcy dictionary.

  Parameters:
  - string (str): The string to convert.

  Returns:
  - dictionary (dict): The converted dictionary.
  """
  try:
      return ast.literal_eval(string)
  except ValueError:
      return {}


"""#### Article Matching
* If there is an article match, store it into a list.
* If there is no match, process article and store it into relevant_articles list. Write it to MySQL database.
"""

#@title generate_ama_citation
def generate_ama_citation(article):
  """
  Generates an AMA citation per article by pulling the following information:
  - author names
  - title
  - journal
  - published date
  - volume
  - issue
  - pages
  - doi

  Parameters:
  - article (dict): A dictionary containing the fetched PubMed article data.

  Returns:
  - ama_citation (str): The generated AMA citation.
  """
  try:
    authors = article["MedlineCitation"]["Article"]["AuthorList"]
    author_names = ", ".join([f"{author['LastName']} {author['Initials']}" for author in authors])
  except KeyError:
    author_names = ""

  try:
    title = article["MedlineCitation"]["Article"]["ArticleTitle"]
  except KeyError:
    title = ""

  try:
    journal = article["MedlineCitation"]["Article"]["Journal"]["Title"]
  except KeyError:
    journal = ""

  # Published Date
  captured_pub_date = article.get('MedlineCitation', {}).get('Article', {}).get('Journal', {}).get('JournalIssue', {}).get('PubDate', {})
  pub_year = captured_pub_date.get('Year', None)
  pub_month = captured_pub_date.get('Month', None)
  pub_day = captured_pub_date.get('Day', None)
  if (pub_month != None and pub_month != "None") and (pub_day != None and pub_day != "None"):
    pub_date = f"{pub_month} {pub_day}, {pub_year}"
  elif (pub_month != None and pub_month != "None") and (pub_day == None or pub_day == "None"):
    pub_date = f"{pub_month} {pub_year}"
  elif (pub_month == None or pub_month == "None") and (pub_year != None and pub_year != "None"):
    pub_date = f"{pub_year}"
  else:
    pub_date = ""

  try:
    volume = article["MedlineCitation"]["Article"]["Journal"]["JournalIssue"]["Volume"]
  except KeyError:
    volume = ""

  try:
    issue = article["MedlineCitation"]["Article"]["Journal"]["JournalIssue"]["Issue"]
  except KeyError:
    issue = ""

  try:
    pages = article["MedlineCitation"]["Article"]["Pagination"]["MedlinePgn"]
  except KeyError:
    pages = ""

  try:
    article_ids = article.get('PubmedData', {}).get('ArticleIdList', [])
    elocation_ids = article["MedlineCitation"]["Article"]["ELocationID"]
    if article_ids != [] and article_ids != None:
      article_ids = article.get('PubmedData', {}).get('ArticleIdList', [])
      for article_id in article_ids:
        if article_id.attributes.get('IdType') == "doi":
          doi = article_id
    elif (article_ids == [] or article_ids == None) and elocation_ids != []:
      for elocation in elocation_ids:
        if elocation.attributes.get('EIdType') == 'doi':
          doi = elocation
    else:
      doi = ""
  except KeyError:
    doi = ""

  if title.endswith('.'):
    ama_citation = f"{author_names}. {title} {journal}. {pub_date};{volume}({issue}):{pages}. {doi}"
  else:
    ama_citation = f"{author_names}. {title}. {journal}. {pub_date};{volume}({issue}):{pages}. {doi}"
  return ama_citation

#@title generate_pdf_ama_citation
def generate_pdf_ama_citation(pdf_metadata, pdf_counter):
    """
    Generates an AMA-style citation based on the metadata from the uploaded PDF.

    Parameters:
    - pdf_metadata (dict): A dictionary containing the metadata of the uploaded PDF.
      Expected fields: 'title', 'author', 'pub_year', 'pages', etc.

    Returns:
    - ama_citation (str): The generated AMA citation.
    """
    # Extract author names, or use 'Unknown Author' if not available
    author = pdf_metadata.get('author', 'Upload PDF {pdf_counter}')
    if not author or author == '':  # Check if title is None or empty
            author = f'Untitled Author for Upload PDF {pdf_counter}'
    # Extract the title of the document, or use 'Untitled' if not available
    title = pdf_metadata.get('title', 'Upload PDF {pdf_counter}')
    if not title or title == '':  # Check if title is None or empty
            author = f'Untitled Title for Upload PDF {pdf_counter}'
    # Extract publication year, default to 'n.d.' (no date) if not available
    pub_year = pdf_metadata.get('pub_year', 'n.d.')
    
    # Extract page information if available
    pages = pdf_metadata.get('pages', '')
    
    # Extract the DOI if available (though PDFs might not have one)
    doi = pdf_metadata.get('doi', '')
    
    # Assemble the AMA citation
    if title.endswith('.'):
        ama_citation = f"{author}. {title} {pub_year};{pages}. {doi}"
    else:
        ama_citation = f"{author}. {title}. {pub_year};{pages}. {doi}"
    
    return ama_citation

#@title all_full_text_options
def all_full_text_options(url):
  """
  Captures all full-text options available and linked on the PubMed article's website.
  If no full-text options are available, it will return NULL.

  Parameters:
  - url (str): The URL of the PubMed article.

  Returns:
  - links_dict (dict): A dictionary with full-text sources as keys and URLs as values.
  """

  headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
  response = requests.get(url, headers=headers)

  soup = BeautifulSoup(response.content, 'html.parser')

  full_text_links_section = soup.find('div', class_='full-text-links-list')

  # Extract all the 'a' tags within Full Text section
  links = full_text_links_section.find_all('a') if full_text_links_section else []

  links_dict = {}

  # Populate the dictionary with data-ga-action as keys and URLs as values
  for link in links:
      data_ga_action = link.get('data-ga-action', 'No action found')
      link_url = link['href']
      links_dict[data_ga_action] = link_url

  return links_dict

#@title clean_extracted_text
def clean_extracted_text(text):
    """
    Cleans the extracted text to improve readability by removing unicode, markdown, and ASCII characters.

    Parameters:
    - text (str): The extracted text from the PDF.

    Returns:
    - cleaned_text (str): Cleaned up version of the extracted text.
    """
    # Replace newline characters with spaces
    cleaned_text = text.replace('\n', ' ')

    # Remove any strange unicode characters (like \u202f, \u2002, \xa0)
    cleaned_text = re.sub(r'[\u202f\u2002\xa0]', ' ', cleaned_text)

    # Fix hyphenated words at the end of lines
    cleaned_text = re.sub(r'-\s+', '', cleaned_text)

    # Replace multiple spaces with a single space
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text)

    # Strip leading/trailing whitespace
    cleaned_text = cleaned_text.strip()

    return cleaned_text

#@title get_article_type
def get_article_type(abstract):
    """
    Determines whether an article is a study or a review.

    - If it is a study (e.g., observational study, randomized controlled trial), return "study".
    - If it is a review (e.g., literature review, systematic review, meta-analysis), return "review".

    Parameters:
    - abstract (str): The abstract of the article.

    Returns:
    - article_type (str): Either "study" or "review".
    """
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



def generate_content_from_pdf(pdf_text, content_type="abstract", publication_type="study"):
    """
    Extracts structured summaries from a research paper PDF.

    - If `content_type` is "abstract", extracts structured abstract details.
    - If `content_type` is "summary":
        - Uses a different summarization prompt based on whether the article is a study or a review.

    Parameters:
    - pdf_text (str): The full text extracted from a research paper PDF.
    - content_type (str): Either "abstract" or "summary".
    - publication_type (str): Either "study" or "review".

    Returns:
    - summary (str): A structured summary of the research paper.
    """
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


#@title Full Article Text - PubMed
def text_dictionary(article_html):
  """
  Capture all text and their section headers.
  This function is only used if the article's full text is available directly in PubMed

  Parameters:
  - article_html (BeautifulSoup): The HTML content of the PubMed article.

  Returns:
  - sections_dict (dict): A dictionary with section headers as keys and their text as values.
  """
  # Initialize an empty dictionary to store the sections and subsections
  sections_dict = {}
  current_h2 = None

  for header in article_html.find_all(['h2', 'h3']):
      section_name = header.text.strip()  # Section name from the header text
      section_text = []  # Initialize an empty list for the section text
      if header.name == 'h2':
          current_h2 = section_name
          sections_dict[current_h2] = {'text': '', 'subsections': {}}
      elif header.name == 'h3' and current_h2:
          # Ensure there is a current H2 to nest this H3 under
          if 'subsections' not in sections_dict[current_h2]:
              sections_dict[current_h2]['subsections'] = {}

      next_element = header.find_next_sibling()

      # Continue until there are no more siblings or another header is found
      while next_element and next_element.name not in ['h2', 'h3']:
          if next_element.name == 'p':
              section_text.append(next_element.text.strip())
          next_element = next_element.find_next_sibling()

      # Combine the text and store in the appropriate place in the dictionary
      if header.name == 'h2':
          sections_dict[current_h2]['text'] = ' '.join(section_text)
      elif header.name == 'h3' and current_h2:
          sections_dict[current_h2]['subsections'][section_name] = ' '.join(section_text)
  return sections_dict

def process_pdf_article(file_info, pdf_counter):
    """
    Process a single PDF article and extract relevant data.

    Args:
        file_info (dict): File metadata and content.
        pdf_counter (int): Counter for naming articles.

    Returns:
        dict: Formatted article extracted from the PDF.
    """
    file_data = file_info['content']
    file_name = file_info['filename']
    content_type = file_info['content_type']

    if content_type not in ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']:
        print(f"Skipping file {file_name}: unsupported content type {content_type}")
        return None

    pdf_text = ""
    metadata = {}

    if content_type == 'application/pdf':
        pdf_document = fitz.open(stream=file_data, filetype="pdf")
        for page in pdf_document:
            page_text = page.get_text()
            page_text = page_text.replace('\n', ' ')
            pdf_text += page_text + " "
        metadata = pdf_document.metadata
    elif content_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
        # TODO: Implement DOCX processing
        metadata = {}

    title = metadata.get('title', f'Upload PDF {pdf_counter}')
    if not title or title.strip() == '':
        title = f'Upload PDF {pdf_counter}'

    publication_type = get_article_type(pdf_text)
    abstract = generate_content_from_pdf(pdf_text, content_type="abstract")
    summary = generate_content_from_pdf(pdf_text, content_type="summary", publication_type=publication_type)
    citation = generate_pdf_ama_citation(metadata, pdf_counter)

    return {
        'title': title,
        'publication_type': publication_type,
        'url': 'nil',
        'abstract': abstract,
        'is_relevant': True,
        'citation': citation,
        'ID': None,
        'full_text': True,
        'summary': summary
    }



def process_table(table):
  """
  Captures the rows and columns of a table.
  This function is robust enough to capture multi-level columns and replicate the hierarchies.
  This function is only used if the article's full text is available directly in PubMed

  Parameters:
  - table (BeautifulSoup): The HTML content of the PubMed article.

  Returns:
  - processed_table (list): A processed table in list-form where each list element represents a table row.
  """
  processed_table = []
  rowspan_placeholders = [0] * 100  # Assuming max 100 columns, adjust as needed

  for row in table.find_all('tr'):
    processed_row = []
    cells = row.find_all(['th', 'td'])
    cell_idx = 0

    for cell in cells:
      while rowspan_placeholders[cell_idx] > 0:
        processed_row.append('')
        rowspan_placeholders[cell_idx] -= 1
        cell_idx += 1

      cell_text = cell.get_text(strip=True)
      processed_row.append(cell_text)

      colspan = int(cell.get('colspan', 1))
      for _ in range(1, colspan):
        processed_row.append('')
        cell_idx += 1

      rowspan = int(cell.get('rowspan', 1))
      if rowspan > 1:
        for offset in range(colspan):
          rowspan_placeholders[cell_idx - colspan + 1 + offset] = rowspan - 1
      cell_idx += 1
    processed_table.append(processed_row)
  return processed_table

def table_dictionary(article_html):
  """
  Capture all tables and stores it as a dictionary.
  This function is only used if the article's full text is available directly in PubMed

  Parameters:
  - article_html (BeautifulSoup): The HTML content of the PubMed article.

  Returns:
  - tables_dict (dict): A dictionary of tables where the keys are the table's index and the values are the dataframe version of the table.
  """
  tables = article_html.find_all('table', {'class': 'default_table'})

  # Store each table's dataframes
  dataframes = []

  # Iterate over each table found
  for table in tables:
      processed_table = process_table(table)
      df = pd.DataFrame(processed_table)
      dataframes.append(df)

  tables_dict = {}
  # Iterate through the list of DataFrames and save each into the dictionary
  for index, df in enumerate(dataframes, start=1):
      # Use a formatted string for the key to identify each table
      key = f"Table {index}"
      tables_dict[key] = df.to_string(index=False)
  return tables_dict

def section_match(list_of_strings, required_titles):
    """
    Capture only the most relevant sections from an article's full text to be cognizant of token size and context windows.
    Does a case-sensitive check to see which of the section titles provided of a given article best match the required section titles.
    This function is only used if the article's full text is available directly in PubMed.

    Parameters:
    - list_of_strings (list): A list of all of an article's section titles to search through.
    - required_titles (list): A list of titles that are deemed to be the most relevant and helpful to include.

    Returns:
    - sections_to_pull (list): A list of matched section titles.
    """
    # Convert all strings in the list to lowercase and keep original strings in a dictionary for lookup
    lower_to_original = {title.lower(): title for title in list_of_strings}

    # Check if all required titles are present (case-insensitively) in the list
    all_titles_present = all(title.lower() in lower_to_original for title in required_titles)

    if all_titles_present:
        # If all required titles are present, collect the matched titles from the list
        sections_to_pull = [lower_to_original[title.lower()] for title in required_titles if title.lower() in lower_to_original]
        return sections_to_pull
    else:
        ### Identify the most important columns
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

        # Split the text into lines
        lines = relevant_sections.split('\n')

        # Create a list to hold distinct values
        sections_to_pull = []

        # Iterate over each line
        for line in lines:
            # Check if line contains ':'
            if ':' in line:
                # Split the line at ':' and strip whitespace from the result
                value = line.split(':', 1)[1].strip()
                # Process and add the values
                # Split the value by '|' and strip whitespace
                split_values = [val.strip() for val in value.split('|')]
                # Add each trimmed value to the set of distinct values
                for val in split_values:
                    if val not in sections_to_pull:
                        sections_to_pull.append(val)

        return sections_to_pull

def relevant_sections_capture(article_text):
  """
  Identify the most relevant and helpful sections within an article's full text.
  This function is only used if the article's full text is available directly in PubMed.

  Parameters:
  - article_text (dict): A dictionary with section headers as keys and their text as values.

  Returns:
  - true_sections_to_pull (list): A list of the matched sections and their exact titles within the article so we can pull in only that text.
  """
  available_cols = article_text.keys()
  sections_of_interest = ["Abstract", "Background", "Results", "Conclusions", "Discussion", "Methods", "Source of Funding", "Conflicts of Interest", "Table", "References"]
  relevant_sections_identified = section_match(available_cols, sections_of_interest)
  true_sections_to_pull = [element for element in relevant_sections_identified if element in available_cols and "None" not in element]
  return true_sections_to_pull


def get_full_text_pubmed(article_json):
  """
  Captures all text and tables from an article's full text, then cleans it up to only show the most relevant and helpful sections.

  Parameters:
  - article_json (dict): A dictionary with article information.

  Returns:
  - article_content (str): The cleaned up version of the article's full text.
  """
  url = "https://www.ncbi.nlm.nih.gov/pmc/articles/" + article_json['PMCID'] + '/'
  headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
  response = requests.get(url, headers=headers)

  soup = BeautifulSoup(response.content, 'html.parser')
  sections_dict = text_dictionary(soup)
  tables_dict = table_dictionary(soup)
  full_text_article = sections_dict | tables_dict

  sections_to_pull = relevant_sections_capture(sections_dict)

  concat_sections = ""

  for i in range(len(sections_to_pull)):
    title_str = sections_to_pull[i]
    if title_str == 'References':
      text_str = str(sections_dict[title_str])
      section_cleaned = '[' + title_str + '] ' + text_str
    else:
      text_str = sections_dict[title_str]['text']
      subsection_str = str(sections_dict[title_str]['subsections'])
      section_cleaned = '[' + title_str + '] ' + text_str + ' ' + str(subsection_str)
    concat_sections += section_cleaned

  article_content = concat_sections + ' ' + str(tables_dict)
  return article_content

#@title rank_links_by_preference
def rank_links_by_preference(links_dict, preferred_sources):
    """
    Searches through the links dictionary to find and return the URL
    associated with the highest priority source available based on substring matching.

    Parameters:
    - links_dict (dict): A dictionary with full-text sources as keys and URLs as values.
    - preferred_sources (list): A list of full-text sources in order of preference.

    Returns:
    - The URL of the highest priority source found, or None if none found.
    """
    for preferred_source in preferred_sources:
        for key in links_dict.keys():
            if preferred_source.lower() in key.lower():  # Case-insensitive matching
                return links_dict[key]
    return None

#@title get_preferred_link
def get_preferred_link(url):
  """
  Grabs the link of the full-text source based on ranked preference.

  Parameters:
  - url (str): The URL of the PubMed article.

  Returns:
  - preferred_link (str): The URL of the highest priority source found, or None if none found.
  """
  links_dict = all_full_text_options(url)
  preferred_sources = ["Elsevier", "Springer", "JAMA", "Silverchair Information Systems", "Wiley",  "MDPI", "Taylor & Francis", "Cambridge University Press"]

  # Call the function with the dictionary and the list of preferred sources
  preferred_link = rank_links_by_preference(links_dict, preferred_sources)
  return preferred_link

#@title Full Article Text - Elsevier
def extract_pii(url):
  """
  Extracts the PII from a given URL that contains 'pii/' followed by the PII.

  Parameters:
  - url (str): The URL of the full-text Elsevier article.

  Returns:
  - str: The extracted PII or an empty string if PII is not found.
  """
  # Use regular expression to find the PII in the URL
  match = re.search(r'/pii/([^/]+)', url)
  if match:
      # Return the PII if found
      return match.group(1)
  else:
      # Return None if no PII is found in the URL
      return None

def get_full_text_elsevier(pii):
  """
  Fetches the full text of an article from Elsevier's API given a PII.
  Note that you will need your own Elsevier API token to access this method.

  Parameters:
  - pii (str): The PII of the article.

  Returns:
  - (json) The full text of the article if successful, else an error message.
  """
  api_key = os.getenv('ELSEVIER_API_KEY')
  if not api_key:
      raise ValueError("API key is not set in the environment variables.")

  url = f"https://api.elsevier.com/content/article/pii/{pii}"
  headers = {
        "X-ELS-APIKey": api_key,
        "Accept": "application/json"
  }

  response = requests.get(url, headers=headers)

  if response.status_code == 200:
      return response.json()  # Returns the full article text in JSON format
  else:
      return response.status_code, response.text  # Returns the error status and message

#@title Full Article Text - Springer
def extract_doi_springer(url):
    """
    Extracts the DOI from a Springer article's URL.

    Parameters:
    - url (str): The URL of the full-text Springer article.

    Returns:
    - doi (str): The extracted DOI or an error message if DOI cannot be found.
    """
    # Define the base part of the Springer URL that precedes the DOI
    base_url = "https://link.springer.com/article/"

    # Extract the DOI by splitting the URL on the base URL and taking the latter part
    doi = url.split(base_url)[-1]
    return doi


def get_full_text_springer(url):
    """
    Fetches the full text PDF of a Springer article.
    Note that you will need your own Springer API token to access this method.

    Parameters:
    - doi (str): The DOI of the article.
    - api_key (str): Your Springer API key.

    Returns:
    - text (str): The extracted PDF content as text. If the download fails, it will show an error message.
    """
    # Retrieve the API key from the environment variable
    api_key = os.getenv('SPRINGER_API_KEY')
    doi = extract_doi_springer(url)
    if not api_key:
        return {"error": "API key is not set in the environment variables"}

    # URL to the Springer API endpoint for accessing article metadata
    url = f"https://link.springer.com/content/pdf/{doi}.pdf"

    # Custom headers for the request, including your API key
    headers = {
        'Accept': 'application/pdf',
        'X-API-Key': api_key
    }

    # Make the request for the full text PDF
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        # Attempt to convert the PDF content to text using PyMuPDF
        try:
            # Load PDF from bytes
            document = fitz.open("pdf", response.content)
            text = ""
            # Extract text from each page
            for page in document:
                text += page.get_text()
            document.close()
            return text
        except Exception as e:
            return {"error": "Failed to convert PDF to text", "message": str(e)}
    else:
        # Return an error with the status code
        return {"error": "Failed to fetch full text", "status_code": response.status_code}

#@title Full Article Text - JAMA
def get_full_text_jama(url):
    """
    Fetches and parses all text from the provided URL of a JAMA article, including paragraphs and headers.

    Parameters:
    - url (str): The URL of the full-text JAMA article.

    Returns:
    - article_text (str): All extracted text from the article, including headers and paragraphs.
    """
    # Headers to mimic a browser visit
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'}

    # Send a GET request to the URL with the headers
    response = requests.get(url, headers=headers)

    # Check if the request was successful
    if response.status_code == 200:
        # Parse the content using BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')

        # Find all text within paragraph and header tags
        content_tags = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'])

        # Extract text from each tag and combine into a single string, ensuring order is preserved
        article_text = '\n'.join(tag.text for tag in content_tags)

        return article_text
    else:
        return "Failed to retrieve the webpage. Status code: {}".format(response.status_code)

#@title Full Article Text - Wiley
def extract_doi_wiley(url):
    """
    Extracts the DOI from a given Wiley URL that contains 'doi/' followed by the DOI.

    Parameters:
    - url (str): The Wiley URL containing the DOI.

    Returns:
    - doi (str): The extracted DOI of the article. If DOI is not found, it returns an empty string.
    """
    # Check if 'doi/' is part of the URL
    if 'doi/' in url:
        # Split the URL at 'doi/' and return the part after it
        try:
            return url.split('doi/')[1]
        except IndexError:
            return ""  # Return empty string if 'doi/' is at the end with no DOI after
    else:
        return ""  # Return empty string if 'doi/' is not in the URL


def get_full_text_wiley(url):
    """
    Fetches the full text of an article from Wiley's API given a DOI.
    Note that you will need your own Wiley API token to access this method.

    Parameters:
    - url (str): The Wiley URL containing the DOI.

    Returns:
    - text (str): The full text of the article. If unsuccessful, it returns an error message.
    """
    # URL encoding the DOI as it appears in the example URL format
    doi = extract_doi_wiley(url)
    encoded_doi = requests.utils.quote(doi)
    wiley_url = f"https://api.wiley.com/onlinelibrary/tdm/v1/articles/{encoded_doi}"
    client_token = os.getenv('WILEY_CLIENT_TOKEN')

    headers = {
        'Wiley-TDM-Client-Token': client_token,
        'Accept': 'application/pdf'  # Assuming PDF is the required format; adjust if XML or others needed
    }

    # Making the GET request
    response = requests.get(wiley_url, headers=headers, allow_redirects=True)

    # Check if the request was successful
    if response.status_code == 200:
        document = fitz.open("pdf", response.content)
        text = ""
        # Extract text from each page and clean it up
        for page in document:
            page_text = page.get_text("text")
            cleaned_text = " ".join(line.strip() for line in page_text.splitlines())
            text += cleaned_text + " "
        document.close()
        return text
    else:
        return f"Failed to retrieve full text. Status code: {response.status_code}, Message: {response.text}"

#@title process_article
def process_article(article):
  """
  Create the article JSON that includes the following information:
  - title
  - publication_type
  - url
  - abstract
  - is_relevant
  - citation
  - PMID
  - PMCID
  - full_text
  - reliability analysis

  Full-text article will be pulled in if it is available via PubMed, Elsevier, Springer, JAMA, and Wiley. Otherwise, the abstract is used.
  The reliability analysis pulls various attributes from the paper that can be used to deduce the strength of the article's claim.
  This is the helper function for ThreadPoolExecutor.

  Parameters:
  - article (dict): A dictionary containing the article data.

  Returns:
  - article_json (dict): A dictionary containing the article information.
  """

  try:
    ### Retrieve the abstract ###
    abstract = article["MedlineCitation"]["Article"]["Abstract"]["AbstractText"]


    ### Clean-Up Abstract ###
    reconstructed_abstract = ""
    for element in abstract:
        label = element.attributes.get("Label", "")
        if reconstructed_abstract:
          reconstructed_abstract += "\n\n"
        if label:
          reconstructed_abstract += f"{label}:\n"
        reconstructed_abstract += str(element)

    ### Citation ###
    citation = generate_ama_citation(article)


    ### Article JSON ###
    title = article["MedlineCitation"]["Article"]["ArticleTitle"]
    url = (f"https://pubmed.ncbi.nlm.nih.gov/"
              f"{article['MedlineCitation']['PMID']}/")

    types_html = article['MedlineCitation']['Article']['PublicationTypeList']
    publication_types = []
    for pub_type in types_html:
      publication_types.append(str(pub_type))

    pmc_id = next((element for element in article['PubmedData']['ArticleIdList'] if element.attributes.get('IdType') == 'pmc'), None)

    article_json =  {
                      "title": title,
                      "publication_type": publication_types,
                      "url": url,
                      "abstract": reconstructed_abstract,
                      "is_relevant": True,
                      "citation": citation,
                      "PMID": str(article['MedlineCitation']['PMID']),
                      "PMCID": str(pmc_id)
                    }

    preferred_link = get_preferred_link(article_json['url'])

    ### Bring in Full Text, if PMC text Available ###
        ### Bring in Full Text, if PMC text Available ###
    if (article_json['PMCID'] != None) & (article_json['PMCID'] != "None"):
      article_content = get_full_text_pubmed(article_json)
      article_json["full_text"] = True
    elif preferred_link and "elsevier" in preferred_link:
      pii = extract_pii(preferred_link)
      article_data_json = get_full_text_elsevier(pii)
      if 'full-text-retrieval-response' in article_data_json and 'coredata' in article_data_json['full-text-retrieval-response']:
        if (article_data_json['full-text-retrieval-response']['coredata']['openaccess'] == 1) | (article_data_json['full-text-retrieval-response']['coredata']['openaccess'] == '1'):
          article_content = clean_extracted_text(str(article_data_json['full-text-retrieval-response']['originalText']))
          article_json["full_text"] = True
        else:
          article_content = article_json['abstract']
          article_json["full_text"] = False
      else:
        article_content = article_json['abstract'] 
        article_json["full_text"] = False
    elif preferred_link and "springer" in preferred_link:
      try:
        article_content = clean_extracted_text(str(get_full_text_springer(preferred_link)))
        article_json["full_text"] = True
      except:
        article_content = article_json['abstract']
    elif preferred_link and "jamanetwork" in preferred_link:
      try:
        article_content = clean_extracted_text(str(get_full_text_jama(preferred_link)))
        article_json["full_text"] = True
      except:
        article_content = article_json['abstract']
    elif preferred_link and "wiley" in preferred_link:
      try:
        article_content = clean_extracted_text(str(get_full_text_wiley(preferred_link)))
        article_json["full_text"] = True
      except:
        article_content = article_json['abstract']
    else:
      article_content = article_json['abstract']
      article_json["full_text"] = False

    if len(article_content) > 1048576:
      article_content = article_content[:1044000]

    ### Summarize only the relevant articles and assess strength of work ###
    study_types = set(['Adaptive Clinical Trial',
                    'Case Reports',
                    'Clinical Study',
                    'Clinical Trial',
                    'Clinical Trial Protocol',
                    'Clinical Trial, Phase I',
                    'Clinical Trial, Phase II',
                    'Clinical Trial, Phase III',
                    'Clinical Trial, Phase IV',
                    'Clinical Trial, Veterinary',
                    'Comparative Study',
                    'Controlled Clinical Trial',
                    'Equivalence Trial',
                    'Evaluation Study',
                    # 'Journal Article',
                    'Multicenter Study',
                    'Observational Study',
                    'Observational Study, Veterinary',
                    'Pragmatic Clinical Trial',
                    'Preprint',
                    'Published Erratum',
                    'Randomized Controlled Trial',
                    'Randomized Controlled Trial, Veterinary',
                    'Technical Report',
                    'Twin Study',
                    'Validation Study'])

    article_type = set(article_json['publication_type'])

    if article_type.isdisjoint(study_types):
      # review type paper
      system_prompt_summarize = REVIEW_SUMMARY_PROMPT
    else:
      # study type paper
      system_prompt_summarize = STUDY_SUMMARY_PROMPT

    reliability_analysis_response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages = [
            {
                "role": "system",
                "content": system_prompt_summarize
            },
            {
                "role": "user",
                "content": f"Paper: {article_content}"
            }
        ],
        temperature=0.6,
        top_p=1
    )

    # Extract the generated summary
    answer_summary = reliability_analysis_response.choices[0].message.content
    article_json["summary"] = answer_summary

    return article_json
  except KeyError:
    print("No abstract provided")
    
"""### Reliability Analysis"""

#@title process_article_with_retry
def process_article_with_retry(article):
  """
  Include a retry decorator and buffer for the article processing function.

  Parameters:
  - article (dict): A dictionary containing the article data.

  Returns:
  - article_json (dict): A dictionary containing the article information.
  """
  try:
      return process_article(article)
  except Exception as e:
      print("Error processing article:", e, "- waiting 10 secs")
      time.sleep(10)
      print("Trying again")
      return process_article(article)


def concurrent_article_processing(articles_to_process):
  """
  Concurrent article processing using ThreadPoolExecutor.

  Parameters:
  - articles_to_process (list): A list of articles to process.

  Returns:
  - relevant_article_summaries (list): A list of relevant article summaries.
  """
  relevant_article_summaries = []

  with ThreadPoolExecutor(max_workers=8) as executor:
      futures = [executor.submit(process_article_with_retry, article) for article in articles_to_process]
      for future in as_completed(futures):
          try:
              result = future.result()
              relevant_article_summaries.append(result)
              print(result)
              print('-----------------------------------------------------------')
          except Exception as e:
              print("Error processing article:", e)
  return relevant_article_summaries


def calculate_token_count(text: str, model: str = "gpt-4-turbo") -> int:
    """Calculate the number of tokens in a text string."""
    encoder = tiktoken.encoding_for_model(model)
    return len(encoder.encode(text))

def calculate_relevance_score(text: str, query: str, vectorizer) -> float:
    """Calculate relevance score using TF-IDF and cosine similarity."""
    vectors = vectorizer.transform([text, query])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])
    return float(similarity[0][0])

#Interim function to trim the list of relevant articles to fit within the token limit based on relevance to the user query.
def trim_relevant_articles_by_token_limit(all_relevant_articles, user_query, max_tokens: int = 100000):
    """
    Trim the list of relevant articles to fit within the token limit based on relevance to the user query.
    """
    # Convert articles to string for token counting
    article_strings = [json.dumps(article) for article in all_relevant_articles]
    
    # Initial token count with just the user query
    current_tokens = calculate_token_count(user_query)

    # Check total token count if we include everything
    total_tokens = calculate_token_count(" ".join(article_strings) + user_query)
    if total_tokens <= max_tokens:
        return all_relevant_articles

    # Fit TF-IDF vectorizer
    vectorizer = TfidfVectorizer()
    vectorizer.fit(article_strings + [user_query])
    
    # Score articles by relevance to user query
    article_scores = [
        (article, calculate_relevance_score(json.dumps(article), user_query, vectorizer))
        for article in all_relevant_articles
    ]

    # Sort articles by score (most relevant first)
    article_scores.sort(key=lambda x: x[1], reverse=True)

    # Select articles while staying within token limit
    selected_articles = []
    for article, score in article_scores:
        article_token_count = calculate_token_count(json.dumps(article))
        if current_tokens + article_token_count <= max_tokens:
            selected_articles.append(article)
            current_tokens += article_token_count
        else:
            break

    return selected_articles

"""## Step5. Final Output"""

def generate_final_response(all_relevant_articles, query):
    """
    Generate the final response to the user's question based on the strongest level of evidence in the provided article summaries.

    Parameters:
    - all_relevant_articles (list): List of all relevant article summaries.
    - query (str): User's question.

    Returns:
    - final_output (str): Final response to the user question.
    """

    # Format the system prompt with examples
    # system_prompt_response = FINAL_RESPONSE_PROMPT.format(
    #     example_1_question=EXAMPLE_1_QUESTION,
    #     example_1_response=EXAMPLE_1_RESPONSE,
    #     example_2_question=EXAMPLE_2_QUESTION,
    #     example_2_response=EXAMPLE_2_RESPONSE
    # )
    system_prompt_response = FINAL_RESPONSE_PROMPT

    # Human prompt for OpenAI
    human_prompt_response = f"""
    Evidence and Claims: {all_relevant_articles}
    User Question: {query}
    """

    # Generate response from OpenAI API
    output_response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": system_prompt_response},
            {"role": "user", "content": human_prompt_response}
        ],
        temperature=0.5,
        top_p=1
    )

    # Extract response content
    output = output_response.choices[0].message.content
    final_output = f"{output}\n\n{DISCLAIMER_TEXT}"
    
    return final_output


"""### Write Final Output to Database"""

def split_end_output(end_output: str):
  """
  Splits the end output into main response and citations.

  Parameters:
    - end_output (str): The end output to be split.

  Returns:
    - main_response (str): The main response part of the end output.
  """
#  Old code
#    pattern = r"(\#*\s*\*\*References\*\*:|\#*\s*References:|\#*\s*References\b|\#*\s*Reference:|\#*\s*Reference\b)(.*?)(\w+Nerd is)"
#  New code
  pattern = r"(\#*\s*\**References\**:|\#*\s*Reference\**:|\#*\s*References\b|\#*\s*Reference\b|References|Reference)(.*?)(\*\*Disclaimer\*\*:|\n\n\*\*Disclaimer\*\*|Disclaimer:|\n\nDisclaimer)"
  
  match = re.search(pattern, end_output, re.DOTALL)
  if match:
      print(match.group(2).strip()) 
      main_response = end_output[:match.start()].strip()
      citations_section = match.group(2).strip()
      if citations_section:
        citations = re.split(r'\n{1,2}', citations_section.strip())
      else:
        citations = []
  else:
      main_response = end_output.strip()
      citations_section = None
      citations = []
  return main_response, citations

def clean_citation(citation: str):
  """
  Removes the citation number from the citation.

  Parameters:
    - citation (str): The citation to be cleaned.

  Returns:
    - cleaned_citation (str): The cleaned citation.
  """
  # Remove the citation number (e.g., [1]) from the citation
  cleaned_citation = re.sub(r'^\[\d+\]\s*', '', str(citation)).strip()
  return cleaned_citation

def parse_str(input_string: str) -> str:
  """
  Clean string by removing double periods and unnecessary semicolons and parentheses.

  Parameters:
    - input_string (str): The input string to be cleaned.

  Returns:
    - cleaned_string (str): The cleaned string.
  """
  # Replace double periods with a single period
  cleaned_string = input_string.replace("..", ".")

  # Remove unnecessary semicolons and empty parentheses
  cleaned_string = re.sub(r';\s*', ' ', cleaned_string)
  cleaned_string = re.sub(r'\(\s*\)', '', cleaned_string)

  # Remove extra spaces that may result from the above replacements
  cleaned_string = re.sub(r'\s+', ' ', cleaned_string).strip()
  return cleaned_string

def collect_referenced_articles(json_data, final_output):
    """
    Extracts references from final_output and returns corresponding JSON objects in order
    
    Args:
        final_output (str): The formatted output containing references
        json_data (list): List of article JSON objects
        
    Returns:
        list: List of matched articles with specified fields
    """
    
    # Extract references section from final_output
    references_section = ""
    if "References:" in final_output:
        references_section = final_output.split("References:")[1].split("**Disclaimer:**")[0].strip()
    
    # Parse individual references
    reference_lines = []
    for line in references_section.split('\n'):
        line = line.strip()
        if line and line.startswith('[') and ']' in line:
            reference_lines.append(line)
    
    matched_articles = []
    
    for ref_line in reference_lines:
        print(f"Processing reference: {ref_line}")
        
        # Extract title from reference (text between quotes)
        title_match = re.search(r'"([^"]+)"', ref_line)
        if not title_match:
            print(f"Could not parse title from: {ref_line}\n")
            continue
            
        reference_title = title_match.group(1).strip()
        print(f"Extracted title: {reference_title}")
        
        # Find matching JSON object by title
        found_article = None
        best_match_score = 0
        
        for article in json_data:
            article_title = article.get('title', '').strip()
            if not article_title:
                continue
                
            # Calculate similarity between titles
            # Method 1: Exact match (case insensitive)
            if reference_title.lower() == article_title.lower():
                found_article = article
                best_match_score = 100
                break
            
            # Method 2: Check if reference title is contained in article title or vice versa
            elif (reference_title.lower() in article_title.lower() or 
                  article_title.lower() in reference_title.lower()):
                # Calculate a rough similarity score based on length ratio
                similarity = min(len(reference_title), len(article_title)) / max(len(reference_title), len(article_title))
                if similarity > best_match_score:
                    best_match_score = similarity
                    found_article = article
        
        if found_article and best_match_score > 0.7:  # Threshold for accepting a match
            print(f"✅ MATCHED: {found_article.get('title', 'N/A')[:50]}...")
            
            # Create cleaned article object with only specified fields
            cleaned_article = {
                "title": found_article.get('title', ''),
                "url": found_article.get('url', ''),
                "abstract": found_article.get('abstract', ''),
                "author_name": found_article.get('author_name', ''),
                "summary": found_article.get('summary', ''),
                "id": found_article.get('id', ''),
                "doi": found_article.get('doi', ''),
                "date": found_article.get('date', ''),
                "journal": found_article.get('journal', '')
            }
            matched_articles.append(cleaned_article)
        else:
            print(f"❌ NO MATCH FOUND for title: {reference_title}")
            if found_article:
                print(f"Best candidate: {found_article.get('title', 'N/A')} (Score: {best_match_score:.2f})")
        
        print()
    
    return matched_articles
def normalize_citation(citation):
    # Remove the citation number at the beginning, if present
    citation = re.sub(r'^\s*\[?\d+\.?\]?\s*', '', str(citation))

    # Remove "et al." before removing other punctuation
    citation = re.sub(r'\bet\s+al\b\.?', '', str(citation), flags=re.IGNORECASE)

    # Remove all punctuation and convert to lowercase
    citation = re.sub(r'[^\w\s]', '', str(citation).lower())

    # Remove extra whitespace
    citation = ' '.join(str(citation).split())

    return citation

def match_citations_with_articles(citations, articles):
  """
  Match citations with articles based on the cleaned citation.

  Parameters:
    - citations (list): List of citations.
    - articles (list): List of articles.

  Returns:
    - citation_dict (dict): Dictionary of matched citations with articles.
  """
  citation_dict = {}

  # Create a dictionary of articles keyed by a normalized version of their citation
  article_dict = {normalize_citation(article.get("citation") or article.get("Citation", "")): article for article in articles}
  for citation in citations:
        normalized_citation = normalize_citation(citation)
        citation_slice = normalized_citation[10:20]  # Extract the slice

        for article_citation in article_dict:
            if citation_slice in article_citation:
                article = article_dict[article_citation]
                citation_dict[citation] = {
                    "PMID": article["PMID"],
                    "PMCID": article["PMCID"],
                    "URL": article["url"],
                    "Summary": article["summary"]
                }
                break  # Stop searching once a match is found
  return citation_dict
  
  

# Function to recursively replace the invalid values with "Not Available"
def replace_invalid_values(obj):
    if isinstance(obj, dict):  # If the object is a dictionary
        return {key: replace_invalid_values(value) for key, value in obj.items()}
    elif isinstance(obj, list):  # If the object is a list
        return [replace_invalid_values(item) for item in obj]
    elif isinstance(obj, str):  # If it's a string
        if obj.lower() == "none" or obj == "null" or obj == "NaN" or obj == "nan":
            return "Not Detected"
    elif isinstance(obj, float) and (math.isnan(obj)):  # If it's NaN
        return "Not Detected"
    elif obj is None:  # If it's None
        return "Not Detected"
    return obj  # Otherwise, return the value unchanged



def generate_code_from_content(article_content: str, type: str):
    """
    Generates a summary of an article using OpenAI's GPT-4 model.
    
    Parameters:
    - article_content (str): The content of the article to summarize
    
    Returns:
    - str: The generated summary of the article
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4-turbo",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt_function_generator_list_search if type == "list_search" else system_prompt_function_generator_id_search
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




def generate_prompt_from_content(article_content: str, prompt_type: str):
    """
    Generates a prompt based on the article content and specified prompt type.
    
    Parameters:
    - article_content (str): The content of the article to generate a prompt from
    - prompt_type (str): The type of prompt to generate. Can be one of:
        - "final_response": For generating final response to user query
        - "relevant_sections": For identifying relevant sections in articles
        - "study_summary": For summarizing study-type articles
        - "review_summary": For summarizing review-type articles
        - "question_validity": For determining if a question is valid
        - "general_query": For generating general PubMed queries
        - "query_contention": For generating queries around points of contention
        - "relevance": For determining article relevance
        - "article_type": For determining if article is study or review
        - "abstract": For extracting structured abstract details
    
    Returns:
    - str: The generated prompt based on the content and type
    """
    try:
        # Select the appropriate prompt and example based on type
        if prompt_type == "abstract":
            system_prompt = ABSTRACT_EXTRACTION_PROMPT
            example_prompt = ABSTRACT_EXTRACTION_PROMPT_SAMPLE
        elif prompt_type == "study_summary":
            system_prompt = STUDY_SUMMARY_PROMPT
            example_prompt = STUDY_SUMMARY_PROMPT_SAMPLE
        elif prompt_type == "review_summary":
            system_prompt = REVIEW_SUMMARY_PROMPT
            example_prompt = REVIEW_SUMMARY_PROMPT_SAMPLE
        elif prompt_type == "relevance":
            system_prompt = RELEVANCE_CLASSIFIER_PROMPT
            example_prompt = RELEVANCE_CLASSIFIER_PROMPT_SAMPLE
        elif prompt_type == "article_type":
            system_prompt = ARTICLE_TYPE_PROMPT
            example_prompt = ARTICLE_TYPE_PROMPT_SAMPLE
        elif prompt_type == "final_response":
            system_prompt = FINAL_RESPONSE_PROMPT
            example_prompt = FINAL_RESPONSE_PROMPT_SAMPLE
        elif prompt_type == "relevant_sections":
            system_prompt = RELEVANT_SECTIONS_PROMPT
            example_prompt = RELEVANT_SECTIONS_PROMPT_SAMPLE
        elif prompt_type == "question_validity":
            system_prompt = DETERMINE_QUESTION_VALIDITY_PROMPT
            example_prompt = DETERMINE_QUESTION_VALIDITY_PROMPT_SAMPLE
        elif prompt_type == "general_query":
            system_prompt = GENERAL_QUERY_PROMPT
            example_prompt = GENERAL_QUERY_PROMPT_SAMPLE
        elif prompt_type == "query_contention":
            system_prompt = QUERY_CONTENTION_PROMPT
            example_prompt = QUERY_CONTENTION_PROMPT_SAMPLE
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

