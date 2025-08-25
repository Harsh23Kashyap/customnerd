import re
import os
from bs4 import BeautifulSoup
from helper_functions import *
import requests

def collect_articles(query_list, article_counter=10):
    """
    Fetches and aggregates Wikipedia articles based on provided queries.
    Returns up to 10 most relevant article summaries and full texts.
    """

    def parse_query(query):
        subqueries = set()

        # Split OR groups
        or_groups = re.split(r'\bOR\b', query, flags=re.IGNORECASE)

        for group in or_groups:
            # Inside each OR group, find first quoted phrase (entity)
            match = re.search(r'"([^"]+)"', group)
            if match:
                subqueries.add(match.group(1).strip())
            else:
                # Fallback: extract capitalized multi-word phrase (naive entity guess)
                fallback = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b', group)
                if fallback:
                    subqueries.add(fallback[0])

        return subqueries



    # Clean and expand queries
    cleaned_queries = set()
    for query in query_list:
        cleaned_queries.update(parse_query(query))
    cleaned_queries = list(cleaned_queries)
    print("cleaned_queries")
    print(cleaned_queries)
    articles_collected = []
    seen_titles = set()

    def get_clean_title(search_term):
        url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "opensearch",
            "search": search_term,
            "limit": 1,
            "namespace": 0,
            "format": "json"
        }
        res = requests.get(url, params=params)
        if res.status_code == 200:
            suggestions = res.json()
            # Check if response has expected structure and contains titles
            if suggestions and len(suggestions) > 1 and suggestions[1] and len(suggestions[1]) > 0:
                return suggestions[1][0]  # Top suggestion title
        return search_term

    def get_wikipedia_text_data(term):
        title = get_clean_title(term)
        base = "https://en.wikipedia.org/api/rest_v1/page"
        data = {}
        summary_url = f"{base}/summary/{title.replace(' ', '_')}"
        res_summary = requests.get(summary_url)
        if res_summary.status_code == 200:
            js = res_summary.json()
            data["title"] = js.get("title")
            data["description"] = js.get("description")
            data["extract"] = js.get("extract")
            data["wiki_url"] = js.get("content_urls", {}).get("desktop", {}).get("page")
        else:
            print(f"❌ No summary found for {term}")
            return None

        # Get full text from HTML page
        html_url = f"{base}/html/{title.replace(' ', '_')}"
        res_html = requests.get(html_url)
        if res_html.status_code == 200:
            soup = BeautifulSoup(res_html.text, "html.parser")
            paragraphs = soup.find_all("p")
            full_text = "\n\n".join(p.get_text() for p in paragraphs if p.get_text().strip())
            data["full_text"] = full_text
        else:
            print(f"⚠️ Couldn't fetch full text for {title}")
            data["full_text"] = None

        return data

    for term in cleaned_queries:
        article_data = get_wikipedia_text_data(term)
        if article_data and article_data["title"] not in seen_titles:
            articles_collected.append(article_data)
            seen_titles.add(article_data["title"])

    return articles_collected[:article_counter]