import argparse
import csv
import json
import os
from dataclasses import dataclass, field
from PIL import Image, ImageDraw, ImageFont, ImageOps

CARD_SIZE = CARD_WIDTH, CARD_HEIGHT = 530, 800

BLANK_FRONT = Image.open("front.png")
BLANK_BACK = Image.open("back.png")

TITLE_DEED_FONT = ImageFont.FreeTypeFont("inter-bold.ttf", 20)
TITLE_FONT = ImageFont.FreeTypeFont("lora.ttf", 48)
BODY_FONT = ImageFont.FreeTypeFont("inter.ttf", 30)
DOLLAR_VALUES_FONT = ImageFont.FreeTypeFont("inter-medium.ttf", 36)
MORTGAGE_FONT = TITLE_FONT  # stroke of luck here
UNMORTGAGE_FONT = ImageFont.FreeTypeFont("lora.ttf", 96)
ACTION_TITLE_FONT = ImageFont.FreeTypeFont("inter-bold.ttf", 34)
ACTION_BODY_FONT = ImageFont.FreeTypeFont("lora.ttf", 34)
ACTION_EMBLEM_FONT = ImageFont.FreeTypeFont("lora.ttf", 180)

GROUP_COLOURS = {
    "A": ("#783F04", "#FFFFFF"),
    "B": ("#CFE2F3", "#000000"),
    "C": ("#A64D79", "#FFFFFF"),
    "D": ("#FF9900", "#000000"),
    "E": ("#CC0000", "#FFFFFF"),
    "F": ("#F1C232", "#000000"),
    "G": ("#38761D", "#FFFFFF"),
    "H": ("#0B5394", "#FFFFFF"),
    "S": ("#2B2B2B", "#FFFFFF"),
    "U": ("#5B6D7A", "#FFFFFF"),
}

DEFAULT_DECK_STYLES = {
    "chance": {
        "title": "CHANCE",
        "bg": "#D9531E",
        "fg": "#FFFFFF",
        "emblem": "?",
    },
    "community_chest": {
        "title": "COMMUNITY CHEST",
        "bg": "#1E6B9E",
        "fg": "#FFFFFF",
        "emblem": "CC",
    },
}


@dataclass
class EditionConfig:
    """Configuration for a Monopoly edition."""

    name: str = "UK Edition"
    station_plural: str = "Stations"
    decks: dict[str, dict[str, str]] = field(
        default_factory=lambda: {k: dict(v) for k, v in DEFAULT_DECK_STYLES.items()}
    )


@dataclass
class PropertyCard:
    index: str
    group: str
    title: str
    rent: str
    with_colour_set: str
    with_one_house: str
    with_two_houses: str
    with_three_houses: str
    with_four_houses: str
    with_hotel: str
    house_cost: str
    hotel_cost: str
    mortgage: str
    mortgage_payment: str


@dataclass
class StationCard:
    index: str
    title: str
    rent_one: str
    rent_two: str
    rent_three: str
    rent_four: str
    mortgage: str
    mortgage_payment: str
    group: str = "S"


@dataclass
class UtilityCard:
    index: str
    title: str
    one_multiplier: str
    both_multiplier: str
    mortgage: str
    mortgage_payment: str
    group: str = "U"


@dataclass
class ActionCard:
    index: str
    deck: str
    text: str


def load_edition_config(data_dir: str) -> EditionConfig:
    """Load optional edition.json from `data_dir`, falling back to defaults."""
    config = EditionConfig()
    config_path = os.path.join(data_dir, "edition.json")
    if not os.path.exists(config_path):
        return config

    with open(config_path, encoding="utf-8") as file:
        raw = json.load(file)

    config.name = raw.get("name", config.name)
    config.station_plural = raw.get("station_plural", config.station_plural)
    for deck_key, deck_overrides in raw.get("decks", {}).items():
        if deck_key in config.decks:
            config.decks[deck_key].update(deck_overrides)
        else:
            config.decks[deck_key] = deck_overrides
    return config


def resolve_image_path(index: str, data_dir: str) -> str:
    """Resolve header image from `data_dir/images` first, then root `images`."""
    edition_image = os.path.join(data_dir, "images", f"{index}.png")
    if os.path.exists(edition_image):
        return edition_image
    return os.path.join("images", f"{index}.png")


def fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_path: str,
    max_size: int,
    max_width: int,
    min_size: int = 20,
) -> ImageFont.FreeTypeFont:
    """Return a FreeTypeFont sized so `text` fits within `max_width`."""
    size = max_size
    while size > min_size:
        font = ImageFont.FreeTypeFont(font_path, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return ImageFont.FreeTypeFont(font_path, min_size)


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    """Wrap `text` into lines that fit within `max_width`."""
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_card_frame(draw: ImageDraw.ImageDraw) -> None:
    """Draw the standard outer black border matching front.png/back.png."""
    draw.rectangle((14, 14, 515, 785), outline="#000000", width=3)


def read_properties(path: str = "properties.csv") -> list[PropertyCard]:
    """Read street property definitions from CSV."""
    with open(path, newline="", encoding="utf-8") as file:
        properties = []
        group = ""
        group_index = 0
        for row in csv.reader(file):
            (
                row_group,
                name,
                rent,
                with_set,
                with_one_house,
                with_two_houses,
                with_three_houses,
                with_four_houses,
                with_hotel,
                house_cost,
                hotel_cost,
                mortgage,
                unmortgage,
            ) = row
            if row_group.strip() != "":
                group = row_group.strip()
                group_index = 1
            else:
                group_index += 1

            properties.append(
                PropertyCard(
                    f"{group}{group_index}",
                    group,
                    name,
                    rent,
                    with_set,
                    with_one_house,
                    with_two_houses,
                    with_three_houses,
                    with_four_houses,
                    with_hotel,
                    house_cost,
                    hotel_cost,
                    mortgage,
                    unmortgage,
                )
            )
    return properties


def read_stations(path: str = "stations.csv") -> list[StationCard]:
    """Read station/railroad definitions from CSV."""
    with open(path, newline="", encoding="utf-8") as file:
        return [StationCard(*row) for row in csv.reader(file)]


def read_utilities(path: str = "utilities.csv") -> list[UtilityCard]:
    """Read utility definitions from CSV."""
    with open(path, newline="", encoding="utf-8") as file:
        return [UtilityCard(*row) for row in csv.reader(file)]


def read_action_cards(path: str, deck: str) -> list[ActionCard]:
    """Read Chance or Community Chest card definitions from CSV."""
    with open(path, newline="", encoding="utf-8") as file:
        return [ActionCard(index=row[0], deck=deck, text=row[1]) for row in csv.reader(file)]


def generate_card_heading(
    card: PropertyCard | StationCard | UtilityCard,
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    data_dir: str = ".",
    bw: bool = False,
) -> None:
    """Draw the top photo and coloured Title Deed / Mortgaged banner."""
    head_background, head_foreground = GROUP_COLOURS[card.group]

    with Image.open(resolve_image_path(card.index, data_dir)) as head_image:
        head_image = head_image.resize((494, 154)).convert("RGBA")
        if bw:
            head_image = ImageOps.grayscale(head_image)
        canvas.paste(head_image, (18, 18, 18 + 494, 18 + 154))

    draw.rounded_rectangle((40, 108, 44 + 443 + 4, 112 + 112 + 4), 30, "#FFFFFF")
    draw.rounded_rectangle((44, 112, 44 + 443, 112 + 112), 26, head_background)
    draw.text(
        (266, 130),
        "MORTGAGED PROPERTY" if bw else "TITLE DEED",
        head_foreground,
        TITLE_DEED_FONT,
        anchor="mt",
    )
    title_font = fit_font(draw, card.title, "lora.ttf", 48, 415)
    draw.text((266, 180), card.title, head_foreground, title_font, anchor="mm")


def generate_card_front(
    property: PropertyCard,
    data_dir: str = ".",
    output_dir: str = "output",
) -> None:
    """Generate the front of a colour-group street Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#000000") as canvas:
        draw = ImageDraw.Draw(canvas)
        canvas.paste(BLANK_FRONT)
        generate_card_heading(property, canvas, draw, data_dir=data_dir)

        rent_rows = [
            property.rent,
            property.with_colour_set,
            property.with_one_house,
            property.with_two_houses,
            property.with_three_houses,
            property.with_four_houses,
            property.with_hotel,
        ]
        for idx, value in enumerate(rent_rows):
            draw.text(
                (487, 286 + idx * 52),
                value,
                "#000000",
                DOLLAR_VALUES_FONT,
                anchor="rs",
                features=["tnum"],
            )

        for idx, value in enumerate((property.house_cost, property.hotel_cost)):
            draw.text(
                (394, 680 + idx * 52),
                value,
                "#000000",
                DOLLAR_VALUES_FONT,
                anchor="rs",
                features=["tnum"],
            )

        canvas.save(os.path.join(output_dir, f"{property.index}-A.png"))


def generate_card_back(
    card: PropertyCard | StationCard | UtilityCard,
    data_dir: str = ".",
    output_dir: str = "output",
) -> None:
    """Generate the mortgaged back of any Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        canvas.paste(BLANK_BACK)
        generate_card_heading(card, canvas, draw, data_dir=data_dir, bw=True)

        draw.text(
            (265, 347),
            card.mortgage,
            "#FFFFFF",
            MORTGAGE_FONT,
            anchor="mm",
        )
        draw.text(
            (265, 511),
            card.mortgage_payment,
            "#FFFFFF",
            UNMORTGAGE_FONT,
            anchor="mm",
        )

        canvas.save(os.path.join(output_dir, f"{card.index}-B.png"))


def generate_station_front(
    station: StationCard,
    config: EditionConfig,
    data_dir: str = ".",
    output_dir: str = "output",
) -> None:
    """Generate the front of a Station / Transit Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)
        generate_card_heading(station, canvas, draw, data_dir=data_dir)

        unit = config.station_plural
        rows = [
            ("Rent", station.rent_one),
            (f"If 2 {unit} are owned", station.rent_two),
            (f"If 3 {unit} are owned", station.rent_three),
            (f"If 4 {unit} are owned", station.rent_four),
        ]
        start_y = 320
        step_y = 66
        for idx, (label, value) in enumerate(rows):
            y = start_y + idx * step_y
            draw.text((44, y), label, "#000000", BODY_FONT, anchor="ls")
            draw.text(
                (487, y),
                value,
                "#000000",
                DOLLAR_VALUES_FONT,
                anchor="rs",
                features=["tnum"],
            )

        draw.rectangle((18, 630, 511, 781), fill="#E0E0E0", outline="#808080", width=2)
        draw.text((44, 718), "Mortgage Value", "#000000", BODY_FONT, anchor="ls")
        draw.text(
            (487, 718),
            station.mortgage,
            "#000000",
            DOLLAR_VALUES_FONT,
            anchor="rs",
            features=["tnum"],
        )

        canvas.save(os.path.join(output_dir, f"{station.index}-A.png"))


def generate_utility_front(
    utility: UtilityCard,
    data_dir: str = ".",
    output_dir: str = "output",
) -> None:
    """Generate the front of a Utility Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)
        generate_card_heading(utility, canvas, draw, data_dir=data_dir)

        paragraphs = [
            f'If one "Utility" is owned, rent is {utility.one_multiplier} times amount shown on dice.',
            f'If both "Utilities" are owned, rent is {utility.both_multiplier} times amount shown on dice.',
        ]
        y = 310
        for paragraph in paragraphs:
            lines = wrap_text(draw, paragraph, BODY_FONT, 440)
            for line in lines:
                draw.text((265, y), line, "#000000", BODY_FONT, anchor="mt")
                y += 42
            y += 32

        draw.rectangle((18, 630, 511, 781), fill="#E0E0E0", outline="#808080", width=2)
        draw.text((44, 718), "Mortgage Value", "#000000", BODY_FONT, anchor="ls")
        draw.text(
            (487, 718),
            utility.mortgage,
            "#000000",
            DOLLAR_VALUES_FONT,
            anchor="rs",
            features=["tnum"],
        )

        canvas.save(os.path.join(output_dir, f"{utility.index}-A.png"))


def generate_action_card_front(
    card: ActionCard,
    config: EditionConfig,
    data_dir: str = ".",
    output_dir: str = "output",
) -> None:
    """Generate the front of a Chance or Community Chest card matching the Title Deed theme."""
    style = config.decks[card.deck]
    image_key = "CH" if card.deck == "chance" else "CC"
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)

        with Image.open(resolve_image_path(image_key, data_dir)) as head_image:
            head_image = head_image.resize((494, 154)).convert("RGBA")
            canvas.paste(head_image, (18, 18, 18 + 494, 18 + 154))

        draw.rounded_rectangle((40, 108, 44 + 443 + 4, 112 + 112 + 4), 30, "#FFFFFF")
        draw.rounded_rectangle((44, 112, 44 + 443, 112 + 112), 26, style["bg"])
        draw.text(
            (266, 130),
            "ACTION CARD",
            style["fg"],
            TITLE_DEED_FONT,
            anchor="mt",
        )
        banner_title = style["title"].title()
        title_font = fit_font(draw, banner_title, "lora.ttf", 48, 415)
        draw.text((266, 180), banner_title, style["fg"], title_font, anchor="mm")

        lines = wrap_text(draw, card.text, ACTION_BODY_FONT, 430)
        line_height = 46
        total_height = len(lines) * line_height
        y = 430 - total_height // 2
        for line in lines:
            draw.text((265, y), line, "#000000", ACTION_BODY_FONT, anchor="mt")
            y += line_height

        draw.rectangle((18, 630, 511, 781), fill="#E0E0E0", outline="#808080", width=2)
        footer_font = ImageFont.FreeTypeFont("inter.ttf", 22)
        draw.text(
            (265, 705),
            f"{config.name} • {style['title'].title()}",
            "#333333",
            footer_font,
            anchor="mm",
        )

        canvas.save(os.path.join(output_dir, f"{card.index}-A.png"))


def generate_action_card_back(
    card: ActionCard,
    config: EditionConfig,
    data_dir: str = ".",
    output_dir: str = "output",
) -> None:
    """Generate the back of a Chance or Community Chest card matching the mortgaged back theme."""
    style = config.decks[card.deck]
    image_key = "CH" if card.deck == "chance" else "CC"
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)

        draw.rectangle((18, 172, 511, 781), fill="#464646")

        with Image.open(resolve_image_path(image_key, data_dir)) as head_image:
            head_image = ImageOps.grayscale(head_image.resize((494, 154)).convert("RGBA"))
            canvas.paste(head_image, (18, 18, 18 + 494, 18 + 154))

        draw.rounded_rectangle((40, 108, 44 + 443 + 4, 112 + 112 + 4), 30, "#FFFFFF")
        draw.rounded_rectangle((44, 112, 44 + 443, 112 + 112), 26, style["bg"])
        draw.text(
            (266, 130),
            config.name.upper(),
            style["fg"],
            TITLE_DEED_FONT,
            anchor="mt",
        )
        banner_title = style["title"].title()
        title_font = fit_font(draw, banner_title, "lora.ttf", 48, 415)
        draw.text((266, 180), banner_title, style["fg"], title_font, anchor="mm")

        draw.text(
            (265, 405),
            style["emblem"],
            "#FFFFFF",
            ACTION_EMBLEM_FONT,
            anchor="mm",
        )
        draw.line((39, 613, 490, 613), fill="#FFFFFF", width=4)
        footer_font = ImageFont.FreeTypeFont("inter-medium.ttf", 24)
        draw.text(
            (265, 695),
            f"Draw a {banner_title} card\nand follow its instructions.",
            "#FFFFFF",
            footer_font,
            anchor="mm",
            align="center",
        )

        canvas.save(os.path.join(output_dir, f"{card.index}-B.png"))


def generate_all(data_dir: str = ".", output_dir: str = "output") -> int:
    """Generate the full card set from `data_dir` into `output_dir`."""
    os.makedirs(output_dir, exist_ok=True)
    config = load_edition_config(data_dir)
    count = 0

    for prop in read_properties(os.path.join(data_dir, "properties.csv")):
        print(prop.index)
        generate_card_front(prop, data_dir=data_dir, output_dir=output_dir)
        generate_card_back(prop, data_dir=data_dir, output_dir=output_dir)
        count += 1

    stations_path = os.path.join(data_dir, "stations.csv")
    if os.path.exists(stations_path):
        for station in read_stations(stations_path):
            print(station.index)
            generate_station_front(
                station, config=config, data_dir=data_dir, output_dir=output_dir
            )
            generate_card_back(station, data_dir=data_dir, output_dir=output_dir)
            count += 1

    utilities_path = os.path.join(data_dir, "utilities.csv")
    if os.path.exists(utilities_path):
        for utility in read_utilities(utilities_path):
            print(utility.index)
            generate_utility_front(utility, data_dir=data_dir, output_dir=output_dir)
            generate_card_back(utility, data_dir=data_dir, output_dir=output_dir)
            count += 1

    for filename, deck in (
        ("chance.csv", "chance"),
        ("community_chest.csv", "community_chest"),
    ):
        deck_path = os.path.join(data_dir, filename)
        if os.path.exists(deck_path):
            for action_card in read_action_cards(deck_path, deck):
                print(action_card.index)
                generate_action_card_front(
                    action_card, config=config, data_dir=data_dir, output_dir=output_dir
                )
                generate_action_card_back(
                    action_card, config=config, data_dir=data_dir, output_dir=output_dir
                )
                count += 1

    return count


def available_editions() -> list[str]:
    """Return available built-in edition names."""
    editions = ["uk"]
    if os.path.isdir("editions"):
        editions.extend(
            sorted(
                name
                for name in os.listdir("editions")
                if os.path.isdir(os.path.join("editions", name))
            )
        )
    return editions


def parse_args() -> argparse.Namespace:
    editions = available_editions()
    parser = argparse.ArgumentParser(
        description="Generate Monopoly Title Deed, Chance, and Community Chest cards."
    )
    parser.add_argument(
        "--edition",
        default="uk",
        choices=editions,
        help=f"Edition preset to generate (default: 'uk'; available: {', '.join(editions)}).",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="Custom directory containing CSV files (overrides --edition).",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory to write generated PNGs (default: 'output' for uk, 'output/<edition>' otherwise).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.data_dir is not None:
        data_dir = args.data_dir
    elif args.edition == "uk":
        data_dir = "."
    else:
        data_dir = os.path.join("editions", args.edition)

    if not os.path.isdir(data_dir):
        raise SystemExit(f"Edition data directory not found: {data_dir}")

    if args.output_dir is not None:
        output_dir = args.output_dir
    elif args.edition == "uk" and args.data_dir is None:
        output_dir = "output"
    else:
        output_dir = os.path.join("output", args.edition)

    total_cards = generate_all(data_dir=data_dir, output_dir=output_dir)
    print(f"Generated {total_cards} cards ({total_cards * 2} images) in {output_dir}")
