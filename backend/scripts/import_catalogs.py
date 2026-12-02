
import re
import sys
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook
from sqlalchemy import select


BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import SessionLocal
from app.models import Product, Drink


DATA_DIR = BACKEND_DIR / "data"
STATIC_DIR = BACKEND_DIR / "static"

EXPECTED_COUNTS = {
    "products": 64,
    "drinks": 11,
}

IMAGE_ALIASES = {
    "Meat_patty.png": "Milk chocolate bar.png",
}

BOOLEAN_FIELDS = {
    "sweetness": "is_sweet",
    "breakfast": "breakfast",
    "lunch": "lunch",
    "dinner": "dinner",
    "nova1": "NOVA1",
    "nova2": "NOVA2",
    "nova3": "NOVA3",
    "nova4": "NOVA4",
}


def read_excel(filename, sheet_name):
    workbook = load_workbook(
        DATA_DIR / filename,
        read_only=True,
        data_only=True,
    )

    try:
        worksheet = workbook[sheet_name]
        rows = worksheet.iter_rows(values_only=True)
        headers = next(rows)

        return [
            dict(zip(headers, row))
            for row in rows
            if any(value is not None for value in row)
        ]
    finally:
        workbook.close()


def parse_boolean(value):
    if value not in (0, 1):
        raise ValueError(f"Invalid binary value: {value!r}")

    return bool(value)


def parse_number(value):
    number = Decimal(str(value))

    if not number.is_finite() or number < 0:
        raise ValueError(f"Invalid numeric value: {value!r}")

    return number


def prepare_record(row, catalog):
    name = row["name_en"]
    filename = row["image"]
    color = row["color_hex"]

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Invalid catalog name")

    if (
        not isinstance(filename, str)
        or Path(filename).name != filename
        or not filename.endswith(".png")
        or "/" in filename
        or "\\" in filename
    ):
        raise ValueError(f"Invalid image filename: {filename!r}")

    is_no_drink = (
        catalog == "drinks" and name == "No drink"
    )

    if is_no_drink and color == "нет цвета":
        color = None

    if color is None:
        if not is_no_drink:
            raise ValueError(f"{name}: missing color")
    elif not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
        raise ValueError(f"{name}: invalid HEX color")

    carbs_field = (
        "carbon" if catalog == "products" else "carbs"
    )

    record = {
        "name": name,
        "image": f"images/{catalog}/{filename}",
        "color": color,
        "calories": parse_number(row["calories"]),
        "protein": parse_number(row["protein"]),
        "fat": parse_number(row["fat"]),
        "carbs": parse_number(row[carbs_field]),
        "density": parse_number(row["density"]),
    }

    for target, source in BOOLEAN_FIELDS.items():
        record[target] = parse_boolean(row[source])

    if catalog == "products":
        record["lunch_dessert"] = parse_boolean(
            row["lunchDessert"]
        )
        record["dinner_dessert"] = parse_boolean(
            row["dinnerDessert"]
        )

    if record["density"] == 0 and not is_no_drink:
        raise ValueError(f"{name}: density must be positive")

    nova_count = sum(
        record[f"nova{i}"] for i in range(1, 5)
    )

    if nova_count != (0 if is_no_drink else 1):
        raise ValueError(f"{name}: invalid NOVA classification")

    return record


def prepare_catalog(catalog):
    rows = read_excel(f"{catalog}.xlsx", catalog)

    records = [
        prepare_record(row, catalog)
        for row in rows
    ]

    if len(records) != EXPECTED_COUNTS[catalog]:
        raise ValueError(f"{catalog}: unexpected record count")

    names = {record["name"] for record in records}
    images = {record["image"] for record in records}

    if len(names) != len(records):
        raise ValueError(f"{catalog}: duplicate names")

    if len(images) != len(records):
        raise ValueError(f"{catalog}: duplicate images")

    return records


def copy_images(records):
    prepared_files = []

    with ZipFile(DATA_DIR / "assets.zip") as archive:
        for record in records:
            relative_path = record["image"]
            filename = Path(relative_path).name

            source = IMAGE_ALIASES.get(filename, filename)
            content = archive.read(f"assets/{source}")

            destination = STATIC_DIR / relative_path

            if (
                destination.exists()
                and destination.read_bytes() != content
            ):
                raise ValueError(
                    f"Image already exists with different content: "
                    f"{destination}"
                )

            prepared_files.append((destination, content))

    for destination, content in prepared_files:
        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if not destination.exists():
            destination.write_bytes(content)

    print(f"Images verified: {len(prepared_files)}")


def seed_catalog(db, model, records):
    existing = {}

    for item in db.scalars(select(model)):
        if item.name in existing:
            raise ValueError(
                f"Duplicate name in database: {item.name}"
            )

        existing[item.name] = item

    inserted = 0
    skipped = 0

    for record in records:
        name = record["name"]

        if name in existing:
            item = existing[name]

            if any(
                getattr(item, field) != value
                for field, value in record.items()
            ):
                raise ValueError(
                    f"Existing record differs from Excel: {name}"
                )

            skipped += 1
            continue

        db.add(model(**record))
        inserted += 1

    return inserted, skipped


def main():
    products = prepare_catalog("products")
    drinks = prepare_catalog("drinks")

    print(f"Products validated: {len(products)}")
    print(f"Drinks validated: {len(drinks)}")

    copy_images(products + drinks)

    with SessionLocal.begin() as db:
        product_result = seed_catalog(
            db, Product, products
        )

        drink_result = seed_catalog(
            db, Drink, drinks
        )

    print(
        f"Products: {product_result[0]} inserted, "
        f"{product_result[1]} skipped"
    )

    print(
        f"Drinks: {drink_result[0]} inserted, "
        f"{drink_result[1]} skipped"
    )

    print("Catalog import completed successfully.")


if __name__ == "__main__":
    main()
