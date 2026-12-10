"""Exact release paths derived only from the trusted source checkout."""
from pathlib import Path
import tomllib

from .themes import STATE, validate_config

ROOT = Path(__file__).resolve().parents[1]


def source_config(path=ROOT/'config.toml'):
    with path.open('rb') as stream:
        config = tomllib.load(stream)
    validate_config(config)
    return config


def allowed_paths(config):
    # All editable values used in paths are validated theme IDs. Content and URLs
    # never determine a publish destination.
    scenes = ['session', 'fastfetch', 'toolbox']
    if config.get('achievements'):
        scenes.append('achievements')
    services = ['telegram', 'discord', 'vk']
    services.extend(s for s in ('kaggle', 'codeforces') if s in config['contacts'])
    paths = {'README.md', 'data/github.json', STATE.as_posix(),
             'previews/index.html', 'previews/toolbox-variants.html'}
    paths.update(f'previews/text/{scene}.txt' for scene in scenes)
    for theme in config['rotation']['order']:
        paths.add(f'profile/ansi-palette-{theme}.svg')
        paths.update(f'profile/contact-{service}-{theme}.svg' for service in services)
        for width in ('', '-compact'):
            paths.update(f'profile/{scene}{width}-{theme}.svg' for scene in scenes)
            paths.add(f'profile/session{width}-still-{theme}.svg')
            paths.update(f'previews/toolbox/{style}{width}-{theme}.svg' for style in ('tree', 'badges', 'panels'))
    return paths


def check_artifact(root, allowed):
    entries = list(root.rglob('*'))
    if root.is_symlink() or any(p.is_symlink() for p in entries):
        raise ValueError('Artifact contains a symlink')
    if {p.relative_to(root).as_posix() for p in entries if p.is_file()} != allowed:
        raise ValueError('Artifact does not match the exact generated-file allowlist')
