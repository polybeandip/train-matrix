from os import getenv
import adafruit_imageload
import board
import displayio
import framebufferio
import gc
import rgbmatrix
import time
from adafruit_datetime import datetime, timedelta
from adafruit_matrixportal.network import Network

BLINK = True
DEBUG = False

# Get WiFi details, ensure these are setup in settings.toml
ssid = getenv("CIRCUITPY_WIFI_SSID")
password = getenv("CIRCUITPY_WIFI_PASSWORD")

if None in [ssid, password]:
    raise RuntimeError(
        "WiFi settings are kept in settings.toml, "
        "please add them there. The settings file must contain "
        "'CIRCUITPY_WIFI_SSID', 'CIRCUITPY_WIFI_PASSWORD', "
        "at a minimum."
    )

# --- Multiple Display Vars ---
bit_depth = 2
base_width = 64
base_height = 32
chain_across = 5
tile_down = 1
serpentine = True

# --- Display setup ---
width = base_width * chain_across
height = base_height * tile_down

addr_pins = [board.MTX_ADDRA, board.MTX_ADDRB, board.MTX_ADDRC, board.MTX_ADDRD]
rgb_pins = [
    board.MTX_R1,
    board.MTX_G1,
    board.MTX_B1,
    board.MTX_R2,
    board.MTX_G2,
    board.MTX_B2,
]
clock_pin = board.MTX_CLK
latch_pin = board.MTX_LAT
oe_pin = board.MTX_OE

displayio.release_displays()
matrix = rgbmatrix.RGBMatrix(
    width=width,
    height=height,
    bit_depth=bit_depth,
    rgb_pins=rgb_pins,
    addr_pins=addr_pins,
    clock_pin=clock_pin,
    latch_pin=latch_pin,
    output_enable_pin=oe_pin,
    tile=tile_down,
    serpentine=serpentine,
)
display = framebufferio.FramebufferDisplay(matrix)

network = Network(status_neopixel=board.NEOPIXEL, debug=False)

# === Display Setup ===
COLOUR_GREEN = 0x00FF00
COLOUR_ORANGE = 0xFF6000
COLOUR_RED = 0xFF0000

ALTERNATE_COLOURS = [
    ("Limited Express", COLOUR_RED, ["Type", "Line", "Name", "Go"]),
    ("Rapid", COLOUR_RED, ["Type", "Name"]),
    ("Special Rapid", COLOUR_RED, ["Type", "Name"]),
]

FIVE_PANEL = [
    ("Departure", 0, 1),
    ("Type", 16, 2),
    ("Line", 48, 3),
    ("Name", 48, 2),
    ("Go", 112, 0),
    ("Time", 144, 2),
    ("Destination", 192, 2),
    ("Green Car", 272, 0),
    ("Cars", 288, 1),
]

weekday_timetable = [
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "5:53", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "6:20", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Utsunomiya Line", "Time": "6:30", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Rabbit", "Time": "6:41", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "6:44", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Takasaki Line", "Time": "6:48", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 1, "Time": "6:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "7:07", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "7:18", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 51, "Time": "7:23", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "7:30", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "7:32", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Rabbit", "Time": "7:37", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "7:47", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "7:50", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 1, "Time": "7:52", "Destination": "Sendai", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "7:56", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "8:02", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:05", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "8:09", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:14", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "8:17", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:21", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 53, "Time": "8:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Urban", "Time": "8:26", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "8:30", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:34", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "8:36", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "8:40", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:45", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "8:48", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:51", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 5, "Time": "8:53", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "8:55", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:59", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:02", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "9:06", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:11", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "9:14", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "9:18", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Urban", "Time": "9:21", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 55, "Time": "9:24", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "9:28", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:31", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "9:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:45", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "9:48", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "9:50", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 7, "Time": "9:53", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:59", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "10:01", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "10:09", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "10:19", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 57, "Time": "10:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "10:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "10:29", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "10:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "10:45", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "10:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 9, "Time": "10:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "10:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "11:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "11:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "11:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 59, "Time": "11:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "11:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "11:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "11:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "11:45", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "11:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 11, "Time": "11:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "11:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "12:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "12:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "12:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 61, "Time": "12:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "12:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "12:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "12:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "12:45", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},    
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "12:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 13, "Time": "12:53", "Destination": "Sendai", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "12:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "13:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "13:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "13:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 63, "Time": "13:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "13:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "13:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "13:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "13:45", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "13:49", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 15, "Time": "13:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "13:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "14:05", "Destination": "Mito", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "14:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "14:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 65, "Time": "14:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "14:26", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "14:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "14:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "14:45", "Destination": "Mito", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "14:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 17, "Time": "14:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "14:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Special Rapid", "Line": "Jōban Line", "Time": "15:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "15:09", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "15:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 67, "Time": "15:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "15:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "15:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "15:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "15:45", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "15:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 19, "Time": "15:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "15:59", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Special Rapid", "Line": "Jōban Line", "Time": "16:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "16:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "16:19", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 69, "Time": "16:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "16:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "16:29", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "16:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "16:44", "Destination": "Takahagi", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "16:49", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 21, "Time": "16:53", "Destination": "Sendai", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "16:59", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "17:05", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:08", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "17:16", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "17:19", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 71, "Time": "17:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "17:31", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "17:38", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "17:40", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:42", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:51", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 23, "Time": "17:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "17:59", "Destination": "Mito", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:02", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:07", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:14", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "18:18", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:21", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 73, "Time": "18:23", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:31", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "18:33", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:41", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "18:44", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:46", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 25, "Time": "18:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:58", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "19:02", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:09", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "19:14", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "19:16", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 75, "Time": "19:24", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:27", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "19:31", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "19:36", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:39", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "19:43", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "19:47", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 27, "Time": "19:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:58", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "20:03", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:06", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "20:13", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "20:17", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:21", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 77, "Time": "20:23", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:29", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "20:34", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "20:38", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "20:42", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 29, "Time": "20:54", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "20:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "21:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "21:11", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "21:17", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "21:20", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 79, "Time": "21:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "21:30", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "21:37", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "21:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "21:45", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "21:48", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 81, "Time": "21:53", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "22:01", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "22:04", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "22:09", "Destination": "Maebashi", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "22:16", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "22:20", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 83, "Time": "22:23", "Destination": "Tsuchiura", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "22:30", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "22:36", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "22:41", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "22:45", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "22:48", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 85, "Time": "22:53", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "23:05", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "23:08", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Takasaki Line", "Time": "23:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Utsunomiya Line", "Time": "23:32", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
] # Sorted in order of departure


weekend_timetable = [
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "5:53", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "6:20", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Utsunomiya Line", "Time": "6:30", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Rabbit", "Time": "6:41", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "6:44", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Takasaki Line", "Time": "6:48", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Utsunomiya Line", "Time": "6:51", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 1, "Time": "6:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "7:07", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "7:18", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 51, "Time": "7:23", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Takasaki Line", "Time": "7:27", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "7:29", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "7:32", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "7:38", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "7:45", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "7:50", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 3, "Time": "7:52", "Destination": "Sendai", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Rabbit", "Time": "7:55", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "8:01", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:04", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "8:11", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:15", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "8:21", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 53, "Time": "8:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Urban", "Time": "8:29", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:36", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "8:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:44", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "8:51", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 5, "Time": "8:52", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "8:58", "Destination": "Shin-Maebashi", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:03", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "9:06", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:11", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "9:16", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "9:18", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Name": "Urban", "Time": "9:21", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 55, "Time": "9:24", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:30", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "9:35", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "9:38", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:48", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 7, "Time": "9:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "9:59", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "10:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "10:09", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Ueno-Tōkyō Line", "Time": "10:14", "Destination": "Ueno", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "10:19", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 57, "Time": "10:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "10:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "10:29", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "10:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "10:44", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "10:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 9, "Time": "10:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "10:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "11:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "11:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "11:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 59, "Time": "11:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "11:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "11:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "11:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "11:44", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "11:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 11, "Time": "11:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "11:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "12:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "12:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "12:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 61, "Time": "12:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "12:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "12:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "12:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "12:44", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "12:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 13, "Time": "12:53", "Destination": "Sendai", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "12:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "13:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "13:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "13:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 63, "Time": "13:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "13:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "13:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "13:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "13:44", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "13:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 15, "Time": "13:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "13:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "14:05", "Destination": "Mito", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "14:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "14:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 65, "Time": "14:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "14:26", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "14:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "14:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "14:44", "Destination": "Mito", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "14:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 17, "Time": "14:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "14:59", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Special Rapid", "Line": "Jōban Line", "Time": "15:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "15:09", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "15:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 67, "Time": "15:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "15:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "15:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "15:39", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "15:45", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "15:49", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 19, "Time": "15:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "15:59", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Special Rapid", "Line": "Jōban Line", "Time": "16:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "16:09", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "16:20", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 69, "Time": "16:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "16:26", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "16:29", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "16:40", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "16:44", "Destination": "Takahagi", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "16:49", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 21, "Time": "16:53", "Destination": "Sendai", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "17:00", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "17:03", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "17:09", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "17:15", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:19", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 71, "Time": "17:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "17:27", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:29", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "17:36", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:43", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "17:46", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "17:51", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 23, "Time": "17:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:00", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "18:03", "Destination": "Mito", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:09", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "18:13", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:18", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 73, "Time": "18:23", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:27", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:31", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "18:34", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:39", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "18:42", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "18:46", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 25, "Time": "18:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "18:58", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "19:03", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:08", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "19:11", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "19:14", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 75, "Time": "19:24", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:27", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "19:32", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "19:35", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:39", "Destination": "Maebashi", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "19:42", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "19:46", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 27, "Time": "19:53", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "19:57", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "20:03", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:06", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "20:11", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "20:16", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 77, "Time": "20:23", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:25", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:30", "Destination": "Koga", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "20:34", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "20:38", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "20:41", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "20:49", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Hitachi", "Go": 29, "Time": "20:54", "Destination": "Iwaki", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "20:59", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "21:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "21:11", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "21:17", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "21:20", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 79, "Time": "21:23", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "21:30", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "21:37", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "21:39", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "21:45", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "21:48", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 81, "Time": "21:53", "Destination": "Takahagi", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "21:59", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "22:04", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "22:09", "Destination": "Maebashi", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "22:16", "Destination": "Toride", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "22:20", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 83, "Time": "22:23", "Destination": "Tsuchiura", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "22:30", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Rapid", "Line": "Jōban Line", "Time": "22:36", "Destination": "Narita", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "22:41", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "22:45", "Destination": "Katsuta", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Takasaki Line", "Time": "22:48", "Destination": "Kagohara", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Limited Express", "Name": "Tokiwa", "Go": 85, "Time": "22:53", "Destination": "Katsuta", "Green Car": "Reserved", "Cars": 10},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Jōban Line", "Time": "23:05", "Destination": "Tsuchiura", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Type": "Local", "Line": "Utsunomiya Line", "Time": "23:08", "Destination": "Utsunomiya", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Takasaki Line", "Time": "23:19", "Destination": "Takasaki", "Green Car": "Unreserved", "Cars": 15},
    {"Layout": FIVE_PANEL, "Departure": "Departure", "Type": "Local", "Line": "Utsunomiya Line", "Time": "23:32", "Destination": "Koganei", "Green Car": "Unreserved", "Cars": 15},
] # Sorted in order of departure

# Global durations for all images
ENGLISH_DURATION_S = 6
JAPANESE_DURATION_S = 12

# === GLOBAL CACHES ===
image_cache = {}      # (filename, colour) -> (bitmap, palette)
row_cache = {}        # (entry_id, is_japanese, cycle_index) -> list of TileGrids

# === Double buffer groups ===
group_a = displayio.Group()
group_b = displayio.Group()
active_group = group_a

def load_bitmap_cached(filename, colour=None, fill=False):
    """Load bitmap+palette from cache, recolor if needed, otherwise load from storage once."""
    key = (filename, colour if fill else None)
    if key in image_cache:
        return image_cache[key]

    try:
        bitmap, palette = adafruit_imageload.load(
            filename,
            bitmap=displayio.Bitmap,
            palette=displayio.Palette,
        )

        if fill and isinstance(palette, displayio.Palette):
            transparent_index = 1
            fill_index = None
            for i in range(len(palette)):
                if palette[i] == colour:
                    fill_index = i
                    break
            if fill_index is None:
                fill_index = transparent_index
                palette[fill_index] = colour

            new_bitmap = displayio.Bitmap(bitmap.width, bitmap.height, len(palette))
            for y in range(bitmap.height):
                for x in range(bitmap.width):
                    val = bitmap[x, y]
                    if val == transparent_index:
                        val = fill_index
                    new_bitmap[x, y] = val
            bitmap = new_bitmap

        image_cache[key] = (bitmap, palette)
        return bitmap, palette
    except OSError as e:
        print(f"Failed to load {filename}: {e}")
        return None, None


def get_row_data(timetable_entry, is_japanese, cycle_index):
    row_data = []
    train_type = timetable_entry.get("Type")
    alternate_fields = []
    fill_color = COLOUR_ORANGE
    for alt_type, alt_color, alt_fields in ALTERNATE_COLOURS:
        if alt_type == train_type:
            fill_color = alt_color
            alternate_fields = alt_fields
            break

    layout = timetable_entry["Layout"]
    for field_name, x_pos, img_ver in layout:
        if field_name not in timetable_entry:
            continue

        value = timetable_entry[field_name]
        if isinstance(value, list):
            value = value[cycle_index % len(value)]

        bmp_path = None
        current_fill_color = fill_color if field_name in alternate_fields else COLOUR_ORANGE

        if field_name == "Green Car":
            bmp_path = f"/bmp/Green Car/{value}.bmp"
            row_data.append({"filename": bmp_path, "x": x_pos, "y": timetable_entry["y_pos"], "fill": True, "colour": COLOUR_GREEN})
            continue

        elif field_name == "Platform":
            bmp_path = f"/bmp/Platform/{value}.bmp"
            row_data.append({"filename": bmp_path, "x": x_pos, "y": timetable_entry["y_pos"], "fill": True, "colour": COLOUR_ORANGE})
            continue

        elif field_name == "Cars":
            bmp_path = f"/bmp/Cars/{str(value)} Cars-jp-1.bmp" if is_japanese else f"/bmp/Cars/{str(value)} Cars-en-1.bmp"
            row_data.append({"filename": bmp_path, "x": x_pos, "y": timetable_entry["y_pos"], "fill": True, "colour": COLOUR_ORANGE})
            continue

        elif field_name == "Go":
            digits = str(value)
            y_pos = timetable_entry["y_pos"]
            go_symbol_x = x_pos
            if len(digits) == 1:
                digit_path = f"/bmp/Go/{digits}-1.bmp"
                row_data.append({"filename": digit_path, "x": x_pos, "y": y_pos, "fill": False, "colour": current_fill_color})
                go_symbol_x += 16
                bmp_path = f"/bmp/Go/Go-1-jp.bmp" if is_japanese else f"/bmp/Go/Go-1-en.bmp"
            elif len(digits) == 2:
                for i, digit in enumerate(digits):
                    digit_path = f"/bmp/Go/{digit}-2.bmp"
                    row_data.append({"filename": digit_path, "x": x_pos + i * 8, "y": y_pos, "fill": False, "colour": current_fill_color})
                go_symbol_x += 16
                bmp_path = f"/bmp/Go/Go-1-jp.bmp" if is_japanese else f"/bmp/Go/Go-1-en.bmp"
            elif len(digits) == 3:
                for i, digit in enumerate(digits):
                    digit_path = f"/bmp/Go/{digit}-3.bmp"
                    row_data.append({"filename": digit_path, "x": x_pos + i * 8, "y": y_pos, "fill": False, "colour": current_fill_color})
                go_symbol_x += 24
                bmp_path = f"/bmp/Go/Go-3-jp.bmp" if is_japanese else f"/bmp/Go/Go-3-en.bmp"
            row_data.append({"filename": bmp_path, "x": go_symbol_x, "y": y_pos, "fill": False, "colour": current_fill_color})
            continue

        elif field_name == "Time":
            hour, minute = value.split(':')
            y_pos = timetable_entry["y_pos"]
            time_str = value.replace(":", "")
            if len(hour) == 1:
                time_str = f" {time_str}"
            for i, char in enumerate(time_str):
                if char == ' ':
                    continue
                bmp_path = f"/bmp/Time/{char}-{i+1}-{img_ver}.bmp"
                row_data.append({"filename": bmp_path, "x": x_pos + i * 12, "y": y_pos, "fill": False, "colour": COLOUR_RED})
            continue

        lang_code = "jp" if is_japanese else "en"
        bmp_path = f"/bmp/{field_name}/{value}-{lang_code}-{img_ver}.bmp"
        row_data.append({"filename": bmp_path, "x": x_pos, "y": timetable_entry["y_pos"], "fill": True, "colour": current_fill_color})
    return row_data


# === Timekeeping Globals ===
current_time = None
last_monotonic = None
last_resync_day = None
RESYNC_HOUR = 3
RESYNC_MINUTE = 30

# --- New globals to manage next-day deferral and start-of-day suppression
timetable_is_for_future = False        # True if current_timetable refers to future (next day) and we must defer until date changes
timetable_effective_date = None       # date when the current_timetable becomes effective (a date object)

def sync_time():
    """Force sync with network and set baseline time in JST."""
    global current_time, last_monotonic, last_resync_day
    network.get_local_time()
    now = time.localtime()
    japanese_offset = timedelta(hours=13) if now[8] else timedelta(hours=14)
    # japanese_offset = timedelta(hours=0)
    current_time = datetime.fromtimestamp(time.mktime(now)) + japanese_offset
    last_monotonic = time.monotonic()
    last_resync_day = current_time.date()
    print(f"[SYNC] Time synced: {current_time}")

def get_time_local():
    """Return current time using local monotonic drift-free tracking."""
    global current_time, last_monotonic
    if current_time is None:
        sync_time()
    elapsed = time.monotonic() - last_monotonic
    return current_time + timedelta(seconds=elapsed)

def maybe_resync(now):
    """Resync exactly once at 03:30 JST each day."""
    global last_resync_day
    if (now.hour == RESYNC_HOUR and now.minute == RESYNC_MINUTE 
            and now.date() != last_resync_day):
        print("[SYNC] Daily resync triggered...")
        sync_time()

def get_current_timetable():
    now = get_time_local()
    maybe_resync(now)
    if now.weekday() >= 5:
        return weekend_timetable
    return weekday_timetable

def get_next_day_timetable():
    now = get_time_local()
    maybe_resync(now)
    next_day = (now.weekday() + 1) % 7
    if next_day >= 5:
        return weekend_timetable
    return weekday_timetable

def get_first_departure_dt_for_timetable(timetable, effective_date):
    """Return a datetime for the first departure in timetable using the specified effective_date."""
    if not timetable:
        return None
    first_entry = timetable[0]
    first_time_str = first_entry.get("Time")
    if not first_time_str:
        return None
    h, m = map(int, first_time_str.split(':'))
    return datetime(effective_date.year, effective_date.month, effective_date.day, h, m)

def display_row(timetable_entry, y_offset, is_japanese, cycle_index):
    if not timetable_entry:
        return []
    timetable_entry["y_pos"] = y_offset
    row_data = get_row_data(timetable_entry, is_japanese, cycle_index)
    tilegrids = []
    for bmp in row_data:
        bitmap, palette = load_bitmap_cached(
            bmp["filename"],
            colour=bmp.get("colour"),
            fill=bmp.get("fill", False)
        )
        if bitmap is None:
            continue
        tilegrid = displayio.TileGrid(
            bitmap,
            pixel_shader=palette,
            x=bmp["x"],
            y=bmp["y"]
        )
        tilegrids.append(tilegrid)
    return tilegrids

def update_display(departures, is_japanese, cycle_index):
    global active_group, group_a, group_b

    next_group = group_b if active_group is group_a else group_a
    while len(next_group) > 0:
        next_group.pop()

    for row_num, entry in enumerate(departures):
        key = (id(entry), is_japanese, row_num)
        if key not in row_cache:
            row_cache[key] = display_row(entry, row_num * 16, is_japanese, cycle_index)
        for tg in row_cache[key]:
            next_group.append(tg)

    display.root_group = next_group
    active_group = next_group

    gc.collect()  # cleanup
    debug_mem(" after update")  # <--- NEW

def debug_mem(tag=""):
    """Lightweight memory debug: prints free heap space."""
    print(f"[MEM]{tag} free={gc.mem_free()} bytes")

def preload_cache():
    """Load every possible bitmap into the cache so no runtime flash loads."""
    all_timetables = weekday_timetable + weekend_timetable
    print("Preloading bitmaps into RAM...")

    for entry in all_timetables:
        entry["y_pos"] = 0  # prevent KeyError during preloading
        for lang in (False, True):  # False = English, True = Japanese
            for cycle in range(3):  # preload a few cycle variations
                row_data = get_row_data(entry, lang, cycle)
                for bmp in row_data:
                    load_bitmap_cached(
                        bmp["filename"],
                        colour=bmp.get("colour"),
                        fill=bmp.get("fill", False)
                    )
    print(f"Preload complete. {len(image_cache)} images cached.")

# === Startup ===
preload_cache()
sync_time()

# === Main loop ===
last_minute = -1
current_timetable = get_current_timetable()
timetable_index = 0
cycle_index = 0
is_japanese_active = True

# Ensure timetable_is_for_future state is clear initially
timetable_is_for_future = False
timetable_effective_date = None

while True:
    now = get_time_local()
    maybe_resync(now)

    # Only re-evaluate on minute change to avoid wasteful recalculation every loop
    if now.minute != last_minute:
        last_minute = now.minute
        print(f"Current timetable index: {timetable_index}")

        # If current_timetable is marked as 'for future', defer searching until the effective date arrives
        if timetable_is_for_future:
            if now.date() >= timetable_effective_date:
                # We've reached the effective date; allow searching/display for this timetable
                timetable_is_for_future = False
                print(f"[TIMETABLE] Effective date {timetable_effective_date} reached; enabling timetable.")
            else:
                # Still on previous calendar day; skip searching entirely
                print(f"[TIMETABLE] Deferring timetable until {timetable_effective_date}; skipping search.")
                continue

        # Start searching from the last-known index so we don't scan the entire table each minute.
        next_departure_index = -1
        start_idx = max(0, min(timetable_index, len(current_timetable)))  # safe-bounds
        for i in range(start_idx, len(current_timetable)):
            entry = current_timetable[i]
            print(f"Evaluating entry {i}")
            departure_time_str = entry["Time"]
            departure_hour, departure_minute = map(int, departure_time_str.split(':'))
            # Build a datetime for today's (or effective day's) departure
            departure_datetime = datetime(now.year, now.month, now.day, departure_hour, departure_minute)
            if departure_datetime >= now.replace(second=0, microsecond=0):
                next_departure_index = i
                break
        

        # If no more departures found in the current table, switch to next day's timetable
        if next_departure_index == -1:
            # Swap to next day's timetable but mark it as "for future" and defer using it until the calendar advances one day
            current_timetable = get_next_day_timetable()
            timetable_is_for_future = True
            timetable_effective_date = (now + timedelta(days=1)).date()
            timetable_index = 0
            last_minute = -1
            print(f"[TIMETABLE] No more departures today. Switched to next-day timetable effective {timetable_effective_date}. Deferring until that date.")
            continue

        print(f"Current next_departure_index: {next_departure_index}")
        timetable_index = next_departure_index

    # --- START-OF-DAY SUPPRESSION ---
    # Determine the effective date for the timetable (either today, or the future effective date)
    effective_date = now.date() if not timetable_is_for_future else timetable_effective_date
    first_dep_dt = get_first_departure_dt_for_timetable(current_timetable, effective_date)
    if first_dep_dt:
        suppress_until = first_dep_dt - timedelta(minutes=30)
        if now < suppress_until:
            # Blank the board until 30 minutes prior to the first departure
            print(f"[DISPLAY] Suppressing display until {suppress_until} (first departure at {first_dep_dt}).")
            update_display([], is_japanese=False, cycle_index=0)  # blank screen
            # Re-check
            continue

    # Build departures slice (2 rows)
    departures_to_show = current_timetable[timetable_index:timetable_index + 2]

    # Normal language cycling display
    if is_japanese_active:
        update_display(departures_to_show, is_japanese=True, cycle_index=cycle_index)
        time.sleep(JAPANESE_DURATION_S)
        is_japanese_active = False
    else:
        update_display(departures_to_show, is_japanese=False, cycle_index=cycle_index)
        time.sleep(ENGLISH_DURATION_S)
        is_japanese_active = True
        cycle_index += 1



print("If this is reached, something went wrong with the while loop")
