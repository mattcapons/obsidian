#!/usr/bin/env python3
"""Inspect slide decks and render source figures. Requires PyMuPDF.

inspect writes page text/graphics metadata and numbered contact sheets.
render writes selected physical PDF pages (or normalized crops) as PNGs,
with a manifest recording source and output fingerprints.
"""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select_pages(value, count):
    selected = []
    for token in value.split(','):
        match = re.fullmatch(r'\s*(\d+)(?:\s*-\s*(\d+))?\s*', token)
        if not match:
            raise ValueError('Use physical page numbers such as 5,9-12.')
        first = int(match.group(1))
        last = int(match.group(2) or first)
        if first < 1 or last < first or last > count:
            raise ValueError(f'Page range {token.strip()} is outside 1-{count}.')
        for page in range(first, last + 1):
            if page not in selected:
                selected.append(page)
    return selected


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def inspect_deck(fitz, doc, source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    pages = []
    for number, page in enumerate(doc, 1):
        pages.append({
            'physical_page': number,
            'width_points': page.rect.width,
            'height_points': page.rect.height,
            'text': page.get_text(),
            'embedded_image_count': len(page.get_images(full=True)),
            'vector_drawing_count': len(page.get_drawings()),
        })
    sheets = []
    per_sheet, columns = 12, 3
    tile_width, tile_height = 360, 250
    for start in range(0, len(doc), per_sheet):
        count = min(per_sheet, len(doc) - start)
        rows = math.ceil(count / columns)
        with fitz.open() as contact:
            canvas = contact.new_page(width=columns * tile_width, height=rows * tile_height)
            for offset in range(count):
                number = start + offset
                column, row = offset % columns, offset // columns
                left, top = column * tile_width, row * tile_height
                canvas.insert_text((left + 10, top + 18), f'PDF page {number + 1}', fontsize=12)
                slot = fitz.Rect(left + 8, top + 28, left + tile_width - 8, top + tile_height - 8)
                original = doc[number]
                scale = min(slot.width / original.rect.width, slot.height / original.rect.height)
                thumbnail = original.get_pixmap(matrix=fitz.Matrix(scale * 1.5, scale * 1.5), alpha=False)
                canvas.insert_image(slot, stream=thumbnail.tobytes('png'), keep_proportion=True)
            output = destination / f'contact-{start // per_sheet + 1:03}.png'
            canvas.get_pixmap(dpi=100, alpha=False).save(str(output))
            sheets.append(output.name)
    manifest = {
        'source': str(source),
        'source_sha256': digest(source),
        'page_count': len(doc),
        'pages': pages,
        'contact_sheets': sheets,
        'note': 'Graphics counts are navigation aids, not proof that a page has or lacks an explanatory scheme. Inspect the images.',
    }
    write_json(destination / 'pages.json', manifest)
    return {'page_count': len(doc), 'page_inventory': str(destination / 'pages.json'), 'contact_sheets': [str(destination / x) for x in sheets]}


def render_pages(fitz, doc, source, args):
    numbers = select_pages(args.pages, len(doc))
    crop = args.crop
    if crop and not (0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1):
        raise ValueError('Crop must satisfy 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1.')
    if not 72 <= args.dpi <= 600:
        raise ValueError('DPI must be between 72 and 600.')
    prefix = args.prefix or re.sub(r'[^a-z0-9]+', '-', source.stem.lower()).strip('-')
    if not prefix or not re.fullmatch(r'[A-Za-z0-9_-]+', prefix):
        raise ValueError('Prefix must contain only letters, numbers, underscores, and hyphens.')
    destination = args.out.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    fingerprint = digest(source)
    manifest_path = destination / f'{prefix}-assets.json'
    assets = {}
    if manifest_path.exists():
        prior = json.loads(manifest_path.read_text())
        if prior.get('source_sha256') == fingerprint:
            assets = {item['file']: item for item in prior.get('assets', [])}
    produced = []
    for number in numbers:
        page = doc[number - 1]
        clip = None
        if crop:
            rect = page.rect
            clip = fitz.Rect(rect.x0 + crop[0] * rect.width,
                             rect.y0 + crop[1] * rect.height,
                             rect.x0 + crop[2] * rect.width,
                             rect.y0 + crop[3] * rect.height)
        suffix = '-crop' if crop else ''
        output = destination / f'{prefix}-slide-{number:03}{suffix}.png'
        page.get_pixmap(dpi=args.dpi, clip=clip, alpha=False).save(str(output))
        record = {
            'file': output.name,
            'physical_page': number,
            'crop_normalized': crop,
            'dpi': args.dpi,
            'sha256': digest(output),
        }
        assets[output.name] = record
        produced.append(str(output))
    write_json(manifest_path, {'source': str(source), 'source_sha256': fingerprint,
                               'page_count': len(doc), 'assets': list(assets.values())})
    return {'rendered': produced, 'manifest': str(manifest_path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    inspect = commands.add_parser('inspect', help='Extract page text/graphics metadata and make contact sheets.')
    inspect.add_argument('pdf', type=Path)
    inspect.add_argument('--out', type=Path, required=True, help='Run-artifact directory under outputs/.')
    render = commands.add_parser('render', help='Render selected physical pages or normalized figure crops.')
    render.add_argument('pdf', type=Path)
    render.add_argument('--pages', required=True, help='Physical pages, e.g. 5,9-12; one-based.')
    render.add_argument('--out', type=Path, required=True, help='Finished figure directory or preview directory.')
    render.add_argument('--prefix', help='Stable, course-specific output filename prefix.')
    render.add_argument('--dpi', type=int, default=180)
    render.add_argument('--crop', nargs=4, type=float, metavar=('X0', 'Y0', 'X1', 'Y1'),
                        help='Optional normalized page rectangle, all coordinates between 0 and 1. Preserve labels.')
    args = parser.parse_args()
    try:
        import pymupdf as fitz
    except ImportError:
        parser.exit(2, 'PyMuPDF is unavailable in this interpreter. Use a temporary dependency environment, or precise PDF-page embeds and report the rendering limitation.\n')
    source = args.pdf.resolve()
    if not source.is_file():
        parser.error('Source PDF does not exist: ' + str(source))
    try:
        with fitz.open(str(source)) as doc:
            if doc.needs_pass:
                raise ValueError('PDF is password-protected.')
            if not len(doc):
                raise ValueError('PDF has no pages.')
            if args.command == 'inspect':
                result = inspect_deck(fitz, doc, source, args.out.resolve())
            else:
                result = render_pages(fitz, doc, source, args)
    except (ValueError, OSError, RuntimeError) as error:
        parser.exit(2, str(error) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
