# Project Files

## Core Scripts
- [`run.py`](run.py) - Main script runner
- [`main.py`](main.py) - Interactive file cracker
- [`install.py`](install.py) - Setup and dictionary downloader

## Source Files
All source files are in the [`src/`](src/) directory:
- [`src/verify_file.py`](src/verify_file.py) - File type verification
- [`src/dictionary_attack.py`](src/dictionary_attack.py) - Dictionary-based password cracking
- [`src/brute_force_attack.py`](src/brute_force_attack.py) - Brute force password cracking
- [`src/concurrent_attack.py`](src/concurrent_attack.py) - Multi-threaded password cracking
- [`src/io_utils.py`](src/io_utils.py) - UI and progress display utilities
- [`src/file_utils.py`](src/file_utils.py) - File handling utilities
- [`src/log_result.py`](src/log_result.py) - Result logging utilities
- [`src/stats.py`](src/stats.py) - Statistics tracking
- [`src/__init__.py`](src/__init__.py) - Package initializer

## Configuration
- [`.env`](.env) - Environment variables and settings

## Documentation
- [`README.md`](README.md) - Project documentation
- [`todo.md`](todo.md) - Development tasks and plans

## Directories
- [`dictionaries/`](dictionaries/) - Password dictionaries
- [`files/`](files/) - Test files and extracted content
- [`files/extracted/`](files/extracted/) - Extracted files from cracked archives
