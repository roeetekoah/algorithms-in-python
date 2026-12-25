from typing import List, Dict, Callable, Any


def sort_dict_by_value(dict_to_sort: Dict) -> Dict:
    """
    Helper function to sort dictionaries by their values
    :param dict_to_sort: the dictionary to sort
    :return: the sorted dictionary
    """
    return dict(sorted(dict_to_sort.items(), key=lambda item: item[1], reverse=True))
