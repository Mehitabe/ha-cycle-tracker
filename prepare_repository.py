"""Fill repository metadata before publishing. Does not access GitHub."""
import argparse
import json
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("owner", help="Your GitHub account or organization")
parser.add_argument("--repo", default="ha-cycle-tracker")
args = parser.parse_args()
if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,38})", args.owner):
    parser.error("Invalid GitHub owner")
if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,99}", args.repo):
    parser.error("Invalid GitHub repository name")
root = Path(__file__).resolve().parent
manifest = root / "custom_components/cycle_tracker/manifest.json"
data = json.loads(manifest.read_text())
url = f"https://github.com/{args.owner}/{args.repo}"
data["documentation"] = url
data["issue_tracker"] = url + "/issues"
data["codeowners"] = ["@" + args.owner]
manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
print("Repository metadata updated:", url)
print("Create a public repository and upload the project files. See docs/PUBLISH_PL.md.")
