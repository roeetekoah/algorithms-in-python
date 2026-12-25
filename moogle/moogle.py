from argparse import ArgumentParser

from general import Dict, List, Callable, Any
from crawl import crawl
from page_rank import page_rank
from words_dict import words_dict
from search import search


class CommandArgument:
    """
    A class representing each of the available commands to run on the command line
    """
    COMMAND: str = 'command'

    COMMANDS: Dict = {
        'crawl': ([('base_url', str), ('index_file', str), ('out_file', str)], crawl),
        'page_rank': ([('iterations', int), ('dict_file', str), ('out_file', str)], page_rank),
        'words_dict': ([('base_url', str), ('index_file', str), ('out_file', str)], words_dict),
        'search': ([('query', str), ('ranking_dict_file', str), ('words_dict_file', str), ('max_results', int)], search)
    }

    ARG_NAME_IND: int = 0
    ARG_TYPE_IND: int = 1
    STORE: str = 'store'

    def __init__(self, name: str, args: List, callback: Callable, subparsers: Any):
        self.name: str = name
        self.args: List = args
        self.callback: Callable = callback

        self.subparser = CommandArgument.create_subparser(subparsers, self)
        self.set_args()

    @staticmethod
    def create_subparser(subparsers: Any, command: Any) -> Any:
        """
        Creates a subparser for a given CommandArgument command
        :param subparsers: argparse subparsers object
        :param command: a command to create the parser to
        :return: the subparser instance for CommandArgument command
        """
        return subparsers.add_parser(command.name)

    @staticmethod
    def get_command(commands: List, name: str) -> Any:
        """
        Returns a command by a needle command name
        :param commands: the list of all commands in moogle
        :param name: The needle, the name to extract the command by
        :return: the command that matches the name
        """
        for command in commands:
            if command.name != name:
                continue

            return command

        return None

    @staticmethod
    def execute_command(commands: List, args: Any) -> None:
        """
        Executes the correct command from the predefined COMMANDS according to the user's input
        :param commands:
        :param args:
        """
        command = CommandArgument.get_command(commands, args.command)
        command.callback(*[getattr(args, arg_name[0]) for arg_name in CommandArgument.COMMANDS[command.name][0]])

    @staticmethod
    def get_commands(subparsers: Any) -> List:
        """
        Creates a list of all predefined commands in the form of CommandArgument objects
        :return: the list of all predefined commands
        """
        return [
            CommandArgument(name=command_name, args=command_args, callback=command_callback, subparsers=subparsers) for
            command_name, (command_args, command_callback) in CommandArgument.COMMANDS.items()
        ]

    def set_args(self):
        """
        Applies the predefined command's arguments to its subparser
        """
        for arg in self.args:
            self.subparser.add_argument(arg[self.ARG_NAME_IND], type=arg[self.ARG_TYPE_IND], action=self.STORE)


def main():
    """
    The main moogle function that executes a command line
    """
    parser = ArgumentParser()
    subparsers = parser.add_subparsers(dest=CommandArgument.COMMAND)

    commands = CommandArgument.get_commands(subparsers)

    args = parser.parse_args()
    CommandArgument.execute_command(commands, args)


if __name__ == "__main__":
    main()
