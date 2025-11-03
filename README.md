[![Readme Gen](https://img.shields.io/badge/generated%20with-readme--gen-blue)](https://github.com/kxSharma/readme-gen)
---

# readme-gen

`readme-gen` is a Python tool designed to automatically generate and enhance README files for software projects. By analyzing the project's structure and content, it creates a comprehensive README that highlights important files and provides a detailed summary of the project's components.

## Features

- **Automated README Generation**: Uses a series of agents to draft and refine a README file.
- **Project Analysis**: Examines a project directory to identify and categorize files, excluding unnecessary ones using `.gitignore`.
- **File Importance Scoring**: Identifies key files based on predefined patterns and extensions.
- **GitHub Integration**: Manages GitHub repositories by cloning and cleaning up as needed.
- **Configurable Settings**: Allows customization of file patterns, AI models, and token limits for summaries.
- **User Interaction**: Offers colored console output for status messages and manages user interactions for backup and cleanup.

## Tech Stack

- **Languages**: Python
- **AI Models**: Utilizes popular AI models for language processing (as specified in `config.py`).

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd readme-gen
   ```

2. Install the required dependencies (if specified in a `requirements.txt` file):
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Execute the main script to generate a `README.md` file for a specified GitHub repository or local project directory:
   ```bash
   python main.py <path-to-local-project-or-github-url>
   ```

2. Follow the on-screen prompts to complete the README generation process.

## Folder Structure

- **agents.py**: Defines the workflow for generating and refining the README.
- **analyzer.py**: Analyzes the project directory and identifies important files.
- **config.py**: Contains configuration settings for file patterns, AI models, and token limits.
- **git_utils.py**: Provides utility functions for handling GitHub repositories.
- **main.py**: The main script for generating the `README.md` file.

This project consists of 11 files in total, with 8 being code files written in Python.