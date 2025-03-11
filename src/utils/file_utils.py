def is_zip_file(file_path):
    try:
        with open(file_path, "rb") as file:
            file_signature = file.read(4)
            return file_signature == b"PK\x03\x04"
    except Exception:
        return False


def is_7z_file(file_path):
    return file_path.endswith(".7z")


def is_rar_file(file_path):
    return file_path.endswith(".rar")


def is_tar_file(file_path):
    return file_path.endswith((".tar.gz", ".tgz", ".tar.bz2", ".tar.xz"))
