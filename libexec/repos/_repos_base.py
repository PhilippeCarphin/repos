import subprocess
import os
import pathlib
import yaml

import _repos_logging
logger = _repos_logging.logger

class RepoError(Exception):
    pass


def load_config(file=None):
    if file is None:
        file = os.path.expanduser("~/.config/repos.yml")
    if not os.path.isfile(file):
        logger.warning(f"The repo file '{file}' does not exist")
        return None
    with open(file) as f:
        database = yaml.safe_load(f)
    if 'repos' not in database:
        logger.warning(f"The repo file '{file}' does not contain a 'repos' toplevel section")
    return database


def save_config(database, file=None):
    if file is None:
        file = os.path.expanduser("~/.config/repos.yml")
    with open(file, 'w') as f:
        yaml.dump(database, f)


def get_repo_by_path(config, path):
    if 'repos' not in config:
        logger.warning(f"The repo file '{file}' does not contain a 'repos' toplevel section")
    for k,v in config['repos'].items():
        if os.path.realpath(v['path']) == os.path.realpath(str(path)):
            return k,v
    return None, None


def get_registered_repo_by_path(config, d=None):
    if d is None:
        d = os.getcwd()
    p = pathlib.Path(d).absolute()
    lastgit = p if p.joinpath('.git').is_dir() else None
    name, obj = get_repo_by_path(config, d)
    if name is not None:
        return name, obj
    for x in p.parents:
        logger.debug(f"x={x}")
        name, obj = get_repo_by_path(config, x)
        if name is not None:
            return name, obj
    return None, None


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

def verify_repo_file(file=None):
    logger.warning(f"The function to validate configs is new and untested")
    database = load_config(file)
    if 'repos' not in database:
        print("ERROR: A valid repo file must have a toplevel section named 'repos'")
        return False
    for k,v in database['repo']:
        for kk in v:
            if kk not in ['path', 'ignore', 'comment']:
                print(f"Warning: the key '{kk}' of object 'repos.{k}' is not known")
        if 'path' not in v:
            print(f"The object 'repo.{k}' does not have a 'path' key")
    if 'config' not in database:
        print("Warning: There is no toplevel config key")
    else:
        config = database['config']
        for k in config:
            if k not in ['color', 'domains', 'repo-dir', 'repo-dir-scheme']:
                print(f"Warning: The key 'config.{k}' is not known")
        if 'color' in config:
            color = config['color']
            if not isinstance(color, bool):
                print(f"Error: 'config.color' must have the value 'true' or 'false'")
                return False
        if 'domains' in config:
            domains = config['domains']
            if not isinstance(domains, dict):
                print(f"Error: 'config.domains' must be a dictionnary'")
                return False
            for k,v in domains.items():
                if not isinstance(v, list):
                    print(f"Error: 'config.domains.{k}' must be a list'")
                    return False
                for i, u in enumerate(v):
                    if not isinstance(u, str):
                        print(f"Error: 'config.comains.{k}' must be a list of strings, item {i} is not a string")
                        return False
            if 'repo-dir' not in config:
                print(f"Warning: 'config' does not have a key 'repo-dir'")
            else:
                repo_dir = config['repo-dir']
                if not isinstance(repo_dir, str):
                    print(f"Error: 'config.repo-dir' must be a string")
                    return False
                if not os.path.isabs(repo_dir):
                    print(f"Error: 'config.repo-dir' must be an absolute path")
                    return False
                if not os.path.isdir(repo_dir):
                    print(f"Error: 'config.repo-dir' is not a directory")
            if 'repo-dir-scheme' not in config:
                print(f"Warning: 'config' does not have a key 'repo-dir-scheme'")
            else:
                repo_dir_scheme = config['repo-dir-scheme']
                if repos_dir_scheme not in ['url', 'flat']:
                    print(f"Error: 'config.repo-dir-scheme' be either 'url' or 'flat'")



if __name__ == "__main__":
    print(get_repo_root(os.path.dirname(__file__)))

