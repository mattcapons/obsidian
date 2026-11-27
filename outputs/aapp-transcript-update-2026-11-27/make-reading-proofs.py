from pathlib import Path
import json
import pymupdf as fitz

vault = Path('/home/matteo/Documents/obsidian')
course = vault / 'University/Advanced Algorithms and Parallel Programming'
run = vault / 'outputs/aapp-transcript-update-2026-11-27'
out = run / 'reading-proofs'
out.mkdir(exist_ok=True)
proofs = []
for deck in json.loads((run / 'coverage-map.json').read_text()):
    folder = course / 'Attachments' / deck['figure_folder']
    assets = json.loads((folder / (deck['figure_prefix'] + '-assets.json')).read_text())['assets']
    for start in range(0, len(assets), 3):
        batch = assets[start:start+3]
        images = [(a, fitz.Pixmap(str(folder / a['file']))) for a in batch]
        heights = [850 * pix.height / pix.width for _, pix in images]
        doc = fitz.open()
        page = doc.new_page(width=870, height=sum(heights)+24*len(images))
        y = 0
        for (asset, pix), height in zip(images, heights):
            page.insert_text((10,y+13), f"{deck['deck']} / physical page {asset['physical_page']}", fontsize=9)
            y += 24
            page.insert_image(fitz.Rect(10,y,860,y+height), filename=str(folder / asset['file']))
            y += height
        target = out / f"{deck['figure_prefix']}-proof-{start//3+1:02}.png"
        page.get_pixmap().save(str(target))
        proofs.append({'file':str(target.relative_to(vault)), 'source_pages':[a['physical_page'] for a in batch], 'display_width':850})
        doc.close()
(out/'manifest.json').write_text(json.dumps(proofs,indent=2)+'\n')
print(json.dumps(proofs,indent=2))
