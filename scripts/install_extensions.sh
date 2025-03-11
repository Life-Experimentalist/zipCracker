#!/bin/bash

extensions_file="extensions.txt"
freeze_color="\033[0;36m"
install_color="\033[0;32m"
reset_color="\033[0m"

function write_colorful_choice {
    local text=$1
    local color=$2
    echo -e "${color}${reset_color}"
}

# Check if extensions.txt exists
if [ ! -f "$extensions_file" ]; then
    # Ask the user what they want to do
    echo "extensions.txt not found."
    write_colorful_choice "(1) Freeze extensions to a file" "$freeze_color"
    write_colorful_choice "(2) Install from a different file" "$install_color"
    read -p "Enter your choice (1/2): " choice

    if [ "$choice" == "1" ]; then
        # Freeze extensions to a file
        code --list-extensions > "$extensions_file"
        echo "Extensions list frozen to > $extensions_file"
        exit 0  # Exit after freezing
    elif [ "$choice" == "2" ]; then
        # List available .txt files
        echo "Available .txt files in the current directory:"
        ls *.txt

        # Install from a different file
        read -p "Enter the name of the extensions file (including extension): " extensions_file
        if [ ! -f "$extensions_file" ]; then
            echo "File not found!"
            exit 1
        fi
    else
        echo "Invalid choice."
        exit 1
    fi
fi

# Read extensions.txt and install each extension
while IFS= read -r extension; do
    if [ -n "$extension" ]; then
        code --install-extension "$extension" || echo "Failed to install extension: $extension"
    fi
done < "$extensions_file"

echo "Extension installation completed."
