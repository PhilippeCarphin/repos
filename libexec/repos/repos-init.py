#!/usr/bin/env python3
import sys
import yaml
import argparse
import os
import _repos_logging

logger = _repos_logging.logger

def arg_parser():
    p = argparse.ArgumentParser(description="Create an initial config file")
    p.add_argument("-F", help="Specify alternate file to ~/.config/repos.yml")
    return p

def get_args():
    p = arg_parser()

    if "FROM_REPOS" in os.environ:
        logger.debug(f"Called by repos executable by doing 'repos add'")

    args = p.parse_args()

    return args

def main():
    args = get_args()

    config = {
        'color': True,
        'domains': {
            'gitlab.com': ['torvalds'],
            'github.com': ['philippecarphin']
        },
        'remove-dot-git': True,
        'repo-dir': os.path.expanduser('~/Repositories'),
        'repo-dir-scheme': 'url',
        'no-fetch': False
    }

    repo_file = args.F if args.F else os.path.expanduser("~/.config/repos.yml")

    if os.path.isfile(repo_file):
        logger.error(f"File {repo_file} already exists.")
        return 1

    with open(repo_file, 'w') as f:
        yaml.dump({'config': config, 'repos': {}}, f)

    print(f"""Your repofile `{repo_file}` has been created
- Adding repos:
  - CD to the repo and run `repos add`.  The basename of the repos's path
    will be used as the name.
  - Use `repos find` to search for repos and add them (see `repos help find`).
  - The `repos clone URL` command clones repos into `repo-dir` and adds them.
- CD-ing to repos: The feature I use most is the `rcd NAME` command:
  - `rcd NAME/REST...` will CD to `REPO_DIR/REST...`
  - The autocomplete for `rcd` is one of the autocomplete functions that I am
    most proud of.  Not only does it autocomplete names of repos but it also
    autocompletes directories within repos.
- Repos overview:  Run the command `repos [-j N]` to get a report of the state
  of all your registered repos.
  - By default, repos are only shown if they have staged/unstaged changes,
    untracked files, or the currently checked out branch is ahead/behind its
    remote counterpart.
  - CD to a repo and run `repos ignore` to set its ignore flag to 'true'.  Then
    that repo will not be shown even if its currently checked out branch is
    behind its remote counterpart.  Staged/unstaged changes or untracked files
    will still cause the repo to be shown.
  - This command is useful just for the fact that it will run `git fetch` in all
    your repos.
- The `domains` part of the repo file is only used to autocomplete domains and
  usernames for the URLs in `repos clone URL` commands.

For more info, please consult the manpages with `man repos`, `repos help
SUBCOMMAND`, and `man rcd`.
""")


if __name__ == "__main__":
    sys.exit(main())
