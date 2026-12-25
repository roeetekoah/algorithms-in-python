from files_handling import load_from_json, save_to_json
from general import Dict

ITERATIONS = 0
DICT_FILE = 'out'


def init_rank_dict(crawled_links: Dict[str, float], base_val: float) -> Dict[str, float]:
    """
    Initializes a rudimentary dictionary for the page-ranking operation
    :param crawled_links: A dictionary of the crawling operation
    :param base_val: The base value to set to all pages
    :return:
    """
    return {pagename: base_val for pagename in crawled_links.keys()}


def count_total_links(links: Dict[str, int]) -> int:
    """
    Counts the total number of links in a page
    :param links: A links count dictionary for a single page
    :return: Total number of links in the page
    """
    return sum(links.values())


def update_ranks(rank_dict: Dict[str, float], pagename: str, rank: float, crawled_links: Dict) -> Dict[str, float]:
    """
    Performs one iteration of ranking of one page in a page_rank dictionary
    :param rank_dict: The page_rank dictionary
    :param pagename: The pagename to rank
    :param rank: The rank of the page from the previous iteration
    :param crawled_links: A dictionary of the crawled links
    :return: The updated rank dictionary after a single-iteration's worth of update on the given page
    """
    total_links = count_total_links(crawled_links[pagename])
    for link_name, link_count in crawled_links[pagename].items():
        rank_dict[link_name] += rank * (link_count / total_links)

    return rank_dict


def calculate_page_rank(rank_dict: Dict[str, float], crawled_links) -> Dict[str, float]:
    """
    Calculates the page rank of all the pages in rank_dict for a single iteration
    :param rank_dict: The page_rank dictionary
    :param crawled_links: The crawled links dictionary
    :return: The updated page_rank dictionary
    """
    new_ranks = init_rank_dict(rank_dict, 0.0)

    for pagename, rank in rank_dict.items():
        new_ranks = update_ranks(new_ranks, pagename, rank, crawled_links)

    return new_ranks


def calculate_pages_rank(crawled_links: Dict, iterations: int) -> Dict[str, float]:
    """
    Creates a page_rank dictionary that contains the ranks of all pages in crawled_links for <iterations> times of
    ranking
    :param crawled_links: The links to rank
    :param iterations: The number of iterations to perform the ranking
    :return: The page_rank dictionary
    """
    rank_dict = init_rank_dict(crawled_links, 1.0)
    for i in range(iterations):
        rank_dict = calculate_page_rank(rank_dict, crawled_links)

    return rank_dict


def page_rank(iterations: int, links_count_path: str, out_path: str) -> None:
    """
    Oversees the entirety of the page_rank moogle command
    :param iterations: The number of iterations for the ranking
    :param links_count_path: Path to a json crawling file
    :param out_path: The path to output the ranking to
    """
    cl = load_from_json(links_count_path)

    ranks = calculate_pages_rank(cl, iterations)
    save_to_json(out_path, ranks)
