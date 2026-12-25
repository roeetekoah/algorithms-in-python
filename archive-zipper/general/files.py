import os
from typing import Optional, List, Tuple, Dict, Any, Generator, Union

class FileError(Exception):
    """
    Base exception class for file-related errors.
    """
    pass

class FileOperationError(FileError):
    """
    Exception for errors during file operations.
    """
    pass

class IgnoreManager:
    """
    Class for managing ignored files and extensions.
    """
    EXT_PREFIX = '*.'

    def __init__(self, ignores: Optional[List[str]]) -> None:
        """
        Initialize the IgnoreManager.
        :param ignores: List of file names or extensions to ignore.
        """
        self._ignores = ignores

    @property
    def ignores_empty(self):
        """
        Check if the ignores list is empty.
        :return: True if the ignores list is empty or None, False otherwise.
        """
        if not self._ignores or self._ignores is None:
            return True
        return False

    @property
    def extensions(self):
        """
        Get the list of ignored extensions.
        :return: List of ignored extensions.
        """
        return [extension[1:] for extension in self._ignores if extension.startswith(IgnoreManager.EXT_PREFIX)]

    def ignore_file(self, file_name: str) -> bool:
        """
        Check if a file is in the ignores list.
        :param file_name: Name of the file to check.
        :return: True if the file is in the ignores list, False otherwise.
        """
        if self._ignores is None:
            return False
        return file_name in self._ignores

    def ignore_files(self, file_names: List[str]) -> List[str]:
        """
        Filter out ignored files from a list of file names.
        :param file_names: List of file names.
        :return: List of file names not in the ignores list.
        """
        if self.ignores_empty:
            return file_names
        file_names = list(filter(lambda file: not self.extensions_match(file), file_names))
        file_names = list(filter(lambda file: not self.ignore_file(file), file_names))
        return file_names

    def extensions_match(self, file_name: str) -> bool:
        """
        Check if a file has an ignored extension.
        :param file_name: Name of the file to check.
        :return: True if the file has an ignored extension, False otherwise.
        """
        return any([True if file_name.endswith(extension) else False for extension in self.extensions])

class BinaryFile:
    """
    A class for handling binary reading and writing of a single file.
    """
    def __init__(self, file_path, crt_flag=False):
        """
        Initialize the BinaryFile.
        :param file_path: Full path of the file.
        :param crt_flag: If True, create the file if it does not exist.
        """
        self.file_path = file_path
        if not os.path.exists(file_path) and crt_flag:
            self.create()

    def create(self):
        """
        Create the file.
        """
        with open(self.file_path, "wb") as file:
            file.write(b"")

    def read(self):
        """
        Read the file in binary mode.
        :return: Content of the file in bytes.
        """
        with open(self.file_path, "rb") as file:
            return file.read()

    def write(self, data):
        """
        Write data to the file in binary mode.
        :param data: Binary data to write.
        """
        with open(self.file_path, "wb") as file:
            file.write(data)

    @classmethod
    def valid(cls, file_path):
        """
        Validate a file path.
        :param file_path: Path of the file to validate.
        :return: True if the file path is valid, False otherwise.
        """
        if (not os.path.exists(file_path) or not os.path.isfile(file_path) or not os.access(file_path, os.R_OK)
                or os.path.isdir(file_path) or os.path.islink(file_path) or os.path.ismount(file_path)):
            return False
        return True

class BinaryFileManager:
    """
    A class for managing multiple files, each through an instance of the BinaryFile class.
    """
    LOCAL_PREFIX = "./"
    LOCALITY_DOT = "."

    def __init__(self, full_paths: List[str], root_dir: Optional[str] = None):
        """
        Initialize the BinaryFileManager.
        :param full_paths: List of full paths of the files.
        :param root_dir: the root dir for the files, if supplied with -d flag
        """
        self.root_dir = root_dir

        self.file_paths = full_paths
        self.file_instances = {os.path.basename(file_path): BinaryFile(file_path) for file_path in self.file_paths}

    @property
    def number_of_files(self):
        """
        Get the number of files.
        :return: Number of files.
        """
        return len(self.file_instances)

    def read(self, file_name):
        """
        Read a specified file in binary mode.
        :param file_name: Name of the file to read.
        :return: Content of the file in bytes.
        """
        if file_name not in self.file_instances:
            raise FileNotFoundError(f"{file_name} not found in the provided file names.")
        return self.file_instances[file_name].read()

    def write(self, file_name: str, data: bytes) -> None:
        """
        Write data to a specified file in binary mode.
        :param file_name: Name of the file to write to.
        :param data: Binary data to write.
        """
        try:
            if file_name not in self.file_instances:
                raise FileNotFoundError(f"{file_name} not found in the provided file names.")
            self.file_instances[file_name].write(data)
        except Exception as e:
            raise FileOperationError(f"An error occurred while writing to the file: {e}")

    def read_all_files(self) -> Generator[Tuple[str, Union[bytes, FileError]], None, None]:
        """
        Read the contents of all files.
        :yield: Tuple containing the file name and its content in bytes, or an error if reading failed.
        """
        for file_name, file_instance in self.file_instances.items():
            try:
                yield file_instance.file_path, file_instance.read()
            except FileError as e:
                yield file_instance.file_path, e

    def validate_paths(self):
        """
        Validate all file paths.
        """
        valid_file_paths = []
        for file_path in self.file_paths:
            if not BinaryFile.valid(file_path):
                print(f"Invalid file/file path: {file_path}, skipping...")
                continue
            valid_file_paths.append(file_path)
        self.file_paths = valid_file_paths

class Directory(object):
    """
    Class for handling directory operations.
    """
    def __init__(self, path, recursive=False, crt_flag=False):
        """
        Initialize the Directory.
        :param path: Path of the directory.
        :param recursive: If True, include subdirectories.
        :param crt_flag: If True, create the directory if it does not exist.
        """
        if (not os.path.exists(path) and not crt_flag) or not os.path.isdir(path):
            raise FileOperationError("Directory does not exist/File provided instead of directory")
        if not os.path.exists(path) and crt_flag:
            os.mkdir(path)
        self.basepath = path

    def mng_from_directory(self) -> BinaryFileManager:
        """
        Create a BinaryFileManager from the directory.
        :return: BinaryFileManager instance.
        """
        return BinaryFileManager([os.path.join(self.basepath, path) for path in os.listdir(self.basepath)])

    def list_files(self):
        """
        List all files in the directory.
        :return: List of file names.
        """
        return os.listdir(self.basepath)

    def get_full_paths(self, file_names):
        """
        Get the full paths of specified files.
        :param file_names: List of file names.
        :return: List of full paths.
        """
        return [os.path.join(self.basepath, file_name) for file_name in file_names]

class DirectoryTreeManager:
    """
    Class for managing a directory tree.
    """
    def __init__(self, basepath: str):
        """
        Initialize the DirectoryTreeManager.
        :param basepath: Base path of the directory tree.
        """
        self.basepath = basepath
        self._directory_tree: Dict[str, Any[dict, str]] = {}

    def build_directory_tree(self) -> Dict:
        """
        Build a directory tree.
        :return: Dictionary representing the directory tree.
        """
        def build_tree(path):
            tree = {}
            with os.scandir(path) as it:
                for entry in it:
                    if entry.is_file():
                        tree[entry.name] = None
                    elif entry.is_dir():
                        tree[os.path.basename(entry.path)] = build_tree(entry.path)
            return tree
        return build_tree(self.basepath)
