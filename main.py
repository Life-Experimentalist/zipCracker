import os
import sys
from src.dictionary_attack import dictionary_attack
from src.brute_force_attack import brute_force_attack
from src.concurrent_attack import concurrent_attack
from src.utils.verify_file import verify_file
from src.utils.io_utils import (
    print_header,
    print_success,
    print_error,
    print_warning,
    print_info,
    get_user_input,
    print_file_info,
    print_dictionary_options,
)


def find_compressed_files(directory):
    compressed_files = []
    for file in os.listdir(directory):
        if file.endswith(
            (".zip", ".7z", ".rar", ".tar.gz", ".tgz", ".tar.bz2", ".tar.xz")
        ):
            compressed_files.append(os.path.join(directory, file))
    return compressed_files


def get_dictionary_path():
    dictionaries_dir = os.path.join(os.path.dirname(__file__), "dictionaries")
    os.makedirs(dictionaries_dir, exist_ok=True)
    available_dicts = [
        f
        for f in os.listdir(dictionaries_dir)
        if f.endswith(".txt") or f.endswith(".gz")
    ]

    if not available_dicts:
        print_error(
            "No dictionary files found. Please run install.py to download dictionaries."
        )
        sys.exit(1)

    print_dictionary_options(available_dicts)

    choice = get_user_input(
        "Which dictionary do you want to use? (Enter number): ", "1"
    ).strip()
    try:
        choice = int(choice) - 1
        if choice < 0 or choice >= len(available_dicts):
            raise ValueError
    except ValueError:
        print_error("Invalid choice. Exiting.")
        sys.exit(1)

    return os.path.join(dictionaries_dir, available_dicts[choice])


if __name__ == "__main__":
    try:
        print_header("Zip File Cracker")

        files_dir = os.path.join(os.path.dirname(__file__), "files")
        os.makedirs(files_dir, exist_ok=True)
        compressed_files = find_compressed_files(files_dir)

        if not compressed_files:
            print_error("No compressed files found in the 'files' directory.")
            sys.exit(1)

        for file_path in compressed_files:
            print_info(f"\nProcessing file: {file_path}")
            file_type = verify_file(file_path)

            if not file_type:
                print_error("Unsupported file type")
                continue

            print_file_info(file_path, file_type)
            dict_file = get_dictionary_path()

            if dictionary_attack(file_path, dict_file, file_type):
                print_success("Successfully cracked using dictionary attack!")
                continue

            min_len = get_user_input(
                "Enter the minimum length for brute force attack", "1"
            )
            max_len = get_user_input(
                "Enter the maximum length for brute force attack", "4"
            )

            try:
                min_len = int(min_len)
                max_len = int(max_len)
            except (ValueError, TypeError):
                print_error("Invalid input for length. Using defaults: min=1, max=4")
                min_len, max_len = 1, 4

            if brute_force_attack(file_path, min_len, max_len, file_type):
                print_success("Successfully cracked using brute force attack!")
                continue

            if concurrent_attack(file_path, min_len, max_len, file_type):
                print_success("Successfully cracked using concurrent attack!")
                continue

            print_warning("Failed to crack the file using all available methods.")
    except KeyboardInterrupt:
        print_error("\nOperation interrupted by user.")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
