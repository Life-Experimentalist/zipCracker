import os
import zipfile
import py7zr
import rarfile
import tarfile
import gzip
import sys
import time
from src.utils.log_result import log_result
from src.utils.io_utils import (
    print_dictionary_progress,
    print_test_header,
    print_test_result,
    print_info,
    print_error,
    print_detailed_failure,
    print_progress_bar,
    show_spinner,
)
from src.utils.config import (
    EXTRACTED_DIR,
    FILE_ENCODINGS,
    PROGRESS_BAR_LENGTH,
    PROGRESS_UPDATE_FREQUENCY,
)
from src.utils.stats import AttackStats


def read_dictionary_file(dict_file):
    """Read dictionary file with proper encoding handling."""
    try:
        if dict_file.endswith(".gz"):
            with gzip.open(dict_file, "rt", encoding="latin-1", errors="ignore") as f:
                return [line.strip() for line in f]
        else:
            for encoding in FILE_ENCODINGS:
                try:
                    with open(dict_file, "r", encoding=encoding, errors="ignore") as f:
                        return [line.strip() for line in f]
                except UnicodeDecodeError:
                    continue
            raise ValueError(
                f"Could not read dictionary file with any encoding: {dict_file}"
            )
    except KeyboardInterrupt:
        from src.utils.io_utils import show_cursor

        show_cursor()  # Ensure cursor is restored
        print("\nDictionary loading interrupted!")
        raise


def dictionary_attack(zip_file, dict_file, file_type):
    """
    Perform dictionary attack on the compressed file.

    Args:
        zip_file (str): Path to the compressed file
        dict_file (str): Absolute path to the dictionary file
        file_type (str): Type of compression ('zip', '7z', 'rar', 'tar')
    """
    stats = AttackStats()
    stats.start("Dictionary Attack")

    try:
        with show_spinner("Loading dictionary...") as spinner:
            passwords = read_dictionary_file(dict_file)
        total_passwords = len(passwords)
        print_info(f"Loaded {total_passwords:,} passwords from dictionary")
    except KeyboardInterrupt:
        print("\nAttack interrupted during dictionary loading!")
        return False
    except Exception as e:
        print_error(f"Error reading dictionary file: {e}")
        return False

    checked_passwords = 0
    start_time = time.time()

    def update_progress():
        current_time = time.time()
        elapsed = current_time - start_time
        rate = checked_passwords / elapsed if elapsed > 0 else 0
        remaining_passwords = total_passwords - checked_passwords
        eta = remaining_passwords / rate if rate > 0 else 0

        # Cap the ETA at a reasonable maximum (e.g., 1 year in seconds)
        max_eta = 365 * 24 * 60 * 60  # 1 year in seconds
        eta = min(eta, max_eta)

        eta_str = f"ETA: {int(eta//3600)}h {int((eta%3600)//60)}m {int(eta%60)}s"
        print_dictionary_progress(checked_passwords, total_passwords, rate, eta_str)
        return current_time

    try:
        if file_type == "zip":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join(EXTRACTED_DIR, filename)
            os.makedirs(extract_path, exist_ok=True)
            for i, password in enumerate(passwords, 1):
                stats.update(i, current_password=password)
                checked_passwords += 1
                if (
                    checked_passwords % PROGRESS_UPDATE_FREQUENCY == 0
                ):  # Update progress every 100 attempts
                    update_progress()
                try:
                    with zipfile.ZipFile(zip_file) as zf:
                        zf.extractall(path=extract_path, pwd=password.encode())
                        sys.stdout.write(
                            "\n"
                        )  # Move to next line before success message
                        log_result(zip_file, f"Password found: {password}")
                        return True
                except (RuntimeError, zipfile.BadZipFile):
                    continue
                except KeyboardInterrupt:
                    sys.stdout.write("\n")  # Move to next line before interrupt message
                    print("\n\nAttack interrupted! Summary:")
                    summary = stats.get_summary()
                    for k, v in summary.items():
                        print_info(f"{k}: {v}")
                    return False
        elif file_type == "7z":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join(EXTRACTED_DIR, filename)
            os.makedirs(extract_path, exist_ok=True)
            for i, password in enumerate(passwords, 1):
                stats.update(i, current_password=password)
                checked_passwords += 1
                if (
                    checked_passwords % PROGRESS_UPDATE_FREQUENCY == 0
                ):  # Update progress every 100 attempts
                    update_progress()
                try:
                    with py7zr.SevenZipFile(
                        zip_file, mode="r", password=password
                    ) as zf:
                        zf.extractall(path=extract_path)
                        sys.stdout.write(
                            "\n"
                        )  # Move to next line before success message
                        log_result(zip_file, f"Password found: {password}")
                        return True
                except (py7zr.Bad7zFile, ValueError):
                    continue
                except KeyboardInterrupt:
                    sys.stdout.write("\n")  # Move to next line before interrupt message
                    print("\n\nAttack interrupted! Summary:")
                    summary = stats.get_summary()
                    for k, v in summary.items():
                        print_info(f"{k}: {v}")
                    return False
        elif file_type == "rar":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join(EXTRACTED_DIR, filename)
            os.makedirs(extract_path, exist_ok=True)

            with rarfile.RarFile(zip_file) as zf:
                for i, password in enumerate(passwords, 1):
                    stats.update(i, current_password=password)
                    checked_passwords += 1
                    if (
                        checked_passwords % PROGRESS_UPDATE_FREQUENCY == 0
                    ):  # Update progress every 100 attempts
                        update_progress()
                    try:
                        zf.extractall(path=extract_path, pwd=password)
                        sys.stdout.write(
                            "\n"
                        )  # Move to next line before success message
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except rarfile.BadRarFile:
                        continue
                    except KeyboardInterrupt:
                        sys.stdout.write(
                            "\n"
                        )  # Move to next line before interrupt message
                        print("\n\nAttack interrupted! Summary:")
                        summary = stats.get_summary()
                        for k, v in summary.items():
                            print_info(f"{k}: {v}")
                        return False
        elif file_type == "tar":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join(EXTRACTED_DIR, filename)
            os.makedirs(extract_path, exist_ok=True)

            with tarfile.open(zip_file, "r:*") as tf:
                for i, password in enumerate(passwords, 1):
                    stats.update(i, current_password=password)
                    checked_passwords += 1
                    if (
                        checked_passwords % PROGRESS_UPDATE_FREQUENCY == 0
                    ):  # Update progress every 100 attempts
                        update_progress()
                    try:
                        tf.extractall(
                            path=extract_path, members=None, numeric_owner=False
                        )
                        sys.stdout.write(
                            "\n"
                        )  # Move to next line before success message
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except tarfile.TarError:
                        continue
                    except KeyboardInterrupt:
                        sys.stdout.write(
                            "\n"
                        )  # Move to next line before interrupt message
                        print("\n\nAttack interrupted! Summary:")
                        summary = stats.get_summary()
                        for k, v in summary.items():
                            print_info(f"{k}: {v}")
                        return False

        log_result(zip_file, "Password not found.")
        print_detailed_failure(
            "Dictionary attack failed to crack the file.",
            file_type=file_type,
            dictionary_file=dict_file,
            total_passwords=total_passwords,
            passwords_checked=checked_passwords,
            time_taken=f"{time.time() - start_time:.1f}s",
        )
        return False
    except KeyboardInterrupt:
        print_error("\nAttack interrupted by user.")
        return False
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python dictionary_attack.py <zip_file> <dict_file>")
        sys.exit(1)

    zip_file = sys.argv[1].strip('"')
    dict_file = sys.argv[2].strip('"')

    print_test_header("Dictionary Attack Test")
    start_time = time.time()
    result = dictionary_attack(zip_file, dict_file, "zip")
    end_time = time.time()
    print_test_result("Dictionary Attack", result, end_time - start_time)
