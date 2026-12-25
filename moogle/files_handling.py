from json import dump, load
from general import List
from typing import Dict

NEW_LINE = '\n'
EMPTY_CHR = ''
TAB = ''

INDEX_TYPE = List[str]


def validate_link(link: str) -> bool:
    """
    Given a link, this function will determine if it is valid for general moogle operations or not
    :param link: An str representing a link to a page
    :return: True if valid else False
    """
    if link.strip().replace(NEW_LINE, EMPTY_CHR).replace(TAB, EMPTY_CHR) != EMPTY_CHR:
        return True

    return False


def parse_index(path: str) -> INDEX_TYPE:
    """
    This function creates a list of type 'INDEX_TYPE', from the contents of an index file pointed to by path
    :param path: The path to the index file
    :return: A list of type 'INDEX_TYPE'
    """
    try:
        with open(path, encoding='utf-8') as f:
            content = f.read().strip(NEW_LINE)
            links = content.split(NEW_LINE)
            return list(filter(validate_link, links))

    except FileNotFoundError:
        return []


def save_to_json(path: str, content: Dict) -> None:
    """
    Saves a dictionary as a json file
    :param path: The path to the output file
    :param content: The dictionary to save
    """
    with open(path, 'w', encoding='utf-8') as out:
        dump(content, out)


def load_from_json(path: str) -> Dict:
    """
    Loads a dictionary from a json file
    :param path: The json file's path
    :return: A dictionary generated from the json file
    """
    try:
        with open(path, 'r', encoding='utf-8') as json:
            return load(json)
    except FileNotFoundError:
        return {}
