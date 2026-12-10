"""Palette schema, Moscow calendar rotation and frozen release state."""
from datetime import date, datetime
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

STATE = Path('data/release.json')
COLORS = set('base chrome border text muted dim lavender pale red soft_red pink yellow green heat0 '
             'badge_lavender badge_red contact_telegram contact_discord contact_vk'.split())
HEX = re.compile(r'#[0-9a-fA-F]{6}')


def calendar_date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError(f'Expected an ISO calendar date, got {value!r}')
    return date.fromisoformat(value)


def validate_config(config):
    themes, rotation = config['themes'], config['rotation']
    order = rotation['order']
    if not order or len(order) != len(themes) or set(order) != set(themes):
        raise ValueError('Rotation must contain every theme exactly once')
    calendar_date(rotation['epoch'])
    ZoneInfo(rotation['timezone'])
    for name, palette in themes.items():
        if not re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*', name):
            raise ValueError(f'Invalid theme ID: {name}')
        if set(palette) != COLORS | {'appearance', 'banner', 'banner_description'}:
            raise ValueError(f'{name}: unexpected or missing palette tokens')
        ramp = palette['banner']
        if not isinstance(ramp, list) or len(ramp) != 8:
            raise ValueError(f'{name}: expected eight banner colors')
        appearance = config['appearance'].get(palette['appearance'])
        if not appearance or not isinstance(appearance['shadow_opacity'], (float, int)) or not 0 <= appearance['shadow_opacity'] <= 1:
            raise ValueError(f'{name}: invalid window appearance')
        if not isinstance(palette['banner_description'], str) or not palette['banner_description'].strip():
            raise ValueError(f'{name}: missing banner description')
        for color in [*(palette[key] for key in COLORS), *ramp, appearance['shadow']]:
            if not isinstance(color, str) or not HEX.fullmatch(color):
                raise ValueError(f'{name}: invalid color {color!r}')
    for service, contact in config['contacts'].items():
        if contact['accent'] not in COLORS:
            raise ValueError(f'{service}: unknown accent token')


def local_day(config, instant=None):
    zone = ZoneInfo(config['rotation']['timezone'])
    if instant is None:
        return datetime.now(zone).date()
    if instant.tzinfo is None:
        raise ValueError('An instant needs a time zone')
    return instant.astimezone(zone).date()


def release_for(config, day, forced=None):
    rotation = config['rotation']
    order = rotation['order']
    index = (day - calendar_date(rotation['epoch'])).days % len(order)
    release = {'date': day.isoformat(), 'theme': order[index]}
    if forced is not None:
        if forced not in order:
            raise ValueError(f'Unknown theme: {forced}')
        release.update(theme=forced, preview=True)
    return release


def load_release(config, path, *, allow_preview=False):
    state = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(state, dict):
        raise ValueError('Invalid release state')
    forced = state.get('theme') if allow_preview and state.get('preview') is True else None
    if state != release_for(config, calendar_date(state.get('date')), forced):
        raise ValueError('Release state does not match rotation')
    return state
