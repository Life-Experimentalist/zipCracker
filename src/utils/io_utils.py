from prettytable import PrettyTable
from colorama import Fore, Back, Style, init
from tqdm import tqdm
import os
import time
import sys
import threading
import string
import atexit
import signal

# Initialize colorama
init()


def print_header(text):
    """Print a formatted header."""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{text}{Style.RESET_ALL}")


def print_success(text):
    """Print success message in green."""
    print(f"{Fore.GREEN}{text}{Style.RESET_ALL}")


def print_error(text):
    """Print error message in red."""
    print(f"{Fore.RED}{text}{Style.RESET_ALL}")


def print_warning(text):
    """Print warning message in yellow."""
    print(f"{Fore.YELLOW}{text}{Style.RESET_ALL}")


def print_info(text):
    """Print info message in blue."""
    print(f"{Fore.BLUE}{text}{Style.RESET_ALL}")


def get_user_input(prompt, default=None):
    """Get user input with colored prompt."""
    if default:
        prompt = f"{prompt} [{default}]: "
    user_input = input(f"{Fore.GREEN}{prompt}{Style.RESET_ALL}")
    return user_input.strip() if user_input else default


def print_file_info(file_path, file_type):
    """Print file information in a formatted table."""
    table = PrettyTable()
    table.field_names = ["Property", "Value"]
    table.align = "l"
    table.add_row(["File Name", os.path.basename(file_path)])
    table.add_row(["File Type", file_type.upper()])
    table.add_row(["File Path", file_path])
    print(table)


def print_dictionary_options(dictionaries):
    """Print available dictionaries in a formatted table."""
    table = PrettyTable()
    table.field_names = ["#", "Dictionary", "Size"]
    table.align = "l"
    if isinstance(dictionaries, list):
        import os

        dicts_path = os.path.join(os.path.dirname(__file__), "..", "dictionaries")
        for i, name in enumerate(dictionaries, 1):
            try:
                size = os.path.getsize(os.path.join(dicts_path, name))
            except Exception:
                size = "N/A"
            table.add_row([i, name, size])
    else:
        for i, (name, info) in enumerate(dictionaries.items(), 1):
            table.add_row([i, name, info.get("size", "N/A")])
    print(table)


def print_results(results):
    """Print cracking results in a formatted table."""
    table = PrettyTable()
    table.field_names = ["File", "Method", "Result", "Time"]
    table.align = "l"
    for result in results:
        table.add_row(
            [
                result["file"],
                result["method"],
                result["password"] if result["success"] else "Failed",
                f"{result['time']:.2f}s",
            ]
        )
    print(table)


def print_test_header(test_name):
    """Print a test header with a formatted box."""
    width = len(test_name) + 4
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'='*width}")
    print(f"| {test_name} |")
    print(f"{'='*width}{Style.RESET_ALL}")


def print_test_result(test_name, result, time_taken=None):
    """Print the result of a test with timing information."""
    table = PrettyTable()
    table.field_names = ["Test", "Result", "Time"]
    table.align = "l"

    status = (
        f"{Fore.GREEN}PASS{Style.RESET_ALL}"
        if result
        else f"{Fore.RED}FAIL{Style.RESET_ALL}"
    )
    time_info = f"{time_taken:.2f}s" if time_taken else "N/A"

    table.add_row([test_name, status, time_info])
    print(table)


def print_detailed_failure(message, **details):
    """
    Prints an extended failure message with additional details.
    """
    print_error(message)
    for key, value in details.items():
        print_info(f"{key}: {value}")


def hide_cursor():
    """Hide the terminal cursor."""
    print("\033[?25l", end="", flush=True)


def show_cursor():
    """Show the terminal cursor."""
    print("\033[?25h", end="", flush=True)


class Spinner:
    """A simple spinner for showing ongoing activity."""

    def __init__(self, message="Processing"):
        self.spinner_chars = "/-\\|"
        self.message = message
        self.busy = False
        self.spinner_thread = None

    def __enter__(self):
        """Context manager entry point - starts the spinner."""
        hide_cursor()
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit point - stops the spinner."""
        self.stop()
        show_cursor()
        return False  # Propagate exceptions if any

    def spin(self):
        i = 0
        while self.busy:
            sys.stdout.write(f"\r{self.message} {self.spinner_chars[i]} ")
            sys.stdout.flush()
            time.sleep(0.1)
            i = (i + 1) % len(self.spinner_chars)

    def start(self):
        self.busy = True
        self.spinner_thread = threading.Thread(target=self.spin)
        self.spinner_thread.start()

    def stop(self):
        self.busy = False
        if self.spinner_thread:
            self.spinner_thread.join()
        sys.stdout.write("\r" + " " * (len(self.message) + 2) + "\r")
        sys.stdout.flush()


def show_spinner(message="Processing"):
    """Create and return a context manager for the spinner."""
    return Spinner(message)


def format_time(seconds):
    """Format time in seconds to HH:MM:SS."""
    if seconds > 365 * 24 * 60 * 60:  # More than a year
        return "∞"
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def create_progress_bar(total, desc):
    """Create a tqdm progress bar with custom formatting."""
    hide_cursor()
    return tqdm(
        total=total,
        desc=desc,
        bar_format="{desc} |{bar}| {percentage:3.0f}% [{n:,}/{total:,}] {elapsed}<{remaining}",
        dynamic_ncols=True,
        unit="passwords",
        leave=False,  # Don't leave the progress bar
    )


def create_dictionary_progress_bar(total, desc):
    """Create a tqdm progress bar specifically for dictionary attacks."""
    hide_cursor()
    return tqdm(
        total=total,
        desc=desc,
        bar_format="{desc} |{bar}| {percentage:3.0f}% [{n:,}/{total:,} words] {elapsed}<{remaining}",
        dynamic_ncols=True,
        unit="words",
        leave=False,
    )


def create_brute_force_progress_bar(total, desc):
    """Create a tqdm progress bar specifically for brute force attacks."""
    hide_cursor()
    return tqdm(
        total=total,
        desc=desc,
        bar_format="{desc} |{bar}| {percentage:3.0f}% [{n:,}/{total:,} combinations] {elapsed}<{remaining}",
        dynamic_ncols=True,
        unit="combinations",
        leave=False,
    )


def create_concurrent_progress_bar(total, desc):
    """Create a tqdm progress bar specifically for concurrent attacks."""
    hide_cursor()
    return tqdm(
        total=total,
        desc=desc,
        bar_format="{desc} |{bar}| {percentage:3.0f}% [{n:,}/{total:,} threads] {rate_fmt}",
        dynamic_ncols=True,
        unit="passwords",
        leave=False,
    )


def format_eta(eta_seconds):
    """Format ETA into readable time."""
    if eta_seconds > 365 * 24 * 60 * 60:  # More than a year
        return "∞"
    hours = int(eta_seconds // 3600)
    minutes = int((eta_seconds % 3600) // 60)
    seconds = int(eta_seconds % 60)
    return f"{hours:02d}h {minutes:02d}m {seconds:02d}s"


def print_progress_bar(iteration, total, prefix="", suffix="", length=50, fill="█"):
    """Print a progress bar using tqdm."""
    if not hasattr(print_progress_bar, "pbar"):
        print_progress_bar.pbar = create_progress_bar(total, prefix)
    else:
        print_progress_bar.pbar.set_description_str(prefix)

    # Update progress
    print_progress_bar.pbar.update(iteration - print_progress_bar.pbar.n)

    # Close and cleanup if complete or final
    if iteration >= total:
        print_progress_bar.pbar.close()
        show_cursor()
        if hasattr(print_progress_bar, "pbar"):
            delattr(print_progress_bar, "pbar")


def print_dictionary_progress(current, total, rate, eta_str=None):
    """Show dictionary attack progress using tqdm."""
    if not hasattr(print_dictionary_progress, "pbar"):
        desc = f"Dictionary attack ({rate:,.0f} words/s)"
        print_dictionary_progress.pbar = create_dictionary_progress_bar(total, desc)
    else:
        desc = f"Dictionary attack ({rate:,.0f} words/s)"
        print_dictionary_progress.pbar.set_description_str(desc)

    print_dictionary_progress.pbar.update(current - print_dictionary_progress.pbar.n)

    if current >= total:
        print_dictionary_progress.pbar.close()
        show_cursor()
        if hasattr(print_dictionary_progress, "pbar"):
            delattr(print_dictionary_progress, "pbar")


def print_brute_force_progress(current_length, max_length, combinations_tried, current):
    """Show brute force progress with current pattern."""
    if not hasattr(print_brute_force_progress, "pbar"):
        desc = f"Brute force (length {current_length}/{max_length})"
        total_combinations = sum(
            len(string.ascii_letters + string.digits) ** i
            for i in range(current_length, max_length + 1)
        )
        print_brute_force_progress.pbar = create_brute_force_progress_bar(
            total_combinations, desc
        )
    else:
        desc = f"Brute force (length {current_length}/{max_length}, testing: {current})"
        print_brute_force_progress.pbar.set_description_str(desc)

    print_brute_force_progress.pbar.update(1)

    if combinations_tried >= print_brute_force_progress.pbar.total:
        print_brute_force_progress.pbar.close()
        show_cursor()
        if hasattr(print_brute_force_progress, "pbar"):
            delattr(print_brute_force_progress, "pbar")


def print_concurrent_progress(active_threads, total_threads, passwords_per_sec):
    """Show concurrent attack progress with thread utilization."""
    if not hasattr(print_concurrent_progress, "pbar"):
        desc = f"Concurrent attack ({passwords_per_sec:,.0f} p/s)"
        print_concurrent_progress.pbar = create_concurrent_progress_bar(
            total_threads, desc
        )
    else:
        desc = f"Concurrent attack ({passwords_per_sec:,.0f} p/s)"
        print_concurrent_progress.pbar.set_description_str(desc)

    print_concurrent_progress.pbar.update(
        active_threads - print_concurrent_progress.pbar.n
    )

    if active_threads >= total_threads:
        print_concurrent_progress.pbar.close()
        show_cursor()
        if hasattr(print_concurrent_progress, "pbar"):
            delattr(print_concurrent_progress, "pbar")


def cleanup_on_interrupt():
    """Clean up terminal state on interrupt."""
    show_cursor()
    print("\n")  # Move to new line to keep output clean


# Register cleanup for any unhandled interrupts
atexit.register(show_cursor)
signal.signal(
    signal.SIGINT,
    lambda x, y: (cleanup_on_interrupt(), signal.default_int_handler(x, y)),
)
