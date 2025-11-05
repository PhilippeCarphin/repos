import subprocess
import os
import pathlib
import yaml

import _repos_logging
logger = _repos_logging.logger

class RepoError(Exception):
    pass

def get_repo_root(d=None):
    p = pathlib.Path(d).absolute()
    lastgit = p if p.joinpath('.git').is_dir() else None
    for x in p.parents:
        logger.debug(f"Checking path {x}")
        if x.joinpath('.git').is_dir():
            lastgit = x
    return lastgit

def get_dir(repo, user=''):

    repo_file = os.path.expanduser(f"~/.config/repos/{user}.yml" if user else "~/.config/repos.yml")

    if not os.path.isfile(repo_file):
        raise RepoError(f"Other user repo file '{repo_file}' is not a regular file or does not exist")

    try:
        with open(repo_file) as yf:
            config = yaml.safe_load(yf)
    except Exception as e:
        t = type(e)
        raise RepoError(f"Error parsing repo file '{repo_file}': {t.__module__}.{t.__name__}: {e}") from None

    if not 'repos' in config:
        raise RepoError(f"No 'repos' section in repo file '{repo_file}'")

    if repo not in config['repos']:
        raise RepoError(f"'repos' section of repo file '{repo_file}' does not contain a repo named '{repo}'")

    repo = config['repos'][repo]
    if 'path' not in repo:
        raise RepoError(f"'repos.{repo}' does not have a 'path' key")

    return repo['path']


if __name__ == "__main__":
    print(get_repo_root(os.path.dirname(__file__)))

