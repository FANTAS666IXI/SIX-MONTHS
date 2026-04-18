import subprocess
import sys
import os
import re


def run_command(command):
    try:
        # Run command and print output
        process = subprocess.run(
            command, shell=True, check=True, text=True, capture_output=True
        )
        print(process.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error: Failed to execute command {command}")
        print(e.stderr)
        sys.exit(1)


def update_latest_version(root_dir):
    readme_path = os.path.join(root_dir, "README.md")
    if not os.path.exists(readme_path):
        print(f"Error: README.md not found at {readme_path}")
        sys.exit(1)
    try:
        with open(readme_path, "r", encoding="utf-8") as f:
            content = f.read()
        # Find all 6-digit numbers
        matches = list(re.finditer(r"(\d{6})", content))
        if matches:
            # Get the last match
            last_match = matches[-1]
            current_ver_str = last_match.group(1)
            # Increment
            new_ver = int(current_ver_str) + 1
            new_ver_str = f"{new_ver:06d}"
            # Replace ONLY the last occurrence in the content
            start, end = last_match.span()
            new_content = content[:start] + new_ver_str + content[end:]
            with open(readme_path, "w", encoding="utf-8") as f:
                f.write(new_content)
            return new_ver_str
        print("Error: No 6-digit version number found in README.md")
        sys.exit(1)
    except Exception as e:
        print(f"Error: Could not update version: {e}")
        sys.exit(1)


def main():
    print("\n----- GIT AUTO COMMIT -----\n")
    # Determine the root directory (assuming script is in UTILS)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(os.path.dirname(script_dir))
    os.chdir(root_dir)
    print(f"Working directory: {root_dir}")
    # Check status FIRST (unstaged, untracked, staged)
    print("Status: Checking for changes...")
    status = subprocess.run(
        "git status --porcelain", shell=True, text=True, capture_output=True
    )
    if not status.stdout.strip():
        print("Cancelled: No changes to commit")
        sys.exit(0)
    else:
        print("Success: Changes found")
        # Increment version
        commit_title = update_latest_version(root_dir)
        # Add ALL changes
        print("Status: Adding changes...")
        run_command("git add .")
        print("Success: Added changes")
        # Commit
        print(f"Status: Committing {commit_title}...")
        run_command(f'git commit -m "{commit_title}"')
        print(f"Success: Committed {commit_title}")
        # Git Push
        print("Status: Pushing to remote...")
        run_command("git push")
        print("Success: Pushed to remote")
    print("\n----- END -----\n")


main()
