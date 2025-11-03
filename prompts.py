FILE_SELECTION_PROMPT = """Look at this project and pick around 15-20 files that seem important.

Project: {project_name}
Total Files: {total_files}

Files:
{files_list}

Try to grab entry points, config stuff, main logic, routes, and helpers.
Return only the file paths, one per line."""

FILE_SUMMARY_PROMPT = """Read this code file and say what it does.

File: {filepath}
Language: {extension}
Lines: {lines}

Code:
{content}

Give 2-3 short lines on what it does and the main parts."""

README_GENERATION_PROMPT = """Make a README.md for this project.

Project: {name}
Files: {total_files}
Code Files: {code_files}
Languages: {languages}

File Notes:
{file_summaries}

Please include:
1. Title and what it is
2. Features (from the code)
3. Tech stack
4. How to install
5. How to run/use
6. Folder structure

Use normal markdown. Only use the info given here."""

REFINEMENT_PROMPT = """Make this README clearer and nicer.

{readme_draft}

Fix wording, small mistakes, and keep everything that matters. Return the full README."""

QUALITY_CHECK_PROMPT = """Give a score from 1-10 for this README.

{readme}

Think about clarity, correctness, formatting, usefulness, and overall feel.
Just return a number 1-10."""
