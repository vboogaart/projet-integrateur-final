import subprocess
import importlib.util
import gdown
import os
import shutil
import zipfile
import platform
import time
import sys


__author__: str = "Équipe de développement BrainInnov inc."
__version__: str = "2.0.0"


class PlatformConstant:
    """
    Interface regarding constants of platforms.
    """
    DARWIN: str = 'Darwin'
    DS_STORE: str = '.DS_Store'
    MACOSX: str = '__MACOSX'


class Filename:
    """
    Interface regarding constants of filenames (weights & datasets).
    """
    PUBLIC_DATASET: str = 'thyroid-colon-lung.csv'
    SYNTH_DATASET: str = 'synthetic.json'
    TRANSLATE: str = 'translate.zip'
    LANGUAGE_IDENTIFIER: str = 'lid.176.bin'
    BIOBERT_INITIAL: str = 'biobert-base-cased-v1.2.zip'
    BIOBERT_LATEST: str = 'biobert-pub-v6-combined-syn.zip'


class ScreenWiper:
    """
    Utilitary class to wipe the screen.
    """
    WINDOWS_OS_NAME: str = 'nt'
    WINDOWS_WIPE_COMMAND: str = 'cls'
    UNIX_OS_NAME: str = 'posix'
    UNIX_WIPE_COMMAND: str = 'clear'

    @staticmethod
    def do_wipe() -> None:
        """
        Wipes the screen depending on the OS.
        """
        if os.name == ScreenWiper.WINDOWS_OS_NAME:
            os.system(ScreenWiper.WINDOWS_WIPE_COMMAND)

        elif os.name == ScreenWiper.UNIX_OS_NAME:
            os.system(ScreenWiper.UNIX_WIPE_COMMAND)


class Severity:
    """
    Constants for severities.
    """
    HEADER: str = "HEADER"
    INFO: str = "INFO"
    WARNING: str = "WARNING"
    ERROR: str = "ERROR"


class TextStyle:
    """
    Constants for text styles.
    """
    BOLD: str = "\033[1m"
    RESET: str = "\033[0m"
    BLUE: str = "\033[94m"
    YELLOW: str = "\033[93m"
    RED: str = "\033[91m"
    GREEN: str = "\033[92m"
    HEADER_PREFIX: str = '======>'
    HEADER_SUFFIX: str = '<======'

    @staticmethod
    def print(message: str, severity: Severity = Severity.INFO, do_sep: bool = False) -> None:
        """
        Prints a message with a specific style depending on severity.

        Args:
            message (str): The message to be printed.
            severity (Severity): The severity of the message.
            do_sep (bool): Whether to print a separator or not.
        """
        match (severity):  # noqa: E999
            case Severity.HEADER:
                print(TextStyle.BOLD,
                      TextStyle.BLUE,
                      TextStyle.HEADER_PREFIX,
                      message,
                      TextStyle.HEADER_SUFFIX)
            case Severity.WARNING:
                print(TextStyle.BOLD,
                      TextStyle.YELLOW,
                      message)
            case Severity.ERROR:
                print(TextStyle.BOLD,
                      TextStyle.RED,
                      message)
            case Severity.INFO:
                print(TextStyle.BOLD,
                      TextStyle.GREEN,
                      message)

        if do_sep:
            print(TextStyle.RESET)


class UserInput:
    """
    Interface regarding user input in menus.
    """
    QUIT: str = 'q'
    DOWNLOAD_DATASETS: str = '1'
    DOWNLOAD_WEIGHTS: str = '2'
    DOWNLOAD_ALL: str = '3'
    DOWNLOAD_CUSTOM: str = '4'
    DOWNLOAD_CUSTOM_CONSTRAINTS: any = \
        lambda x, y: x == 'q' or 1 <= int(x) <= len(y)
    DOWNLOAD_ANY_CONSTRAINTS: any = \
        lambda x: x == 'q' or 1 <= int(x) <= 4


class DriveDownloaderConstants:
    """
    Constants for class <DriveDownloader>.
    """
    MODULES: list[str] = ['gdown',
                          'subprocess',
                          'importlib',
                          'os',
                          'shutil',
                          'zipfile',
                          'platform',
                          'time',
                          'sys']
    DRIVE_LINK_PREFIX: str = 'https://drive.google.com/uc?id='
    DATASETS: dict[str, str] = {
        Filename.PUBLIC_DATASET: '1IRyr5S2x9Ie92hAiwuiLmukZHheARAbV',
        Filename.SYNTH_DATASET: '1CDe2emwyI-HNXVkRN84ox__mMiqcty7P',
    }
    WEIGHTS: dict[str, str] = {
        Filename.TRANSLATE: '1r1viPJ-1Ucb8CgPLtuLTCuJCOl4kC3oF',
        Filename.LANGUAGE_IDENTIFIER: '1z95x_filSfHVvTMi7vv6jF76AETQFvb7',
        Filename.BIOBERT_INITIAL: '1FtIrXaysiRu4jH6doqqk8z093GFrazE0',
        Filename.BIOBERT_LATEST: '12nYb6tyWRsDPOfEUl_QTrZYprO6oM2TM',
    }
    PARENT_DIRECTORY_NAME: str = 'data'
    UPSERT_FOLDER_PARENT_DIRECTORY: str = os.path.join('..', PARENT_DIRECTORY_NAME, '')
    DATASETS_FOLDER_NAME: str = 'datasets'
    WEIGHTS_FOLDER_NAME: str = 'weights'
    MENU_REFRESH_DELAY: float = 1.25
    ZIP_EXTENSION: str = '.zip'
    ZIP_FILE_OPEN_MODE: str = 'r'


class DriveDownloader:
    """
    Singleton utilitary class to download files from Google Drive.
    """
    _instance = None
    _librairies_checked: bool = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(DriveDownloader,
                                  cls).__new__(cls)
        return cls._instance

    @staticmethod
    def _ensure_module_installed(module: str) -> None:
        """
        Ensures a module is installed.

        Args:
            module (str): The module to be installed.
        """
        if not importlib.util.find_spec(module):
            TextStyle.print(f"Installing '{module}'...",
                            Severity.INFO,
                            True)
            subprocess.check_call([sys.executable,
                                   "-m",
                                   "pip",
                                   "install",
                                   module])
        TextStyle.print(f"Module {module} was checked successfully.",
                        Severity.INFO,
                        True)

    @staticmethod
    def _download(output: str, id: str, quiet: bool = False) -> None:
        """
        Downloads a file from Google Drive.

        Args:
            output (str): Output file name.
            id (str): Google Drive file ID.
            quiet (bool): Whether to download the file quietly or not.
        """
        gdown.download(DriveDownloaderConstants.DRIVE_LINK_PREFIX + id,
                       output,
                       quiet=quiet)

        TextStyle.print(f"\nFile '{output}' has been downloaded successfully.",
                        Severity.INFO,
                        True)

        DriveDownloader._move_file(output)

    @staticmethod
    def _move_zip_file(target_path: str, file: str) -> None:
        """
        Moves a zip file to the appropriate folder.

        Args:
            target_path (str): Target path.
            file (str): File name.
        """
        folder_name = os.path.splitext(os.path.basename(file))[0]
        DriveDownloader._upsert_folder(folder_name,
                                       target_path)
        new_folder_path = os.path.join(target_path,
                                       folder_name)
        shutil.move(file,
                    new_folder_path)
        file_path_in_new_folder = os.path.join(new_folder_path,
                                               os.path.basename(file))

        with zipfile.ZipFile(file_path_in_new_folder,
                             DriveDownloaderConstants.ZIP_FILE_OPEN_MODE) as zip_ref:
            zip_ref.extractall(new_folder_path)

        if platform.system() == PlatformConstant.DARWIN:
            for root, dirs, files in os.walk(new_folder_path):
                for file in files:
                    if file == PlatformConstant.DS_STORE or root.endswith(PlatformConstant.MACOSX):
                        os.remove(os.path.join(root,
                                               file))
                for dir in dirs:
                    if dir == PlatformConstant.MACOSX:
                        shutil.rmtree(os.path.join(root,
                                                   dir))

        os.remove(file_path_in_new_folder)
        TextStyle.print(f"Zip file '{file}' has been processed and its contents have been moved to '{new_folder_path}' successfully.",  # noqa: E501
                        Severity.INFO,
                        True)

    @staticmethod
    def _move_other_file(target_path: str, file: str) -> None:
        """
        Moves a file to the appropriate folder (not .zip).

        Args:
            target_path (str): Target path.
            file (str): File name.
        """
        shutil.move(file,
                    target_path)
        TextStyle.print(f"File '{file}' has been moved to '{target_path}' successfully.",
                        Severity.INFO,
                        True)

    @staticmethod
    def _move_file(file: str) -> None:
        """
        Moves a file to the appropriate folder.

        Args:
            file (str): File name.
        """
        try:
            target_folder: str = ""
            if file in DriveDownloaderConstants.DATASETS:
                target_folder = DriveDownloaderConstants.DATASETS_FOLDER_NAME
            elif file in DriveDownloaderConstants.WEIGHTS:
                target_folder = DriveDownloaderConstants.WEIGHTS_FOLDER_NAME

            if not target_folder:
                raise ValueError("File not found in datasets or weights.")

            target_path = os.path.join(DriveDownloaderConstants.UPSERT_FOLDER_PARENT_DIRECTORY,
                                       target_folder)

            if file.endswith(DriveDownloaderConstants.ZIP_EXTENSION):
                DriveDownloader._move_zip_file(target_path,
                                               file)
            else:
                final_path = os.path.join(target_path,
                                          file)
                DriveDownloader._move_other_file(final_path,
                                                 file)

        except Exception as e:
            TextStyle.print(f"Error: {e}",
                            Severity.ERROR,
                            True)
            DriveDownloader._exit_app()

    @staticmethod
    def _download_weights() -> None:
        """
        Downloads weights from Google Drive.
        """
        for output, id in DriveDownloaderConstants.WEIGHTS.items():
            DriveDownloader._download(output,
                                      id)

    @staticmethod
    def _download_datasets() -> None:
        """
        Downloads datasets from Google Drive.
        """
        for output, id in DriveDownloaderConstants.DATASETS.items():
            DriveDownloader._download(output,
                                      id)

    @staticmethod
    def _download_all() -> None:
        """
        Downloads all files from Google Drive.
        """
        DriveDownloader._download_weights()
        DriveDownloader._download_datasets()

    @staticmethod
    def _upsert_folder(name: str, parent_directory: str | None = None, exist_ok: bool = True):
        """
        Upserts a folder.

        Args:
            name (str): The name of the folder.
            parent_directory (str, optional): The parent directory. Defaults to None.
            exist_ok (bool, optional): Whether to create the folder if it doesn't exist. Defaults to True.
        """
        path: str = name

        if parent_directory is not None:
            path = os.path.join(parent_directory,
                                name)
        else:
            TextStyle.print('_upsert_folder func was called standalone, proceed with caution!',
                            Severity.WARNING,
                            True)

        try:
            os.makedirs(path,
                        exist_ok=exist_ok)
            TextStyle.print(f"Folder '{name}' has been upserted successfully.",
                            Severity.INFO,
                            True)
        except Exception as e:
            TextStyle.print(f"Error: {e}",
                            Severity.ERROR,
                            True)
            DriveDownloader._exit_app()

    @staticmethod
    def _upsert_datasets() -> None:
        """
        Upserts the datasets' folder.
        """
        DriveDownloader._upsert_folder(DriveDownloaderConstants.DATASETS_FOLDER_NAME,
                                       DriveDownloaderConstants.UPSERT_FOLDER_PARENT_DIRECTORY)

    @staticmethod
    def _upsert_weights() -> None:
        """
        Upserts the weights' folder.
        """
        DriveDownloader._upsert_folder(DriveDownloaderConstants.WEIGHTS_FOLDER_NAME,
                                       DriveDownloaderConstants.UPSERT_FOLDER_PARENT_DIRECTORY)

    @staticmethod
    def _upsert_all() -> None:
        """
        Upserts folders for datasets & weights.
        """
        DriveDownloader._upsert_datasets()
        DriveDownloader._upsert_weights()

    @staticmethod
    def _exit_app() -> None:
        """
        Exits the application smoothly.
        """
        TextStyle.print("Exiting...",
                        Severity.WARNING,
                        True)
        time.sleep(DriveDownloaderConstants.MENU_REFRESH_DELAY)
        ScreenWiper.do_wipe()
        exit()

    @staticmethod
    def _print_menu() -> None:
        """
        Prints the main menu.
        """
        time.sleep(DriveDownloaderConstants.MENU_REFRESH_DELAY)
        ScreenWiper.do_wipe()
        TextStyle.print("Drive Downloader | Menu",
                        Severity.HEADER,
                        True)
        TextStyle.print("Please choose an option [1-4], {q}:",
                        Severity.INFO,
                        True)
        TextStyle.print("[1] Download Datasets",
                        Severity.INFO)
        TextStyle.print("[2] Download Weights",
                        Severity.INFO)
        TextStyle.print("[3] Download All",
                        Severity.INFO)
        TextStyle.print("[4] Custom",
                        Severity.INFO)
        TextStyle.print("[q] Quit",
                        Severity.INFO)

    @staticmethod
    def _ask_user_input(until: any, args: any = None) -> str:
        """
        Asks the user for an input until the condition is met.

        Args:
            until (lambda function): Condition to be met.
            args (any, optional): Additional arguments to inject within until. Defaults to None.

        Returns:
            str: User input.
        """
        choice: None | str = None

        while True:
            try:
                choice = input(TextStyle.BOLD + TextStyle.GREEN + "\n> Your Choice: " + TextStyle.RESET)
                print()
                if args is not None and until(choice, args) or args is None and until(choice):
                    break
                raise ValueError
            except ValueError:
                TextStyle.print("Invalid choice. Please try again.",
                                Severity.ERROR,
                                True)

        return choice

    @staticmethod
    def _request_custom_download() -> None:
        """
        Requests a custom download.
        """
        keys: dict[int, str] = {i: item for i, item in enumerate(sorted(list(
            DriveDownloaderConstants.DATASETS.keys()) + list(DriveDownloaderConstants.WEIGHTS.keys())))}

        if not len(keys):
            TextStyle.print("No file to download.",
                            Severity.ERROR,
                            True)
            DriveDownloader._exit_app()

        ScreenWiper.do_wipe()

        TextStyle.print("Drive Downloader | Custom Download Menu",
                        Severity.HEADER,
                        True)
        TextStyle.print(f"Please choose an option [1-{len(keys)}], " + '{q}',
                        Severity.INFO,
                        True)

        for i, key in keys.items():
            TextStyle.print(f"[{i + 1}] {key}",
                            Severity.INFO)

        choice: str = DriveDownloader._ask_user_input(until=UserInput.DOWNLOAD_CUSTOM_CONSTRAINTS,
                                                      args=keys)

        if choice == UserInput.QUIT:
            DriveDownloader._exit_app()

        key: str = keys[int(choice) - 1]

        if key in DriveDownloaderConstants.DATASETS:
            DriveDownloader._upsert_datasets()
            DriveDownloader._download(key,
                                      DriveDownloaderConstants.DATASETS[key])

        if key in DriveDownloaderConstants.WEIGHTS:
            DriveDownloader._upsert_weights()
            DriveDownloader._download(key,
                                      DriveDownloaderConstants.WEIGHTS[key])

        DriveDownloader.request_download()

    @staticmethod
    def request_download() -> None:
        """
        Requests the download of specific files from Google Drive with user interaction.
        """
        if not DriveDownloader._librairies_checked:
            TextStyle.print("Verifying required modules...",
                            Severity.HEADER,
                            True)

            for module in DriveDownloaderConstants.MODULES:
                DriveDownloader._ensure_module_installed(module)

            DriveDownloader._librairies_checked = True
            time.sleep(DriveDownloaderConstants.MENU_REFRESH_DELAY)
            ScreenWiper.do_wipe()

        DriveDownloader._print_menu()

        choice: str = DriveDownloader._ask_user_input(
            until=UserInput.DOWNLOAD_ANY_CONSTRAINTS)

        match (choice):
            case UserInput.QUIT:
                DriveDownloader._exit_app()
            case UserInput.DOWNLOAD_DATASETS:
                DriveDownloader._upsert_datasets()
                DriveDownloader._download_datasets()
                DriveDownloader.request_download()
            case UserInput.DOWNLOAD_WEIGHTS:
                DriveDownloader._upsert_weights()
                DriveDownloader._download_weights()
                DriveDownloader.request_download()
            case UserInput.DOWNLOAD_ALL:
                DriveDownloader._upsert_all()
                DriveDownloader._download_all()
                DriveDownloader.request_download()
            case UserInput.DOWNLOAD_CUSTOM:
                DriveDownloader._request_custom_download()


if __name__ == "__main__":
    DriveDownloader.request_download()
