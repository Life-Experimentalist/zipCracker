import os


def log_result(file_path, result):
    print(result)
    log_file = os.path.join(os.path.dirname(__file__), "..", "passwords.md")
    if not os.path.exists(log_file):
        with open(log_file, "w") as f:
            f.write("# Cracked Passwords\n\n")
    with open(log_file, "a") as f:
        f.write(f"[{os.path.basename(file_path)}]({file_path}) - {result}\n")
