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
        logger.error(f"File {repo_file} already exists.  Delete it first")
        return 1

    with open(repo_file, 'w') as f:
        yaml.dump({'config': config, 'repos': {}}, f)


if __name__ == "__main__":
    sys.exit(main())
