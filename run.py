import sys
import os
import time
from src.utils.io_utils import print_test_header, print_test_result, print_file_info

# Add the project root directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.verify_file import verify_file
from src.dictionary_attack import dictionary_attack
from src.brute_force_attack import brute_force_attack
from src.concurrent_attack import concurrent_attack


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <command> [args]")
        print("Commands:")
        print("  verify <file_path>")
        print("  dictionary <file_path> <dict_file>")
        print("  brute <file_path> <min_len> <max_len>")
        print("  concurrent <file_path> <min_len> <max_len>")
        sys.exit(1)

    command = sys.argv[1]
    args = sys.argv[2:]

    if command == "dictionary":
        if len(args) != 2:
            print("Usage: python run.py dictionary <file_path> <dict_file>")
            sys.exit(1)
        file_path = os.path.abspath(args[0])
        dict_name = args[1]
        possible_paths = [
            dict_name,
            os.path.join(os.path.dirname(__file__), dict_name),
            os.path.join(
                os.path.dirname(__file__), "dictionaries", os.path.basename(dict_name)
            ),
        ]
        dict_found = None
        for p in possible_paths:
            if os.path.exists(p):
                dict_found = p
                break
        if not dict_found:
            print("Dictionary file not found in any of these locations:")
            for path in possible_paths:
                print(f" - {path}")
            sys.exit(1)

        start_time = time.time()
        print_test_header("Dictionary Attack Test")
        result = dictionary_attack(file_path, dict_found, "zip")
        print_test_result("Dictionary Attack", result, time.time() - start_time)
        return

    start_time = time.time()

    if command == "verify":
        if len(args) != 1:
            print("Usage: python run.py verify <file_path>")
            sys.exit(1)
        file_path = os.path.abspath(args[0])
        print_test_header("File Verification Test")
        result = verify_file(file_path)
        if result:
            print_file_info(file_path, result)
        print_test_result(
            "File Verification", result is not None, time.time() - start_time
        )

    elif command == "brute":
        if len(args) != 3:
            print("Usage: python run.py brute <file_path> <min_len> <max_len>")
            sys.exit(1)
        file_path = os.path.abspath(args[0])
        min_len = int(args[1])
        max_len = int(args[2])
        print_test_header("Brute Force Attack Test")
        result = brute_force_attack(file_path, min_len, max_len, "zip")
        print_test_result("Brute Force Attack", result, time.time() - start_time)

    elif command == "concurrent":
        if len(args) != 3:
            print("Usage: python run.py concurrent <file_path> <min_len> <max_len>")
            sys.exit(1)
        file_path = os.path.abspath(args[0])
        min_len = int(args[1])
        max_len = int(args[2])
        print_test_header("Concurrent Attack Test")
        result = concurrent_attack(file_path, min_len, max_len, "zip")
        print_test_result("Concurrent Attack", result, time.time() - start_time)

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
