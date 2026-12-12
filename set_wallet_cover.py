#!/usr/bin/env python3
"""Make the in-use (lifestyle, slot 4) wallet photo the main/cover image.

Swaps slot 1 <-> slot 4 for product 13 (premium long wallet), updates
image types, legacy product.image and the long-wallet category image.
Idempotent: exits if slot 1 already is the olive-green in-use photo.
Run on VPS: .venv/bin/python set_wallet_cover.py
"""
from app import create_app
from extensions import db
from models import Category, Product, ProductImage

PRODUCT_ID = 13


def main():
    app = create_app()
    with app.app_context():
        product = Product.query.get(PRODUCT_ID)
        if not product:
            print("[Cover] product 13 not found, abort")
            return
        imgs = {img.slot: img for img in product.images}
        slot1, slot4 = imgs.get(1), imgs.get(4)
        if not slot1 or not slot4:
            print(f"[Cover] missing slot1/slot4: {sorted(imgs)}, abort")
            return
        if slot1.alt_text and "অলিভ গ্রিন" in slot1.alt_text:
            print("[Cover] already set: slot1 is the in-use olive-green photo")
            return
        # swap slots + types (base_name/files stay with each photo)
        slot1.slot, slot4.slot = 4, 1
        slot1.image_type, slot4.image_type = "lifestyle", "hero"
        product.image = f"products/{PRODUCT_ID}/{slot4.base_name}_600.webp"
        category = Category.query.get("long-wallet")
        if category:
            category.image = product.image
        db.session.commit()
        print(f"[Cover] DONE main image = {slot4.base_name} (in-use photo), "
              f"product.image={product.image}")


if __name__ == "__main__":
    main()
