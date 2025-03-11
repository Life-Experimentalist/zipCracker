#!/bin/bash

requirements_file="requirements.txt"
freeze_color="\033[0;36m"
install_color="\033[0;32m"
reset_color="\033[0m"

function write_colorful_choice {
    local text=$1
    local color=$2
    echo -e "${color}${reset_color}"
}

# Check if requirements.txt exists
if [ ! -f "$requirements_file" ]; then
    # Ask the user what they want to do
    echo "requirements.txt not found."
    write_colorful_choice "(1) Freeze requirements to a file" "$freeze_color"
    write_colorful_choice "(2) Install from a different file" "$install_color"
    read -p "Enter your choice (1/2): " choice

    if [ "$choice" == "1" ]; then
        # Ask if versions are needed
        read -p "Do you want to include versions in the requirements file? (y/n): " version_choice

        if [ "$version_choice" == "y" ]; then
            # Freeze requirements with versions
            pip freeze > "$requirements_file"
        else
            # Freeze requirements without versions
            pip freeze | sed 's/==.*//' > "$requirements_file"
        fi

        echo "Requirements list frozen to > $requirements_file"
        exit 0  # Exit after freezing
    elif [ "$choice" == "2" ]; then
        # List available .txt files
        echo "Available .txt files in the current directory:"
        ls *.txt

        # Install from a different file
        read -p "Enter the name of the requirements file (including extension): " requirements_file
        if [ ! -f "$requirements_file" ]; then
            echo "File not found!"
            exit 1
        fi
    else
        echo "Invalid choice."
        exit 1
    fi
fi

# Install requirements with skipping
failed_packages=()

while IFS= read -r package; do
    if [ -n "$package" ]; then
        pip install "$package" --upgrade || {
            echo "Failed to install package: $package"
            failed_packages+=("$package")
        }
    fi
done < "$requirements_file"

if [ ${#failed_packages[@]} -ne 0 ]; then
    echo -e "\n--- Failed Packages ---"
    for package in "${failed_packages[@]}"; do
        echo "$package"
    done
fi

echo "Requirements installation completed."
