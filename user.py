import subprocess
import tempfile
from pathlib import Path
from datetime import datetime


REPO_URL = "https://github.com/busaganimadhusudhan/Addingusers.git"
FILE_PATH = "job-capacity.yaml"
BASE_BRANCH = "main"


def run(repo, *cmd):
    result = subprocess.run(
        cmd,
        cwd=repo,
        check=True,
        text=True,
        capture_output=True
    )

    return result.stdout.strip()


# Get users
users = [
    user.strip()
    for user in input(
        "Enter users (comma-separated): "
    ).split(",")
    if user.strip()
]

if not users:
    raise SystemExit("No users given")


# Create branch name
branch = f"add-users-{datetime.now():%Y%m%d-%H%M%S}"

print(f"Branch: {branch}")


with tempfile.TemporaryDirectory() as tmp:

    repo = Path(tmp) / "repo"

    # Clone repository
    print("Cloning repository...")

    subprocess.run(
        [
            "git",
            "clone",
            REPO_URL,
            str(repo)
        ],
        check=True
    )

    print("Repository cloned")

    # Create new branch
    print("Creating branch...")

    run(
        repo,
        "git",
        "switch",
        "-c",
        branch
    )

    print(f"Created branch: {branch}")

    # Find YAML file
    file = repo / FILE_PATH

    if not file.exists():
        raise SystemExit(
            f"File not found: {file}"
        )

    # Read YAML
    content = file.read_text()

    # Find users section
    target = "  users:"

    if target not in content:
        raise SystemExit(
            "users section not found"
        )

    # Find users that are not already present
    new_users = [
        user
        for user in users
        if f"    - '{user}'" not in content
    ]

    if not new_users:
        raise SystemExit(
            "All users already exist"
        )

    # Create YAML lines
    lines = "\n".join(
        f"    - '{user}'"
        for user in new_users
    )

    # Add users below "users:"
    new_content = content.replace(
        target,
        f"{target}\n{lines}",
        1
    )

    # Write file
    file.write_text(new_content)

    print("YAML file updated")

    # Git add
    run(
        repo,
        "git",
        "add",
        FILE_PATH
    )

    # Git commit
    run(
        repo,
        "git",
        "commit",
        "-m",
        "Add users"
    )

    print("Changes committed")

    # Push branch
    run(
        repo,
        "git",
        "push",
        "-u",
        "origin",
        branch
    )

    print("Branch pushed to GitHub")

    # Create PR
    pr_url = run(
        repo,
        "gh",
        "pr",
        "create",
        "--base",
        BASE_BRANCH,
        "--head",
        branch,
        "--title",
        "Add users",
        "--body",
        "Added:\n\n"
        + "\n".join(
            f"- {user}"
            for user in new_users
        )
    )

    print(f"\nPR created: {pr_url}")