import os
from helper_functions import *

from newsapi import NewsApiClient

def collect_articles(query_list):
    """
    Fetches and aggregates news articles based on provided queries using the NewsAPI.
    Returns a list of article dictionaries.

    Parameters:
    - query_list (list): List of queries for fetching news articles

    Returns:
    - articles_collected (list): List of dictionaries containing article data
    """
    api_key = os.getenv('NEWS_API_KEY')
    print(api_key)
    newsapi = NewsApiClient(api_key=api_key)
    articles_collected = []
    seen_articles = set()

    for query in query_list:
        try:
            for page in range(1, 6):  # Iterate through pages 1 to 5
                all_articles = exponential_backoff(newsapi.get_everything, 
                                                   q=query,
                                                   language='en',
                                                   sort_by='relevancy',
                                                   page=page)
                articles = all_articles.get('articles', [])
                print(articles)
                for article in articles:
                    title = article['title']
                    if title not in seen_articles:
                        articles_collected.append({
                            'title': title,
                            'description': article.get('description'),
                            'url': article.get('url'),
                            'publishedAt': article.get('publishedAt'),
                            'source': article.get('source', {}).get('name')
                        })
                        seen_articles.add(title)
        except Exception as e:
            print(f"Error collecting articles for query '{query}': {str(e)}")
            continue

    return articles_collected