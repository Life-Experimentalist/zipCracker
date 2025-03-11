import os
import tarfile
import time
import zipfile
import itertools
import string
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import rarfile
import py7zr
from src.utils.log_result import log_result
from src.utils.io_utils import (
    print_concurrent_progress,
    print_error,
    print_test_header,
    print_test_result,
    print_info,
    print_detailed_failure,
)
from src.utils.stats import AttackStats
from src.utils.config import CHAR_SET


def try_password(zf, password, file_type):
    try:
        if file_type == "zip":
            zf.extractall(pwd=password.encode())
        elif file_type == "7z":
            zf.extractall(path=".", password=password)
        elif file_type == "rar":
            zf.extractall(pwd=password)
        elif file_type == "tar":
            zf.extractall(path=".", members=None, numeric_owner=False)
        return password
    except (
        RuntimeError,
        zipfile.BadZipFile,
        py7zr.Bad7zFile,
        rarfile.BadRarFile,
        tarfile.TarError,
    ):
        return None


def concurrent_attack(zip_file, min_len, max_len, file_type):
    stats = AttackStats()
    stats.start("Concurrent Attack")
    passwords_tried = 0
    chars = CHAR_SET
    try:
        if file_type == "zip":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            def worker(password):
                try:
                    with zipfile.ZipFile(zip_file) as zf:
                        zf.extractall(path=extract_path, pwd=password.encode())
                except (RuntimeError, zipfile.BadZipFile):
                    pass

            def update_progress(executor):
                active = len([f for f in futures if not f.done()])
                passwords_per_sec = passwords_tried / (time.time() - start_time)
                print_concurrent_progress(
                    active, executor._max_workers, passwords_per_sec
                )

            try:
                with ThreadPoolExecutor() as executor:
                    futures = []
                    start_time = time.time()
                    for length in range(min_len, max_len + 1):
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            if passwords_tried % 100 == 0:
                                update_progress(executor)
                            futures.append(executor.submit(worker, password))
                    try:
                        for future in as_completed(futures):
                            result = future.result()
                            if result:
                                log_result(zip_file, f"Password found: {result}")
                                return True
                    except KeyboardInterrupt:
                        print("\n\nAttack interrupted! Summary:")
                        summary = stats.get_summary()
                        for k, v in summary.items():
                            print_info(f"{k}: {v}")
                        executor.shutdown(wait=False)
                        return False
            except Exception as e:
                print_error(f"Error: {e}")
            return False
        elif file_type == "7z":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            def worker(password):
                try:
                    with py7zr.SevenZipFile(
                        zip_file, mode="r", password=password
                    ) as zf:
                        zf.extractall(path=extract_path)
                except (py7zr.Bad7zFile, ValueError):
                    pass

            def update_progress(executor):
                active = len([f for f in futures if not f.done()])
                passwords_per_sec = passwords_tried / (time.time() - start_time)
                print_concurrent_progress(
                    active, executor._max_workers, passwords_per_sec
                )

            try:
                with ThreadPoolExecutor() as executor:
                    futures = []
                    start_time = time.time()
                    for length in range(min_len, max_len + 1):
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            if passwords_tried % 100 == 0:
                                update_progress(executor)
                            futures.append(executor.submit(worker, password))
                    try:
                        for future in as_completed(futures):
                            result = future.result()
                            if result:
                                log_result(zip_file, f"Password found: {result}")
                                return True
                    except KeyboardInterrupt:
                        print("\n\nAttack interrupted! Summary:")
                        summary = stats.get_summary()
                        for k, v in summary.items():
                            print_info(f"{k}: {v}")
                        executor.shutdown(wait=False)
                        return False
            except Exception as e:
                print_error(f"Error: {e}")
            return False
        elif file_type == "rar":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            def worker(password):
                try:
                    with rarfile.RarFile(zip_file) as zf:
                        zf.extractall(path=extract_path, pwd=password)
                except rarfile.BadRarFile:
                    pass

            def update_progress(executor):
                active = len([f for f in futures if not f.done()])
                passwords_per_sec = passwords_tried / (time.time() - start_time)
                print_concurrent_progress(
                    active, executor._max_workers, passwords_per_sec
                )

            try:
                with ThreadPoolExecutor() as executor:
                    futures = []
                    start_time = time.time()
                    for length in range(min_len, max_len + 1):
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            if passwords_tried % 100 == 0:
                                update_progress(executor)
                            futures.append(executor.submit(worker, password))
                    try:
                        for future in as_completed(futures):
                            result = future.result()
                            if result:
                                log_result(zip_file, f"Password found: {result}")
                                return True
                    except KeyboardInterrupt:
                        print("\n\nAttack interrupted! Summary:")
                        summary = stats.get_summary()
                        for k, v in summary.items():
                            print_info(f"{k}: {v}")
                        executor.shutdown(wait=False)
                        return False
            except Exception as e:
                print_error(f"Error: {e}")
            return False
        elif file_type == "tar":
            filename = os.path.splitext(os.path.basename(zip_file))[0]
            extract_path = os.path.join("files", "extracted", filename)
            os.makedirs(extract_path, exist_ok=True)

            def worker(password):
                try:
                    with tarfile.open(zip_file, "r:*") as tf:
                        tf.extractall(
                            path=extract_path, members=None, numeric_owner=False
                        )
                except tarfile.TarError:
                    pass

            def update_progress(executor):
                active = len([f for f in futures if not f.done()])
                passwords_per_sec = passwords_tried / (time.time() - start_time)
                print_concurrent_progress(
                    active, executor._max_workers, passwords_per_sec
                )

            try:
                with ThreadPoolExecutor() as executor:
                    futures = []
                    start_time = time.time()
                    for length in range(min_len, max_len + 1):
                        for password in itertools.product(chars, repeat=length):
                            password = "".join(password)
                            passwords_tried += 1
                            stats.update(passwords_tried, length, password)

                            if passwords_tried % 100 == 0:
                                update_progress(executor)
                            futures.append(executor.submit(worker, password))
                    try:
                        for future in as_completed(futures):
                            result = future.result()
                            if result:
                                log_result(zip_file, f"Password found: {result}")
                                return True
                    except KeyboardInterrupt:
                        print("\n\nAttack interrupted! Summary:")
                        summary = stats.get_summary()
                        for k, v in summary.items():
                            print_info(f"{k}: {v}")
                        executor.shutdown(wait=False)
                        return False
            except Exception as e:
                print_error(f"Error: {e}")
            return False
    except KeyboardInterrupt:
        print("\n\nAttack interrupted! Summary:")
        summary = stats.get_summary()
        for k, v in summary.items():
            print_info(f"{k}: {v}")
        return False
    log_result(zip_file, "Password not found.")
    print_detailed_failure(
        "Concurrent attack failed to find a valid password.",
        file_type=file_type,
        tried_ranges=f"{min_len} to {max_len}",
        concurrency="ThreadPoolExecutor",
    )
    return False


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python concurrent_attack.py <zip_file> <min_len> <max_len>")
        sys.exit(1)

    print_test_header("Concurrent Attack Test")
    zip_file = sys.argv[1].strip('"')
    min_len = int(sys.argv[2])
    max_len = int(sys.argv[3])

    end_time = time.time()
    result = concurrent_attack(zip_file, min_len, max_len, "zip")
    start_time = time.time()
    print_test_result("Concurrent Attack", result, end_time - start_time)
