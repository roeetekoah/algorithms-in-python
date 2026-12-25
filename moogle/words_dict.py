from bs4_logic import HtmlPage
from general import Dict, List
from http_handling import get_full_url
from files_handling import parse_index, save_to_json

NEW_LINE = '\n'
TAB = '\t'
WHITESPACE = ' '


def filter_words(words: List[str]) -> List[str]:
    """
    Given a list of words, filter all words that are not considered valid
    :param words:
    :return:
    """
    valid_words = []
    for word in words:
        if not word or word == '':
            continue

        valid_words.append(word)

    return valid_words


def get_page_words(content: str) -> List[str]:
    """
    Gets a list of all valid words contained in a string
    :param content:
    :return:
    """
    content = content.replace(NEW_LINE, WHITESPACE).replace(TAB, WHITESPACE)
    words = content.strip().split(WHITESPACE)
    return filter_words(words)


def count_words(words: List[str]) -> Dict[str, int]:
    """
    Counts the occurrences of every word in words
    :param words: A list of all words in a page (including repetitions)
    :return: A dictionary of the number of occurrences of every word in the page
    """
    words_count = {}

    for word in words:
        if word not in words_count.keys():
            words_count[word] = 1
            continue

        words_count[word] += 1

    return words_count


def get_words_dict(page: HtmlPage) -> Dict[str, int]:
    """
    Creates the words list for the given page, and returns the occurrences' dictionary of the words
    :param page: the page to perform the count on
    :return: A dictionary of the words count for page
    """
    content = page.get_p_tags_text()
    words = get_page_words(content)

    return count_words(words)


def invert_words_dict(words_by_page: Dict[str, Dict[str, int]]) -> dict[str, Dict[str, int]]:
    """
    Inverts the orders of words_by_page from words[pagename][word] to words[word][pagename]
    :param words_by_page: a dictionary of the count of each word by pagename
    :return: The inverted dictionary
    """
    inverted = {}
    for pagename, words in words_by_page.items():
        for word, count in words.items():
            if not word or word == '':
                continue

            if word in inverted.keys() and pagename in inverted[word].keys():
                inverted[word][pagename] += count
                continue

            elif word in inverted.keys():
                inverted[word][pagename] = count
                continue

            inverted[word] = {}
            inverted[word][pagename] = count

    return inverted


def words_dict(base_url: str, index_file: str, out_file: str):
    """
    Oversees the entirety of the words_dict command, and outputs the results to 'out_file' in the json format
    :param base_url: The base url of the website to prefix to the links in Index index
    :param index_file: The path to the index file containing all the links to count the words in
    :param out_file: The path for the output file
    """
    words_by_page = {}

    index = parse_index(index_file)
    for pagename in index:
        full_url = get_full_url(base_url, pagename)
        page = HtmlPage(full_url)
        words_by_page[pagename] = get_words_dict(page)

    page_by_words = invert_words_dict(words_by_page)
    save_to_json(out_file, page_by_words)
