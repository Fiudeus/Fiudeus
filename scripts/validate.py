"""Validate generated SVGs and README resources without rendering libraries."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import base64
from xml.etree import ElementTree as ET

from .artifacts import allowed_paths, check_artifact, source_config
from .generate import readme
from .themes import STATE, load_release

ROOT = Path(__file__).resolve().parents[1]
SVG = '{http://www.w3.org/2000/svg}'


def validate_svg(path):
    root = ET.parse(path).getroot()
    if root.tag != SVG+'svg':
        raise ValueError(f'{path}: not an SVG document')
    ids = [e.get('id') for e in root.iter() if e.get('id')]
    if len(ids)!=len(set(ids)):
        raise ValueError(f'{path}: duplicate SVG IDs')
    for element in root.iter():
        if element.tag in {SVG+'script',SVG+'foreignObject',SVG+'text'}:
            raise ValueError(f'{path}: unsupported or externally dependent element {element.tag}')
        for key,value in element.attrib.items():
            if key.endswith('href'):
                if element.tag==SVG+'image' and value.startswith('data:image/png;base64,'):
                    data=base64.b64decode(value.split(',',1)[1],validate=True)
                    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
                        raise ValueError(f'{path}: invalid inline logo PNG')
                    continue
                if not value.startswith('#') or value[1:] not in ids:
                    raise ValueError(f'{path}: unresolved or external href {value}')
            for reference in re.findall(r'url\(#([^)]*)\)',value):
                if reference not in ids:
                    raise ValueError(f'{path}: unresolved definition {reference}')
        if element.get('data-cells') is not None:
            if float(element.get('data-col'))+int(element.get('data-cells'))>int(element.get('data-cols')):
                raise ValueError(f'{path}: off-grid row')
    style=root.find(SVG+'style')
    if style is None or 'prefers-reduced-motion' not in style.text:
        raise ValueError(f'{path}: missing reduced-motion fallback')
    if path.stat().st_size>400_000:
        raise ValueError(f'{path}: SVG exceeds the 400 KB budget')


class Resources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths=[]

    def handle_starttag(self, tag, attrs):
        if tag in ('img','source'):
            values=dict(attrs)
            self.paths.append(values.get('src',values.get('srcset','')))


def validate(root=ROOT, config=None, *, artifact=False):
    config = source_config() if config is None else config
    release = load_release(config, root / STATE, allow_preview=not artifact and root.resolve() != ROOT)
    expected = allowed_paths(config)
    if artifact:
        check_artifact(root, expected)
    actual_readme = (root/'README.md').read_text(encoding='utf-8')
    if actual_readme != readme(config, release['theme']):
        raise ValueError('README does not match the active theme, reduced motion or configured content')
    resources = Resources()
    resources.feed(actual_readme)
    for resource in resources.paths:
        if resource not in expected or not (root/resource).is_file():
            raise ValueError(f'Unexpected or missing README resource: {resource}')
    svgs = sorted(p for directory in ('profile', 'previews/toolbox') for p in (root/directory).glob('*.svg'))
    if {p.relative_to(root).as_posix() for p in svgs} != {p for p in expected if p.endswith('.svg')}:
        raise ValueError('Missing or unexpected SVGs')
    for path in svgs:
        validate_svg(path)
    for name in expected - {'data/github.json'}:
        if not (root/name).is_file():
            raise ValueError(f'Missing generated file: {name}')
    print(f"Validated {len(svgs)} SVGs, {len(resources.paths)} README paths; release {release['date']} / {release['theme']}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--config',type=Path,default=ROOT/'config.toml')
    parser.add_argument('--artifact',action='store_true',help='Require an exact publishable artifact tree')
    args=parser.parse_args()
    validate(args.root, source_config(args.config), artifact=args.artifact)


if __name__=='__main__':
    main()
