import csv
import os
from dataclasses import dataclass
from PIL import Image, ImageDraw, ImageFont, ImageOps

CARD_SIZE = CARD_WIDTH, CARD_HEIGHT = 530, 800

BLANK_FRONT = Image.open("front.png")
BLANK_BACK = Image.open("back.png")

TITLE_DEED_FONT = ImageFont.FreeTypeFont("inter-bold.ttf", 20)
TITLE_FONT = ImageFont.FreeTypeFont("lora.ttf", 48)
BODY_FONT = ImageFont.FreeTypeFont("inter.ttf", 30)
BODY_BOLD_FONT = ImageFont.FreeTypeFont("inter-bold.ttf", 30)
DOLLAR_VALUES_FONT = ImageFont.FreeTypeFont("inter-medium.ttf", 36)
MORTGAGE_FONT = TITLE_FONT  # stroke of luck here
UNMORTGAGE_FONT = ImageFont.FreeTypeFont("lora.ttf", 96)
ACTION_TITLE_FONT = ImageFont.FreeTypeFont("inter-bold.ttf", 34)
ACTION_BODY_FONT = ImageFont.FreeTypeFont("lora.ttf", 34)
ACTION_BACK_TITLE_FONT = ImageFont.FreeTypeFont("inter-bold.ttf", 44)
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

DECK_STYLES = {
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
    with open(path, newline="") as file:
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
    with open(path, newline="") as file:
        return [StationCard(*row) for row in csv.reader(file)]


def read_utilities(path: str = "utilities.csv") -> list[UtilityCard]:
    """Read utility definitions from CSV."""
    with open(path, newline="") as file:
        return [UtilityCard(*row) for row in csv.reader(file)]


def read_action_cards(path: str, deck: str) -> list[ActionCard]:
    """Read Chance or Community Chest card definitions from CSV."""
    with open(path, newline="") as file:
        return [ActionCard(index=row[0], deck=deck, text=row[1]) for row in csv.reader(file)]


def generate_card_heading(
    card: PropertyCard | StationCard | UtilityCard,
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    bw: bool = False,
) -> None:
    """Draw the top photo and coloured Title Deed / Mortgaged banner."""
    head_background, head_foreground = GROUP_COLOURS[card.group]

    with Image.open(f"images/{card.index}.png") as head_image:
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


def generate_card_front(property: PropertyCard) -> None:
    """Generate the front of a colour-group street Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#000000") as canvas:
        draw = ImageDraw.Draw(canvas)
        canvas.paste(BLANK_FRONT)
        generate_card_heading(property, canvas, draw)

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

        canvas.save(f"output/{property.index}-A.png")


def generate_card_back(card: PropertyCard | StationCard | UtilityCard) -> None:
    """Generate the mortgaged back of any Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        canvas.paste(BLANK_BACK)
        generate_card_heading(card, canvas, draw, bw=True)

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

        canvas.save(f"output/{card.index}-B.png")


def generate_station_front(station: StationCard) -> None:
    """Generate the front of a Station / Railroad Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)
        generate_card_heading(station, canvas, draw)

        rows = [
            ("Rent", station.rent_one),
            ("If 2 Stations are owned", station.rent_two),
            ("If 3 Stations are owned", station.rent_three),
            ("If 4 Stations are owned", station.rent_four),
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

        canvas.save(f"output/{station.index}-A.png")


def generate_utility_front(utility: UtilityCard) -> None:
    """Generate the front of a Utility Title Deed card."""
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)
        generate_card_heading(utility, canvas, draw)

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

        canvas.save(f"output/{utility.index}-A.png")


def generate_action_card_front(card: ActionCard) -> None:
    """Generate the front of a Chance or Community Chest card."""
    style = DECK_STYLES[card.deck]
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)

        draw.rounded_rectangle((36, 36, 494, 148), 24, style["bg"])
        draw.text((265, 92), style["title"], style["fg"], ACTION_TITLE_FONT, anchor="mm")

        lines = wrap_text(draw, card.text, ACTION_BODY_FONT, 420)
        line_height = 48
        total_height = len(lines) * line_height
        y = 445 - total_height // 2
        for line in lines:
            draw.text((265, y), line, "#000000", ACTION_BODY_FONT, anchor="mt")
            y += line_height

        canvas.save(f"output/{card.index}-A.png")


def generate_action_card_back(card: ActionCard) -> None:
    """Generate the back of a Chance or Community Chest card."""
    style = DECK_STYLES[card.deck]
    with Image.new("RGB", CARD_SIZE, "#FFFFFF") as canvas:
        draw = ImageDraw.Draw(canvas)
        draw_card_frame(draw)

        draw.rounded_rectangle((28, 28, 501, 771), 26, style["bg"])
        draw.rounded_rectangle(
            (44, 44, 485, 755), 20, outline=style["fg"], width=4
        )
        draw.text(
            (265, 310),
            style["emblem"],
            style["fg"],
            ACTION_EMBLEM_FONT,
            anchor="mm",
        )
        title_font = fit_font(draw, style["title"], "inter-bold.ttf", 44, 390)
        draw.text((265, 520), style["title"], style["fg"], title_font, anchor="mm")

        canvas.save(f"output/{card.index}-B.png")


def generate_card(property: PropertyCard) -> None:
    generate_card_front(property)
    generate_card_back(property)


def generate_station_card(station: StationCard) -> None:
    generate_station_front(station)
    generate_card_back(station)


def generate_utility_card(utility: UtilityCard) -> None:
    generate_utility_front(utility)
    generate_card_back(utility)


def generate_action_card(card: ActionCard) -> None:
    generate_action_card_front(card)
    generate_action_card_back(card)


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)

    for prop in read_properties():
        print(prop.index)
        generate_card(prop)

    if os.path.exists("stations.csv"):
        for station in read_stations():
            print(station.index)
            generate_station_card(station)

    if os.path.exists("utilities.csv"):
        for utility in read_utilities():
            print(utility.index)
            generate_utility_card(utility)

    for csv_path, deck in (
        ("chance.csv", "chance"),
        ("community_chest.csv", "community_chest"),
    ):
        if os.path.exists(csv_path):
            for action_card in read_action_cards(csv_path, deck):
                print(action_card.index)
                generate_action_card(action_card)
