import os
from helper_functions import *
from Bio import Entrez

def collect_articles(query_list):
  """
  Runs through each of the PubMed queries and aggregates the articles into a single list of lists, where each list element contains up to 10 of the most relevant articles per query.
  This nested list is then flattened and de-duplicated by PMID.

  Parameters:
  - query_list (list): List of up to 5 PubMed queries as outputted by the query_generation function.

  Returns:
  - deduplicated_articles_collected (list): A list of up to 50 dictionaries, where each dictionary represents an article and it's fetched information.
  """
  # list of lists, each list element contains the group of articles pulled per query
  articles_collected = []
  seen_pmids = set()

  for query in query_list:
      article_group = article_retrieval(query)
      if not article_group:
          continue

      for article in article_group:
          pmid = article['MedlineCitation']['PMID']
          if pmid not in seen_pmids:
              articles_collected.append(article)
              seen_pmids.add(pmid)

  return articles_collected