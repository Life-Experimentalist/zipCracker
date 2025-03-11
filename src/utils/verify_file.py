import os
import sys
import time

# Change relative imports to absolute imports
from src.utils.file_utils import is_zip_file, is_7z_file, is_rar_file, is_tar_file
from src.utils.log_result import log_result
from src.utils.io_utils import (
    print_test_header,
    print_test_result,
    print_file_info,
    print_detailed_failure,
)


def verify_file(file_path):
    """
    Checks if 'file_path' is recognized as zip, 7z, rar, or tar.
    Logs the result and returns the file type as a string, or None if unsupported.
    """
    # Convert to absolute path if it isn't already
    file_path = os.path.abspath(file_path)
    if is_zip_file(file_path):
        log_result(file_path, "File is recognized as a zip file.")
        return "zip"
    elif is_7z_file(file_path):
        log_result(file_path, "File is recognized as a 7z file.")
        return "7z"
    elif is_rar_file(file_path):
        log_result(file_path, "File is recognized as a rar file.")
        return "rar"
    elif is_tar_file(file_path):
        log_result(file_path, "File is recognized as a tar file.")
        return "tar"
    else:
        log_result(file_path, "The file is not a supported compressed file.")
        print_detailed_failure(
            "The file is not a supported compressed file.", file_path=file_path
        )
        return None


if __name__ == "__main__":
    # Add project root to Python path
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.append(project_root)

    if len(sys.argv) != 2:
        print("Usage: python -m src.verify_file <file_path>")
        sys.exit(1)

    file_path = sys.argv[1].strip('"')
    # Make the path absolute relative to the current working directory
    file_path = os.path.abspath(file_path)

    print_test_header("File Verification Test")
    start_time = time.time()

    file_type = verify_file(file_path)

    end_time = time.time()
    # If recognized, display info
    if file_type:
        print_file_info(file_path, file_type)

    # Print test result with timing
    print_test_result("File Verification", file_type is not None, end_time - start_time)
