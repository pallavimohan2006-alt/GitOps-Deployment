import subprocess
import time
import os

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
BRANCH = "main"
CHECK_INTERVAL = 30


def run_command(command):
    return subprocess.run(
        command,
        cwd=PROJECT_DIR,
        check=True,
        text=True
    )


def sync_deployment():

    print("\nChecking GitHub for changes...")

    try:
        # Fetch latest changes from GitHub
        run_command(["git", "fetch", "origin", BRANCH])

        # Get latest GitHub commit
        remote_commit = subprocess.check_output(
            ["git", "rev-parse", f"origin/{BRANCH}"],
            cwd=PROJECT_DIR,
            text=True
        ).strip()

        # Get local commit
        local_commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT_DIR,
            text=True
        ).strip()

        # Update local repository if GitHub has changed
        if remote_commit != local_commit:

            print("New changes detected!")

            run_command([
                "git", "pull", "--ff-only",
                "origin", BRANCH
            ])

        else:
            print("No new GitHub changes.")

        # Validate Kubernetes configuration
        print("Validating Kubernetes files...")

        run_command([
            "kubectl", "apply",
            "--dry-run=server",
            "-f", "kubernetes/"
        ])

        # Apply configurations to Minikube
        print("Applying Kubernetes configurations...")

        run_command([
            "kubectl", "apply",
            "-f", "kubernetes/"
        ])

        print("Deployment synchronized successfully!")

    except subprocess.CalledProcessError as error:
        print("Synchronization failed:", error)


if __name__ == "__main__":

    print("GitOps Automation Controller Started")

    while True:

        sync_deployment()

        print(f"Next check in {CHECK_INTERVAL} seconds.")

        time.sleep(CHECK_INTERVAL)
