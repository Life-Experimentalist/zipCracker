import os
import string
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Directory paths
DICTIONARIES_DIR = os.getenv('DICTIONARIES_DIR', 'dictionaries')
FILES_DIR = os.getenv('FILES_DIR', 'files')
EXTRACTED_DIR = os.getenv('EXTRACTED_DIR', 'files/extracted')

# File extensions
SUPPORTED_EXTENSIONS = os.getenv('SUPPORTED_EXTENSIONS', '.zip,.7z,.rar,.tar.gz,.tgz,.tar.bz2,.tar.xz').split(',')

# Progress bar settings
PROGRESS_BAR_LENGTH = int(os.getenv('PROGRESS_BAR_LENGTH', 40))
PROGRESS_UPDATE_FREQUENCY = int(os.getenv('PROGRESS_UPDATE_FREQUENCY', 100))
PROGRESS_BAR_FILL = os.getenv('PROGRESS_BAR_FILL', '█')

# Character sets for attacks
CHAR_SET = os.getenv('CHAR_SET', string.ascii_letters + string.digits)

# Encodings to try
FILE_ENCODINGS = os.getenv('FILE_ENCODINGS', 'utf-8,latin-1,iso-8859-1,cp1252').split(',')

# Threading
MAX_WORKERS = int(os.getenv('MAX_WORKERS', os.cpu_count() or 4))
