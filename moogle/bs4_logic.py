from bs4 import BeautifulSoup
from http_handling import get_page_content

from typing import List, Any

HTML_PARSER = 'html.parser'


A_HREF_TAG = 'a'
HREF_ATTR = 'href'
P_TAG = 'p'

WHITESPACE = ' '


class HtmlPage:
    """
    A class that parses an HTML page by a given list and extends all the possible operations on it
    """
    def __init__(self, url: str):
        content = get_page_content(url)
        self.soup = BeautifulSoup(content, HTML_PARSER)

    def get_p_tags_text(self):
        """
        Returns a string with the text from every single paragraph in the page, joined by a whitespace
        """
        p_tags = self.soup.find_all(P_TAG)
        return WHITESPACE.join([p_tag.text for p_tag in p_tags])

    def get_all_hrefs(self):
        """
        Returns a list of all the 'a href' tags in the page
        :return:
        """
        p_tags = self.soup.find_all(P_TAG)

        hrefs = []
        for p_tag in p_tags:
            hrefs += p_tag.find_all(A_HREF_TAG, href=True)

        return hrefs

    @staticmethod
    def count_link(hrefs: List[Any], target: str) -> int:
        """
        Given a list of 'a href' tags, the function counts the number of occurrences of the target href are in the list
        :param hrefs: A list of 'a href' tags
        :param target: The target to count in the list
        :return: Number of occurrences of 'target' in the list's tags' hrefs attributes
        """
        return sum([1 if tag.get(HREF_ATTR) == target else 0 for tag in hrefs])
