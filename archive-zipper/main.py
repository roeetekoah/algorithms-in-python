import os.path
from argparse import ArgumentParser
from typing import Dict, List, Callable, Any, Optional, Union

from archive.archive_writer import ArchiveWriter
from archive.archive_reader import ArchiveReader, ArchiveHeaderError, ArchiveError
from general.byte_ops import MAX_RUN_COUNT
from general.files import BinaryFileManager, Directory, BinaryFile, IgnoreManager
from archive.archive_encryptor import ArchiveEncryptor
from general.timers import timing, timestamp_to_seconds_str

# Define the type for arguments
ArgumentType = Dict[str, Any]
EXTENSION = ".rzip"

# Custom exception for invalid arguments
class ArgumentException(Exception):
    """
        Custom exception for invalid arguments.
    """
    def __init__(self, message="Invalid argument"):
        self.message = message
        super().__init__(self.message)

def validate_zip_args(args: Any) -> None:
    """
    Function to validate arguments for the zip command.
    :param args: The arguments to validate.
    """
    if args.directory is not None and args.files is not None:
        raise ArgumentException("Cannot have both directory and files")

    if args.directory is None and args.files is None and args.root_dir is None:
        raise ArgumentException("Must have either directory or files")

    if args.directory is not None and args.out is None:
        raise ArgumentException("Must have output path")

    if args.files is not None and args.out is None:
        raise ArgumentException("Must have output path")

    if args.directory is not None and not os.path.exists(args.directory):
        raise ArgumentException("Directory does not exist")

    if args.files is not None and not all([os.path.exists(f) for f in args.files]):
        raise ArgumentException("One or more files do not exist")

    if args.run_length < 0:
        raise ArgumentException("Run length cannot be negative")

    if args.run_length > MAX_RUN_COUNT:
        raise ArgumentException(f"Run length cannot be greater than {MAX_RUN_COUNT}")

    if args.recursive and args.directory is not None:
        raise ArgumentException("Cannot use the recursive flag without a directory")


def get_files_from_args(args: Any) -> List[str]:
    """
    Function to get file paths from the provided arguments.
    :param args: The arguments to get file paths from.
    :return: A list of file paths.
    """
    directory = None
    if args.directory is not None:
        directory = Directory(args.directory, crt_flag=False)

        file_names = directory.list_files()
    else:
        file_names = args.files

    ignores_mng = IgnoreManager(args.ignore)
    file_names = ignores_mng.ignore_files(file_names)

    if directory is not None:
        file_names = directory.get_full_paths(file_names)

    return file_names

def get_files_mng(args: Any) -> BinaryFileManager:
    """
    Function to get a BinaryFileManager instance from the provided arguments.
    :param args: The arguments to get a BinaryFileManager instance from.
    :return: A BinaryFileManager instance.
    """
    root_dir = None
    if args.root_dir is not None:
        root_dir = os.path.basename(args.root_dir)
        args.directory = args.root_dir

    full_paths: List[str] = get_files_from_args(args)
    return BinaryFileManager(full_paths, root_dir)

def zip_files(args: Any):
    """
    Function to zip files based on the provided arguments.
    :param args: The arguments to zip files based on.
    """
    validate_zip_args(args)

    run_length, password = args.run_length, args.password

    encryptor: Optional[ArchiveEncryptor] = ArchiveEncryptor.get_encryptor_for_password(password)

    files_mng = get_files_mng(args)

    archive = ArchiveWriter(args.out, files_mng, encryptor=encryptor, run_length=run_length)
    archive.create_archive()

    print(f"\nArchive Created: {args.out}.\n Use the 'info' command to get more information about the archive.\n")
    print(f"Compression Took: {timestamp_to_seconds_str(archive.total_compression_time)}\n")


def validate_unzip_args(args: Any):
    """
    Function to validate arguments for the unzip command.
    :param args: The arguments to validate.
    """
    if args.archives is None:
        raise ArgumentException("Must have at least one archive to unzip")

    if args.out is None and not args.here:
        raise ArgumentException("Must have output path")

    if any([not os.path.exists(archive) for archive in args.archives]):
        raise ArgumentException("One or more archives do not exist")


def unzip_files(args: Any):
    """
    Function to unzip files based on the provided arguments.
    :param args: The arguments to unzip files based on.
    """
    validate_unzip_args(args)

    for archive_path in args.archives:
        try:
            archive_mng = BinaryFile(archive_path)

            encryptor: Optional[ArchiveEncryptor] = ArchiveEncryptor.get_encryptor_for_password(args.password)
            archive_reader = ArchiveReader(archive_mng, args.out, encryptor=encryptor)

            if archive_reader.encrypted and not archive_reader.valid_password:
                print(str(archive_reader))
                return

            parse_archive_files, write_files = (timing(archive_reader.parse_archive_files),
                                                timing(archive_reader.decompress_to_dir))

            parsing_times, _ = parse_archive_files()
            writing_times, _ = write_files(here=args.here)

            print(f"\nParsing Archive Took: {parsing_times} seconds")
            print(f"Writing Files Took: {writing_times} seconds\n")

        except ArchiveHeaderError:
            print(f"Archive: {archive_path} is corrupted (Archive Header's MD5). Skipping to the next archive.")
            continue

        except ArchiveError as e:
            print(f"Archive Error: {str(e)}. Skipping to the next archive.")
            continue


def validate_info_args(args: Any):
    """
    Function to validate arguments for the info command.
    :param args: The arguments to validate.
    """
    if args.archives is None:
        raise ArgumentException("Must have at least one archive to get info")
    if not all([os.path.exists(archive) for archive in args.archives]):
        raise ArgumentException("One or more archives do not exist")
    if not all([archive.endswith(EXTENSION) for archive in args.archives]):
        raise ArgumentException("One or more archives are not of the correct extension")


def print_archive_info(args: Any):
    """
    Function to print archive info based on the provided arguments.
    :param args: The arguments to print archive info based on.
    """
    validate_info_args(args)

    archives = args.archives
    for archive_path in archives:
        try:
            archive_mng = BinaryFile(archive_path)

            encryptor: Optional[ArchiveEncryptor] = ArchiveEncryptor.get_encryptor_for_password(args.password)
            archive = ArchiveReader(archive_mng, encryptor=encryptor)

            if archive.encrypted and not archive.valid_password:
                print(str(archive))
                return

            parse_files_timed = timing(archive.parse_archive_files)
            parse_time, _ = parse_files_timed()

            print(str(archive))
            print(f"\nParsing Archive Took: {parse_time} seconds\n")

        except ArchiveHeaderError:
            print(f"Archive: {archive_path} is corrupted (Archive Header's MD5). Skipping to the next archive.")
            continue

        except ArchiveError as e:
            print(f"Archive Error: {str(e)}. Skipping to the next archive.")
            continue


def validate_append_args(args: Any):
    """
    Function to validate arguments for the append command.
    :param args: The arguments to validate.
    """
    if args.archive is None:
        raise ArgumentException("Must have an archive to append to")
    if args.files is None:
        raise ArgumentException("Must have at least one file to append")
    if not os.path.exists(args.archive):
        raise ArgumentException("Archive does not exist")
    if not all([os.path.exists(f) for f in args.files]):
        raise ArgumentException("One or more files do not exist")


def append_files(args: Any):
    """
    Function to append files to an archive based on the provided arguments.
    :param args: The arguments to append files based on.
    """
    validate_append_args(args)

    encryptor: Optional[ArchiveEncryptor] = ArchiveEncryptor.get_encryptor_for_password(args.password)
    archive_reader = ArchiveReader(BinaryFile(args.archive), encryptor=encryptor)
    if archive_reader.encrypted and not archive_reader.valid_password:
        print("The archive is encrypted and the password is incorrect. Not appending the files.")
        return

    if archive_reader.run_length is None:
        print("The archive is corrupted. Not appending the files.")
        return

    files_mng = BinaryFileManager(args.files)
    archive_writer = ArchiveWriter(args.archive, files_mng, encryptor=encryptor, run_length=archive_reader.run_length)

    archive_writer.compress_files()
    archive_writer.add_files_to_archive()

    print(f"\nFiles {args.files} appended to archive: {args.archive}.\n")


class CommandArgument:
    """
    A class representing each of the available commands to run on the command line
    """
    COMMAND: str = 'command'

    COMMANDS = {
        'zip': (
            [{"flag": "-f", "name": "--files", "dest": "files", "action": "store", "nargs": '*',
             "help": 'the file/s to zip'},
             {"flag": "-o", "name": "--out", "dest": "out", "action": "store", "nargs": None, "required": True,
              "help": "output path"},
             {'flag': '-x', "name": '--ignore', 'action': 'store', 'nargs': "*", 'dest': 'ignore',
              'help': 'ignore the file/s to zip'},
             {'flag': '-d', 'name': '--directory', 'action': 'store', 'nargs': None, "dest": 'directory',
              'help': 'a directory to zip. If this flag is used, the -f flag is ignored.'},
             {"flag": "-e", "name": "--encrypt", "action": "store", "nargs": None, "dest": 'password',
              "help": "With this flag, provide a password, if you want your archive encrypted."},
             {"flag": "-n", "name": "--run-length", "action": "store", "nargs": None, "dest": "run_length",
              "type": int, "default": 1, "help": "The run length for the RLE algorithm. Default is 1."},
             {"flag": "-r", "name": "--recursive", "action": "store_true", "dest": "recursive",
              "help": "Recursively zip the directory."},
             {"flag": "-t", "name": "--root-dir", "action": "store", "nargs": None, "dest": "root_dir",
              "help": "Using this option will set a root dir which the files will be zipped under, and extracted to."}
             ],
            zip_files
        ),
        'unzip': (
            [{'flag': '-c', "name": '--archives', 'dest': 'archives', 'action': 'store',
              'help': 'the archive/s to work on', 'nargs': "*"},
             {"flag": "-o", "name": "--out", "dest": "out", "action": "store", "nargs": None, "help": "output path"},
             {'flag': '-x', "name": '--ignore', 'action': 'store', 'nargs': "*", 'dest': 'ignore',
              'help': 'ignore the file/s to zip'},
             {"flag": "-p", "name": "--password", "action": "store", "nargs": None, "dest": 'password',
              "help": "If the archive is encrypted, provide a password for its unzipping."},
             {"flag": "-e", "name": "--here", "action": "store_true", "dest": "here",
              "help": "If this flag is used, the archive will be unzipped in the current directory."}
             ],
            unzip_files
        ),
        'info': (
            [{'flag': '-c', "name": "--archives", 'dest': 'archives', 'action': 'store',
              'help': 'the archive/s to work on', 'nargs': "*"},
             {"flag": "-p", "name": "--password", "action": "store", "nargs": None, "dest": 'password',
              "help": "If the archive is encrypted, provide a password for its unzipping."}
             ],
            print_archive_info
        ),
        'append': (
            [{'flag': '-a', 'name': '--archive', 'dest': 'archive', 'action': 'store', 'nargs': None,
              'help': 'the archive to work on'},
             {'flag': '-f', "name": '--files', 'dest': 'files', 'action': 'store', 'nargs': '*',
              'help': 'the file/s to zip'},
             {"flag": "-p", "name": "--password", "action": "store", "nargs": None, "dest": 'password',
              "help": "If the archive is encrypted, provide a password for appending."}
             ],
            append_files
        )
    }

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
        command.callback(args)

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
        for arg_args in self.args:
            kwargs = {k: v for k, v in arg_args.items() if k != "flag" and k != "name"}
            self.subparser.add_argument(arg_args["flag"], arg_args["name"], **kwargs)

def main():
    """
    Main function to parse arguments and execute the appropriate command.
    """
    parser = ArgumentParser()

    subparsers = parser.add_subparsers(dest=CommandArgument.COMMAND)

    commands = CommandArgument.get_commands(subparsers)

    args = parser.parse_args()

    try:
        CommandArgument.execute_command(commands, args)
        return True

    except ArgumentException as e:
        print(f"INVALID COMMAND LINE ARGUMENT: {e.message}")
        return False

    except ValueError as e:
        print(f"ValueError: {str(e)}")
        return False

    #except Exception as e:
    #    print(f"An error occurred: {str(e)}")
    #    return False


if __name__ == "__main__":
    main()
