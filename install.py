import os
import sys
import requests
from tqdm import tqdm


def install_requirements():
    os.system("pip install py7zr rarfile tqdm colorama prettytable python-dotenv")


def download_file(url, dest):
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get("content-length", 0))
    block_size = 1024
    t = tqdm(total=total_size, unit="iB", unit_scale=True)
    with open(dest, "wb") as file:
        for data in response.iter_content(block_size):
            t.update(len(data))
            file.write(data)
    t.close()


def download_dictionaries():
    dictionaries = {
        "small": {
            "url": "https://crackstation.net/files/crackstation-human-only.txt.gz",
            "size": "247 MiB compressed, 684 MiB uncompressed",
        },
        "large": {
            "url": "https://crackstation.net/files/crackstation.txt.gz",
            "size": "4.2 GiB compressed, 15 GiB uncompressed",
        },
    }
    print("Available dictionaries:")
    for key, info in dictionaries.items():
        print(f"{key} ({info['size']}): {info['url']}")

    choice = (
        input(
            "Which dictionary do you want to download? (small/large) [recommended: small]: "
        )
        .strip()
        .lower()
    )
    if choice not in dictionaries:
        print("Invalid choice. Exiting.")
        sys.exit(1)

    url = dictionaries[choice]["url"]
    dest = os.path.join("dictionaries", os.path.basename(url))
    os.makedirs("dictionaries", exist_ok=True)
    print(f"Downloading {choice} dictionary...")
    download_file(url, dest)
    print(f"Downloaded {choice} dictionary to {dest}")


if __name__ == "__main__":
    install_requirements()
    download_dictionaries()
    print("Setup complete.")
