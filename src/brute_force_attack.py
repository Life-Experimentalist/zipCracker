import os
import time
import zipfile
import itertools
import string
from src.utils.log_result import log_result
import rarfile
import py7zr
import tarfile
from src.utils.io_utils import (
    print_brute_force_progress,
    print_error,
    print_test_header,
    print_test_result,
    print_info,
    print_detailed_failure,
)
from src.utils.stats import AttackStats
from src.utils.config import CHAR_SET


def brute_force_attack(zip_file, min_len, max_len, file_type):
    chars = CHAR_SET
    stats = AttackStats()
    stats.start("Brute Force Attack")
    passwords_tried = 0

    combinations_tried = 0
    current_length = min_len

    def update_progress(length, current_password):
        nonlocal combinations_tried
        combinations_tried += 1
        if combinations_tried % 100 == 0:
            print_brute_force_progress(
                length, max_len, combinations_tried, current_password
            )

    try:
        if file_type == "zip":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            with zipfile.ZipFile(zip_file) as zf:
                try:
                    for length in range(min_len, max_len + 1):
                        current_length = length
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            update_progress(length, password)
                            try:
                                zf.extractall(path=extract_path, pwd=password.encode())
                                log_result(zip_file, f"Password found: {password}")
                                return True
                            except (RuntimeError, zipfile.BadZipFile):
                                continue
                except KeyboardInterrupt:
                    print("\n\nAttack interrupted! Summary:")
                    summary = stats.get_summary()
                    for k, v in summary.items():
                        print_info(f"{k}: {v}")
                    return False
                except Exception as e:
                    print_error(f"Error: {e}")
        elif file_type == "7z":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            with py7zr.SevenZipFile(zip_file, mode="r") as zf:
                try:
                    for length in range(min_len, max_len + 1):
                        current_length = length
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            update_progress(length, password)
                            try:
                                with py7zr.SevenZipFile(
                                    zip_file, mode="r", password=password
                                ) as zf:
                                    zf.extractall(path=extract_path)
                                    log_result(zip_file, f"Password found: {password}")
                                    return True
                            except (py7zr.Bad7zFile, ValueError):
                                continue
                except KeyboardInterrupt:
                    print("\n\nAttack interrupted! Summary:")
                    summary = stats.get_summary()
                    for k, v in summary.items():
                        print_info(f"{k}: {v}")
                    return False
                except Exception as e:
                    print_error(f"Error: {e}")
        elif file_type == "rar":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            with rarfile.RarFile(zip_file) as zf:
                try:
                    for length in range(min_len, max_len + 1):
                        current_length = length
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            update_progress(length, password)
                            try:
                                zf.extractall(path=extract_path, pwd=password)
                                log_result(zip_file, f"Password found: {password}")
                                return True
                            except rarfile.BadRarFile:
                                continue
                except KeyboardInterrupt:
                    print("\n\nAttack interrupted! Summary:")
                    summary = stats.get_summary()
                    for k, v in summary.items():
                        print_info(f"{k}: {v}")
                    return False
                except Exception as e:
                    print_error(f"Error: {e}")
        elif file_type == "tar":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            with tarfile.open(zip_file, "r:*") as tf:
                try:
                    for length in range(min_len, max_len + 1):
                        current_length = length
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            update_progress(length, password)
                            try:
                                tf.extractall(
                                    path=extract_path, members=None, numeric_owner=False
                                )
                                log_result(zip_file, f"Password found: {password}")
                                return True
                            except tarfile.TarError:
                                continue
                except KeyboardInterrupt:
                    print("\n\nAttack interrupted! Summary:")
                    summary = stats.get_summary()
                    for k, v in summary.items():
                        print_info(f"{k}: {v}")
                    return False
                except Exception as e:
                    print_error(f"Error: {e}")
        log_result(zip_file, "Password not found.")
        print_detailed_failure(
            "Brute force attack failed to find a valid password.",
            file_type=file_type,
            tried_ranges=f"{min_len} to {max_len}",
        )
        return False
    except KeyboardInterrupt:
        print_error("\nAttack interrupted by user.")
        return False
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
        return False


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 4:
        print("Usage: python brute_force_attack.py <zip_file> <min_len> <max_len>")
        sys.exit(1)

    zip_file = sys.argv[1].strip('"')
    min_len = int(sys.argv[2])
    max_len = int(sys.argv[3])

    print_test_header("Brute Force Attack Test")

    start_time = time.time()
    result = brute_force_attack(zip_file, min_len, max_len, "zip")
    end_time = time.time()

    print_test_result("Brute Force Attack", result, end_time - start_time)
