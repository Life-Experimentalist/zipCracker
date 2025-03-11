import os
import sys
import zipfile
import tarfile
import itertools
import string
import py7zr
import rarfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils.file_utils import is_zip_file, is_7z_file, is_rar_file, is_tar_file
from src.dictionary_attack import dictionary_attack
from src.brute_force_attack import brute_force_attack
from src.concurrent_attack import concurrent_attack


def log_result(file_path, result):
    print(result)
    with open(os.path.join(os.path.dirname(__file__), "passwords.txt"), "a") as f:
        f.write(f"{file_path}: {result}\n")


def dictionary_attack(zip_file, dict_file, file_type):
    def open_dict_file(dict_file):
        try:
            return open(dict_file, "r", encoding="utf-8")
        except UnicodeDecodeError:
            return open(dict_file, "r", encoding="latin-1")

    if file_type == "zip":
        with zipfile.ZipFile(zip_file) as zf:
            with open_dict_file(dict_file) as df:
                for line in df:
                    password = line.strip()
                    try:
                        zf.extractall(pwd=password.encode())
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except (RuntimeError, zipfile.BadZipFile):
                        continue
    elif file_type == "7z":
        with open_dict_file(dict_file) as df:
            for line in df:
                password = line.strip()
                try:
                    with py7zr.SevenZipFile(
                        zip_file, mode="r", password=password
                    ) as zf:
                        zf.extractall(path=".")
                        log_result(zip_file, f"Password found: {password}")
                        return True
                except (py7zr.Bad7zFile, ValueError):
                    continue
    elif file_type == "rar":
        with rarfile.RarFile(zip_file) as zf:
            with open_dict_file(dict_file) as df:
                for line in df:
                    password = line.strip()
                    try:
                        zf.extractall(pwd=password)
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except rarfile.BadRarFile:
                        continue
    elif file_type == "tar":
        with tarfile.open(zip_file, "r:*") as tf:
            with open_dict_file(dict_file) as df:
                for line in df:
                    password = line.strip()
                    try:
                        tf.extractall(path=".", members=None, numeric_owner=False)
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except tarfile.TarError:
                        continue
    log_result(zip_file, "Password not found.")
    return False


def brute_force_attack(zip_file, min_len, max_len, file_type):
    chars = string.ascii_letters + string.digits
    if file_type == "zip":
        with zipfile.ZipFile(zip_file) as zf:
            for length in range(min_len, max_len + 1):
                for password in itertools.product(chars, repeat=length):
                    password = "".join(password)
                    try:
                        zf.extractall(pwd=password.encode())
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except (RuntimeError, zipfile.BadZipFile):
                        continue
    elif file_type == "7z":
        with py7zr.SevenZipFile(zip_file, mode="r") as zf:
            for length in range(min_len, max_len + 1):
                for password in itertools.product(chars, repeat=length):
                    password = "".join(password)
                    try:
                        with py7zr.SevenZipFile(
                            zip_file, mode="r", password=password
                        ) as zf:
                            zf.extractall(path=".")
                            log_result(zip_file, f"Password found: {password}")
                            return True
                    except (py7zr.Bad7zFile, ValueError):
                        continue
    elif file_type == "rar":
        with rarfile.RarFile(zip_file) as zf:
            for length in range(min_len, max_len + 1):
                for password in itertools.product(chars, repeat=length):
                    password = "".join(password)
                    try:
                        zf.extractall(pwd=password)
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except rarfile.BadRarFile:
                        continue
    elif file_type == "tar":
        with tarfile.open(zip_file, "r:*") as tf:
            for length in range(min_len, max_len + 1):
                for password in itertools.product(chars, repeat=length):
                    password = "".join(password)
                    try:
                        tf.extractall(path=".", members=None, numeric_owner=False)
                        log_result(zip_file, f"Password found: {password}")
                        return True
                    except tarfile.TarError:
                        continue
    log_result(zip_file, "Password not found.")
    return False


def try_password(zf, password, file_type, zip_file):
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
    chars = string.ascii_letters + string.digits
    if file_type == "zip":
        with zipfile.ZipFile(zip_file) as zf:
            with ThreadPoolExecutor() as executor:
                futures = []
                for length in range(min_len, max_len + 1):
                    for password in itertools.product(chars, repeat=length):
                        password = "".join(password)
                        futures.append(
                            executor.submit(
                                try_password, zf, password, file_type, zip_file
                            )
                        )
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        log_result(zip_file, f"Password found: {result}")
                        return True
    elif file_type == "7z":
        with py7zr.SevenZipFile(zip_file, mode="r") as zf:
            with ThreadPoolExecutor() as executor:
                futures = []
                for length in range(min_len, max_len + 1):
                    for password in itertools.product(chars, repeat=length):
                        password = "".join(password)
                        futures.append(
                            executor.submit(
                                try_password, zf, password, file_type, zip_file
                            )
                        )
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        log_result(zip_file, f"Password found: {result}")
                        return True
    elif file_type == "rar":
        with rarfile.RarFile(zip_file) as zf:
            with ThreadPoolExecutor() as executor:
                futures = []
                for length in range(min_len, max_len + 1):
                    for password in itertools.product(chars, repeat=length):
                        password = "".join(password)
                        futures.append(
                            executor.submit(
                                try_password, zf, password, file_type, zip_file
                            )
                        )
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        log_result(zip_file, f"Password found: {result}")
                        return True
    elif file_type == "tar":
        with tarfile.open(zip_file, "r:*") as tf:
            with ThreadPoolExecutor() as executor:
                futures = []
                for length in range(min_len, max_len + 1):
                    for password in itertools.product(chars, repeat=length):
                        password = "".join(password)
                        futures.append(
                            executor.submit(
                                try_password, tf, password, file_type, zip_file
                            )
                        )
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        log_result(zip_file, f"Password found: {result}")
                        return True
    log_result(zip_file, "Password not found.")
    return False


def find_compressed_files(directory):
    compressed_files = []
    for file in os.listdir(directory):
        if file.endswith(
            (".zip", ".7z", ".rar", ".tar.gz", ".tgz", ".tar.bz2", ".tar.xz")
        ):
            compressed_files.append(os.path.join(directory, file))
    return compressed_files


def get_dictionary_path():
    default_dict_path = r"V:\Code\ProjectCode\Zip Cracker\realhuman_phill.txt"
    if os.path.exists(default_dict_path):
        return default_dict_path
    else:
        return input("Please provide the path to the dictionary file: ").strip('"')


if __name__ == "__main__":
    directory = os.path.dirname(os.path.abspath(__file__))
    compressed_files = find_compressed_files(directory)

    if not compressed_files:
        file_path = input(
            "No compressed files found in the current directory. Please provide the full path to the file: "
        ).strip('"')
        compressed_files = [file_path]

    for file_path in compressed_files:
        print(f"Checking file: {file_path}")  # Debugging information

        if is_zip_file(file_path):
            print("File is recognized as a zip file.")
            file_type = "zip"
        elif is_7z_file(file_path):
            print("File is recognized as a 7z file.")
            file_type = "7z"
        elif is_rar_file(file_path):
            print("File is recognized as a rar file.")
            file_type = "rar"
        elif is_tar_file(file_path):
            print("File is recognized as a tar file.")
            file_type = "tar"
        else:
            print("The file is not a supported compressed file.")
            continue

        dict_file = get_dictionary_path().strip('"')
        if dictionary_attack(file_path, dict_file, file_type):
            continue

        min_len = int(input("Enter the minimum length for brute force attack: "))
        max_len = int(input("Enter the maximum length for brute force attack: "))

        if brute_force_attack(file_path, min_len, max_len, file_type):
            continue

        if concurrent_attack(file_path, min_len, max_len, file_type):
            continue
