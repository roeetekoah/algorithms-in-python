from files_handling import parse_index, save_to_json, INDEX_TYPE
from http_handling import get_full_url
from bs4_logic import HtmlPage
from general import List, Dict, Any

TrafficDict = Dict[str, Dict[str, int]]

class NoLinksException(Exception):
    """
    An exception to raise if there are no links to crawl
    """
    def __init__(self, msg, errors):
        super().__init__(msg)
        self.errors = errors


def init_empty_traffic_dict(index: INDEX_TYPE) -> TrafficDict:
    """
    Initializes an empty traffic dictionary with all the pagenames from the index
    :param index: A list of all links to crawl
    :return: An empty traffic dictionary
    """
    return {pagename: {pagename: 0 for pagename in index} for pagename in index if pagename}


def validate_link(link_count: int) -> bool:
    """
    Given a link count, this function determines whether it should be included in traffic dict or not
    :param link_count: The number of links of the inspected link
    :return: True if valid else False
    """
    if link_count < 1:
        return False

    return True


def count_links(page_links: Dict[str, int], hrefs: List[Any]) -> Dict[str, int]:
    """
    This function counts the outgoing links of a given page, based on all of its href tags
    :param page_links:
    :param hrefs:
    :return:
    """
    counted_links = {}
    for link in page_links:
        link_count = HtmlPage.count_link(hrefs, link)
        if not validate_link(link_count):
            continue

        counted_links[link] = link_count

    return counted_links


def count_traffic(empty_traffic_dict: TrafficDict, base_url: str) -> TrafficDict:
    """
    Returns a traffic_dict that matches the traffic counting operation, as defined, on the given index
    :param empty_traffic_dict: An empty traffic dictionary with keys that match the given index
    :param base_url: The base url to crawl the traffic on
    :return: traffic_dict that matches the traffic counting
    """
    for pagename, links in empty_traffic_dict.items():
        full_url = get_full_url(base_url, pagename)
        page = HtmlPage(full_url)

        hrefs = page.get_all_hrefs()
        empty_traffic_dict[pagename] = count_links(links, hrefs)

    return empty_traffic_dict


def get_traffic_dict(index: INDEX_TYPE, base_url: str) -> TrafficDict:
    """
    Given an index and a base url, returns a traffic dictionary
    :param index: The index of links to crawl
    :param base_url: The base url to prefix the links with
    :return: A traffic dictionary of the crawled traffic
    """
    if not index or not isinstance(index, list) or len(index) == 0:
        raise NoLinksException("No links to crawl", 1)

    empty_traffic_dict = init_empty_traffic_dict(index)
    return count_traffic(empty_traffic_dict, base_url)


def crawl(base_url: str, index_file: str, out_file: str):
    """
    Performs the crawling command, as defined
    :param base_url: The base url to prefix the links with
    :param index_file: A path to an index file containing links to crawl
    :param out_file: The path to the output of the crawling operation
    """
    traffics_dict = {}
    try:
        index = parse_index(index_file)
        traffics_dict = get_traffic_dict(index, base_url)

    except NoLinksException:
        pass

    finally:
        save_to_json(out_file, traffics_dict)
