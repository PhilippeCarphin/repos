#!/usr/bin/env python3
import yaml
import os
import sys
import argparse
import logging
import _repos_logging
import _repos_base

logger = _repos_logging.logger

def arg_parser():
    # Parser is separate from get_args for sphinx doc
    p = argparse.ArgumentParser(description="Set the ignore flag of a repo to true")
    p.add_argument("-F", help="Specify alternate file to ~/.config/repos.yml", default=os.path.expanduser('~/.config/repos.yml'))
    p.add_argument("--name", help="Specify name for repo in config file.  Defaults to basename(os.getcwd())")
    p.add_argument("--debug", action='store_true')
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--get", help="Get comment for repo", action='store_true')
    action.add_argument("--set", help="Set comment for repo", metavar='COMMENT')
    action.add_argument("--clear", help="Remove comment from repo", action='store_true')
    return p

def get_args():
    args = arg_parser().parse_args()
    if args.set == "":
        p.error("Use --del to remove comments")
    if args.debug:
        logger.setLevel(logging.DEBUG)
    return args

def main():
    args = get_args()
    database = _repos_base.load_config(args.F)

    # Get name and repo object
    if args.name:
        if args.name not in database['repos']:
            logger.error(f"No repo with name '{args.name}' in repo file '{args.F}'")
            return 1
        repo = database['repos'][args.name]
    else:
        name, repo = _repos_base.get_registered_repo_by_path(database,os.getcwd())
        if name is None:
            logger.error(f"No --name provided and could not find repo root starting at PWD")
            return 1
        logger.info(f"Using '{name}' as repo name to commment")

    # Perform action on repo
    if args.set or args.clear:
        if args.set:
            if 'comment' in repo:
                logger.warning(f"Replacing previous comment '{repo['comment']}'")
            logger.info(f"Setting comment to '{args.set}'")
            repo['comment'] = args.set
        elif args.clear:
            if 'comment'in repo:
                logger.info(f"Removing comment '{repo['comment']}'")
                del repo['comment']
        _repos_base.save_config(database, args.F)
    elif args.get:
        if 'comment' in repo:
            print(repo['comment'])
        else:
            logger.error(f"The repo '{args.name}' has no comment")
            return 1

if __name__ == "__main__":
    sys.exit(main())


