import argparse
import pathlib
from datetime import datetime


def show_license_details() -> None:
    print(
        "This app is licensed under the GPL v3 or later license. Please see\n<https://www.gnu.org/licenses/gpl-3.0.en.html> for a complete copy of the license, as well as the LICENSE.md\nfile included with this Python package."
    )


def show_copying() -> None:
    print(
        "For full information on what is and is not allowed in term of copying, distribution, and\nreuse of the code in this app, please see the full license at\n<https://www.gnu.org/licenses/gpl-3.0.en.html>."
    )


def _test_fn() -> None:
    home_directory = pathlib.Path().home() / ".mnemosyne" / "entries"
    print(str(home_directory))


def write_entry(entry_text: str) -> None:
    # The default storage directory for the information from this app
    directory_path = pathlib.Path().home() / ".mnemosyne" / "entries"
    # Make sure that the base directories actually exist
    directory_path.mkdir(parents=True, exist_ok=True)
    # The path to the current new journal entry file
    file_path = directory_path / datetime.now().strftime("%Y%m%d%H%M%S.txt")
    print(str(file_path))  # TODO remove line
    with open(file_path, "w") as my_file:
        my_file.write(entry_text)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-v",
        "--version",
        help="Show the version information for this app.",
        action="store_true",
    )
    parser.add_argument(
        "--license-details",
        help="Print the working license for this app.",
        action="store_true",
    )
    parser.add_argument(
        "--show-copying",
        help="Print the conditions under which the code for this app can be reused.",
        action="store_true",
    )
    args = parser.parse_args()
    if args.version:
        print("Mnemosyne Journaling by Siru: Version 0.1.0")
    elif args.license_details:
        show_license_details()
    elif args.show_copying:
        show_copying()
    else:
        write_entry("test")
