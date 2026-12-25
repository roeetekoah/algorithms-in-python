import math

from files_handling import load_from_json, NEW_LINE
from general import sort_dict_by_value

WHITESPACE = ' '


class WordException(Exception):
    """
    An exception that represents errors to handle with the words_count dictionary or a query performed on words_count
    """
    def __init__(self, msg, errors):
        super().__init__(msg)
        self.errors = errors


class QueryException(Exception):
    """
    An exception that represents errors to handle with invalid queries
    """
    def __init__(self, msg, errors):
        super().__init__(msg)
        self.errors = errors


class Query:
    """
    A class that represents a single query to perform
    """
    def __init__(self, query: str, rankings_file: str, word_count_file: str, max_results: int):
        self.query_words = query.split()
        if len(self.query_words) == 0:
            raise QueryException("empty query", 0)

        self.rankings = load_from_json(rankings_file)
        self.word_count = load_from_json(word_count_file)
        if len(self.word_count.keys()) == 0:
            raise WordException("word count is empty", 0)

        self.max_results = max_results

        self.rankings = sort_dict_by_value(self.rankings)
        self.filter_by_query()
        self.filter_by_score()

        self.scores = {}
        self.calculate_scores()
        self.scores = sort_dict_by_value(self.scores)

    def check_page_for_query(self, pagename):
        """
        Checks whether all the query words are present in a given page by its pagename
        :param pagename: The pagename of the page to inspect
        :return: True if all the query words are in the page, False otherwise
        """
        for query_word in self.query_words:
            if pagename in self.word_count.get(query_word, {}):
                continue

            return False

        return True

    def filter_by_query(self):
        """
        Filters out of 'self.rankings' every page that does not include all query words
        """
        self.rankings = {pagename: rank for pagename, rank in self.rankings.items()
                         if self.check_page_for_query(pagename)}

    def filter_by_score(self):
        """
        This function filters all rankings that are below the threshold
        """
        up_to = min(self.max_results, len(self.rankings))
        self.rankings = {pagename: rank for ind, (pagename, rank) in enumerate(self.rankings.items()) if ind < up_to}

    def check_word(self, pagename: str, word: str) -> bool:
        """
        This function checks whether a given word can be queried on a given pagename
        :param pagename: The pagename of the page
        :param word: The word to inspect the validity of
        :return: True if the word is ok to query, False otherwise
        """
        if word not in self.word_count.keys():
            raise WordException(f"Query word '{word}' not found in words_count dict.", 0)

        if pagename not in self.word_count[word].keys():
            return False

        return True

    def query_score(self, pagename: str):
        """
        Queries a page and returns its score
        :param pagename: The pagename of the page to query
        :return: The page's query score
        """
        min_count = math.inf
        for query_word in self.query_words:
            if not self.check_word(pagename, query_word) or min_count <= self.word_count[query_word][pagename]:
                continue

            min_count = self.word_count[query_word][pagename]

        return -min_count if min_count == math.inf else min_count

    def calculate_score(self, pagename, rank):
        """
        Calculate the overall score of a given page
        :param pagename: The pagename of the page to score
        :param rank: The page's rank from the ranked crawl
        :return: The page's overall score
        """
        return self.query_score(pagename) * rank

    def calculate_scores(self):
        """
        Calculates the overall score of all pages according to their query score and rank
        """
        for pagename, rank in self.rankings.items():
            score = self.calculate_score(pagename, rank)
            if score <= 0.0:
                continue

            self.scores[pagename] = score

    def get_results(self):
        """
        Creates a string of the query's results
        :return:
        """
        results = ""

        if not self.query_words:
            return results

        for pagename, score in self.scores.items():
            results += f"{pagename} {score}{NEW_LINE}"

        return results




def search(query_string: str, rankings_file: str, word_count_file: str, max_results: int) -> None:
    """
    Oversees the entirety of the search command. Performs the query, and prints the results
    :param query_string: A string representing the query to perform
    :param rankings_file: The path to the file containing all the page's rankings'
    :param word_count_file: The path to the file containing the words count in each file
    :param max_results: Maximum number of results to print to stdout
    """
    try:
        query = Query(query_string, rankings_file, word_count_file, max_results)
        results = query.get_results()

        if not results:
            return

        print(results, end='')
        return

    except (WordException, QueryException):
        return
