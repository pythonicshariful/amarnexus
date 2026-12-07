"""One-off backfill for the live amarnexus DB (2026-12-07).

Problem: the 12 seeded products had no ProductImage rows (the startup
migration looks for legacy .jpg files that only exist as .webp), so the
templates fell back to /static/images/product_N.jpg -- which 404s.
The pre-generated files static/images/products/{id}/p{id}_slot1_*.webp
already exist; only the DB rows were missing.

This script creates the missing slot-1 hero rows from those existing
files WITHOUT re-generating the sized files, and fixes the legacy
Product.image names (.jpg -> .webp). Idempotent -- safe to re-run.

Run on the VPS: /var/www/amarnexus/.venv/bin/python backfill_images.py
"""
import os

from PIL import Image

from app import create_app
from extensions import db
from models import Product, ProductImage
from utils.images import _make_blur_uri

app = create_app()

with app.app_context():
    created = fixed = skipped = 0
    for p in Product.query.order_by(Product.id).all():
        # 1. Fix the legacy thumbnail name so the fallback URL exists.
        if p.image.endswith('.jpg'):
            webp = p.image[:-4] + '.webp'
            if os.path.exists(os.path.join(app.root_path, 'static', 'images', webp)):
                p.image = webp
                fixed += 1
        # 2. Create the missing hero row from the pre-generated files.
        if ProductImage.query.filter_by(product_id=p.id, slot=1).first():
            skipped += 1
            continue
        thumb = os.path.join(
            app.root_path, 'static', 'images', 'products',
            str(p.id), f'p{p.id}_slot1_300.webp')
        if not os.path.exists(thumb):
            print(f'[Backfill] Product {p.id} "{p.name}": no file {thumb}, skipped.')
            continue
        with Image.open(thumb) as img:
            img.load()
            blur_uri = _make_blur_uri(img)
        db.session.add(ProductImage(
            product_id=p.id, slot=1, image_type='hero',
            base_name=f'p{p.id}_slot1', alt_text=p.name,
            blur_data_uri=blur_uri))
        created += 1
    db.session.commit()
    print(f'[Backfill] fixed {fixed} legacy image names, '
          f'created {created} hero ProductImage rows, '
          f'{skipped} products already had one.')
