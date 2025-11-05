#!/usr/bin/env python3

import sys
import os
import yaml
import subprocess

import argparse

import _repos_logging
import _repos_base
import logging

logger = _repos_logging.logger
p = argparse.ArgumentParser(description="Quickly add other repos as remotes")

p.add_argument('user')
p.add_argument('repo')
p.add_argument("--debug", action='store_true')

args = p.parse_args()

try:
    path = _repos_base.get_dir(args.repo, args.user)
except _repos_base.RepoError as e:
    logger.error(e)
    sys.exit(1)

res = subprocess.run(
        ['git', 'remote', 'add', args.user, path],
        check=True,
        stderr=subprocess.PIPE,
        universal_newlines=True
)

if res.returncode != 0:
    logger.error(f"Failed to add git remote to repo: {res.stderr}")
else:
    logger.info(f"Added remote '{args.user}' with URL '{path}' to git repo")
sys.exit(res.returncode)
