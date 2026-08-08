from __future__ import annotations
from .deploy import run as deploy_run


def run(args):
    # v3: sync = deploy déclaratif de chaque serveur.
    # Cette abstraction permettra ensuite un diff bidirectionnel.
    return deploy_run(args)
