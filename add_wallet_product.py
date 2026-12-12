#!/usr/bin/env python3
"""
add_wallet_product.py — one-off: add the Premium Long Wallet product.

Usage (on the VPS, from /var/www/amarnexus):
    .venv/bin/python add_wallet_product.py [image_dir]

image_dir defaults to /tmp/wallet-images and must contain the 8 source
JPGs listed in IMAGES below. Idempotent: if a product with the same name
already exists, it prints it and exits without changing anything.

All product info (name, price, description, features, colours, SEO title)
is exactly as supplied by the shop owner — do not edit casually.
"""
import os
import sys

from app import create_app
from extensions import db
from models import Category, Product, ProductImage, ProductVariant
from utils.images import process_product_image_from_path

NAME = "প্রিমিয়াম লং ওয়ালেট — অরিজিনাল লেদার, ম্যাগনেট লক"
PRICE = "1099"  # BDT; Latin digits — checkout parses price with float()
STOCK = 50
CATEGORY_ID = "long-wallet"
CATEGORY_NAME = "মানিব্যাগ / লং ওয়ালেট"
SLUG_BASE = "premium-long-wallet-original-leather-magnet-lock"
META_TITLE = "প্রিমিয়াম লং ওয়ালেট অরিজিনাল লেদার ম্যাগনেট লক | দাম ১০৯৯ টাকা, ডেলিভারি ফ্রি"
META_DESCRIPTION = (
    "ম্যাগনেট লকসহ অরিজিনাল লেদারের প্রিমিয়াম লং ওয়ালেট মাত্র ১০৯৯ টাকায়। "
    "সারা বাংলাদেশে ডেলিভারি সম্পূর্ণ ফ্রি। ৬-৭টা কার্ড হোল্ডার, জিপার পকেট ও গিফট বক্সসহ।"
)
META_KEYWORDS = "লং ওয়ালেট, অরিজিনাল লেদার ওয়ালেট, ম্যাগনেট লক ওয়ালেট, মানিব্যাগ, long wallet bd"

DESCRIPTION = """ম্যাগনেট লকসহ অরিজিনাল লেদারের প্রিমিয়াম লং ওয়ালেট। ম্যাগনেটে শক্ত করে আটকে থাকে, তাই টাকা-কার্ড থাকে নিরাপদে। ডেলিভারি সম্পূর্ণ ফ্রি!

ফিচার:
✅ ম্যাগনেট লক — শক্ত করে আটকে থাকে, সহজে খোলে না
✅ ডেলিভারি চার্জ সম্পূর্ণ ফ্রি
✅ ১০০% অরিজিনাল লেদার — টেকসই ও ভালো কোয়ালিটির চামড়া
✅ ৬-৭টা কার্ড হোল্ডার + আইডি/ছবির উইন্ডো পকেট
✅ লম্বা জিপার পকেট — খুচরা টাকা ও জরুরি কাগজের জন্য
✅ টাকা রাখার বড় কম্পার্টমেন্ট, নোট ভাঁজ ছাড়াই রাখা যায়
✅ স্ন্যাপ বাটনসহ আলাদা ছোট পকেট
✅ চাইলে ২টা মোবাইল ফোনও রাখা যায় (অপশনাল সুবিধা)
✅ সামনে স্টাইলিশ ডায়াগোনাল ডিজাইন ও মেটাল লোগো ব্যাজ
✅ প্রিমিয়াম গিফট বক্সসহ
🎨 কালার: ব্ল্যাক | অলিভ গ্রিন | ডার্ক মেরুন
💰 দাম: মাত্র ১০৯৯ টাকা
🚚 ডেলিভারি চার্জ: সম্পূর্ণ ফ্রি"""

# (source filename, image_type, alt colour label) — owner's exact order
IMAGES = [
    ("06-black-front-studio.webp", "hero", "ব্ল্যাক"),
    ("03-brown-open-studio.webp", "alternate", "ডার্ক মেরুন"),
    ("07-black-open-studio.webp", "detail", "ব্ল্যাক"),
    ("08-green-hand-studio.webp", "lifestyle", "অলিভ গ্রিন"),
    ("05-brown-zip-studio.webp", "detail", "ডার্ক মেরুন"),
    ("04-brown-folded-studio.webp", "detail", "ডার্ক মেরুন"),
    ("02-brown-front-original.webp", "alternate", "ডার্ক মেরুন"),
    ("01-box-original.webp", "box", "গিফট বক্স"),
]

# (colour name, image slot it switches to) — owner's exact order
VARIANTS = [
    ("ব্ল্যাক", 1),
    ("অলিভ গ্রিন", 4),
    ("ডার্ক মেরুন", 2),
]


def main():
    image_dir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/wallet-images"

    missing = [fn for fn, _, _ in IMAGES
               if not os.path.isfile(os.path.join(image_dir, fn))]
    if missing:
        print(f"[Wallet] ABORT: missing source images in {image_dir}: {missing}")
        return 1

    app = create_app()
    with app.app_context():
        existing = Product.query.filter_by(name=NAME).first()
        if existing:
            print(f"[Wallet] already exists: id={existing.id} slug={existing.slug} "
                  f"stock={existing.stock} — nothing changed.")
            return 0

        category = Category.query.get(CATEGORY_ID)
        if category is None:
            category = Category(id=CATEGORY_ID, name=CATEGORY_NAME, image=None)
            db.session.add(category)
            print(f"[Wallet] created category {CATEGORY_ID!r} ({CATEGORY_NAME})")

        product = Product(
            name=NAME,
            price=PRICE,
            compare_at_price=None,
            image="product_1.webp",  # placeholder, replaced after slot 1
            category_id=CATEGORY_ID,
            offer_id=None,
            is_featured=True,
            description=DESCRIPTION,
            stock=STOCK,
        )
        db.session.add(product)
        db.session.flush()  # assign product.id

        try:
            slot_rows = {}
            for slot, (filename, image_type, colour) in enumerate(IMAGES, start=1):
                src = os.path.join(image_dir, filename)
                fields = process_product_image_from_path(
                    src, product.id, slot, alt_text=f"{NAME} ({colour})")
                if fields is None:
                    raise RuntimeError(f"image processing failed for {filename}")
                fields["image_type"] = image_type
                row = ProductImage(**fields)
                db.session.add(row)
                db.session.flush()
                slot_rows[slot] = row
                print(f"[Wallet] slot {slot}: {filename} -> {fields['base_name']} "
                      f"alt={fields['alt_text']!r}")

            product.image = f"products/{product.id}/p{product.id}_slot1_600.webp"
            category.image = product.image  # homepage category card needs an image
            product.slug = f"{SLUG_BASE}-{product.id}"
            product.meta_title = META_TITLE
            product.meta_description = META_DESCRIPTION
            product.meta_keywords = META_KEYWORDS

            for colour, slot in VARIANTS:
                db.session.add(ProductVariant(
                    product_id=product.id, color=colour, size=None,
                    sku=None, stock=STOCK, image_id=slot_rows[slot].id))
                print(f"[Wallet] variant {colour} -> slot {slot}, stock {STOCK}")

            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        print(f"[Wallet] DONE id={product.id} slug={product.slug} "
              f"price={product.price} stock={product.stock} "
              f"images={len(slot_rows)} variants={len(VARIANTS)}")
        print(f"[Wallet] URL path: /product/{product.slug}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
