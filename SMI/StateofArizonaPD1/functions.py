import os
import re
import shutil
import sys
import time
from difflib import SequenceMatcher
from io import BytesIO
from typing import Dict, Optional, Tuple
import html

import inflect
import pyautogui
import requests
from plyer import notification
from pyautogui import ImageNotFoundException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from seleniumbase.common.exceptions import ElementNotVisibleException

from utils import convert_to_mb, generate_md5_hash, get_iconverted_value, parse_date,check_for_duplicate_hash,create_database_session


# Constants
IMAGE_FOLDER = "images"
DOWNLOAD_PATTERN = r"Download\s+(.+\.\w+)"
CAPTCHA_TIMEOUT = 7
CAPTCHA_API_URL = "http://127.0.0.1:8000"

COCO_CLASSES = {
    1: "person",
    2: "bicycle",
    3: "car",
    4: "motorcycle",
    5: "airplane",
    6: "bus",
    7: "train",
    8: "truck",
    9: "boat",
    10: "traffic light",
    11: "fire hydrant",
    13: "stop sign",
    14: "parking meter",
    15: "bench",
    16: "bird",
    17: "cat",
    18: "dog",
    19: "horse",
    20: "sheep",
    21: "cow",
    22: "elephant",
    23: "bear",
    24: "zebra",
    25: "giraffe",
    27: "backpack",
    28: "umbrella",
    31: "handbag",
    32: "tie",
    33: "suitcase",
    34: "frisbee",
    35: "skis",
    36: "snowboard",
    37: "sports ball",
    38: "kite",
    39: "baseball bat",
    40: "baseball glove",
    41: "skateboard",
    42: "surfboard",
    43: "tennis racket",
    44: "bottle",
    46: "wine glass",
    47: "cup",
    48: "fork",
    49: "knife",
    50: "spoon",
    51: "bowl",
    52: "banana",
    53: "apple",
    54: "sandwich",
    55: "orange",
    56: "broccoli",
    57: "carrot",
    58: "hot dog",
    59: "pizza",
    60: "donut",
    61: "cake",
    62: "chair",
    63: "couch",
    64: "potted plant",
    65: "bed",
    67: "dining table",
    70: "toilet",
    72: "tv",
    73: "laptop",
    74: "mouse",
    75: "remote",
    76: "keyboard",
    77: "cell phone",
    78: "microwave",
    79: "oven",
    80: "toaster",
    81: "sink",
    82: "refrigerator",
    84: "book",
    85: "clock",
    86: "vase",
    87: "scissors",
    88: "teddy bear",
    89: "hair drier",
    90: "toothbrush",
}

engine = inflect.engine()


def set_filter_and_search(sb) -> None:
    """Sets the filter to StatusCode=1 and triggers search."""
    sb.click(
        "/html/body/form[1]/div[3]/div/main/div/div[2]/div[4]/div/div[1]/div/div/table/tbody/tr[2]/td[2]/div/div/div/input[1]",
        by="xpath",
        timeout=10,
        delay=2,
        scroll=True,
    )
    sb.sleep(1)
    sb.click("li#body_x_selStatusCode_1_val")
    sb.sleep(1)
    sb.click("#body_x_prxFilterBar_x_cmdSearchBtn")
    sb.sleep(3)


def get_bid_data(sb, bid_index: int) -> Dict:
    """Extracts bid data from the table."""
    print(f"=====================================")
    sb.slow_scroll_to(
        f"table#body_x_grid_grd > tbody > tr:nth-child({bid_index}) > td:nth-child(2)",
        by="css selector",
        timeout=5,
    )

    bid_id = sb.find_element(
        f"table#body_x_grid_grd > tbody > tr:nth-child({bid_index}) > td:nth-child(2)",
        by="css selector",
    ).text.strip()

    print(f" Bid Number = {bid_id}")

    bid_title = sb.find_element(
        f"table#body_x_grid_grd > tbody > tr:nth-child({bid_index}) > td:nth-child(3)",
    ).text.strip()

    print(f"Bid Descriptions = {bid_title}")

    try:
        agency_name = sb.find_element(
            f"table#body_x_grid_grd > tbody > tr:nth-child({bid_index}) > td:nth-child(6) > ul > li:nth-child(1)"
        ).text.strip()
    except Exception:
        agency_name = sb.find_element(
            f"table#body_x_grid_grd > tbody > tr:nth-child({bid_index}) > td:nth-child(6)"
        ).text.strip()

    due_date = sb.find_element(
        f"table#body_x_grid_grd > tbody > tr:nth-child({bid_index}) > td:nth-child(12)",
    ).text.strip()

    print(f"Due Date = {due_date}")

    return {
        bid_index: {
            "bid_no": bid_id,
            "bid_title": bid_title,
            "bid_due_date": parse_date(due_date),
            "agency_name": agency_name,
            "files_info": {},
        }
    }


def go_to_main_page(sb):
    """Navigates back to the main page."""
    sb.click(
        "button#proxyActionBar_x_btnReturn",
        by="css selector",
        timeout=10,
        delay=2,
        scroll=True,
    )


def add_cookie(sb, cookie_string: str):
    """Adds cookies to the browser session."""
    cookies = [item.strip() for item in cookie_string.split(";")]
    for cookie in cookies:
        if "=" in cookie:
            name, value = cookie.split("=", 1)
            sb.add_cookie({"name": name.strip(), "value": value.strip()})


def extract_asp_net_session_id(cookies: list) -> str:
    """Extracts ASP.NET SessionId from cookies."""
    for cookie in cookies:
        if cookie.name == "ASP.NET_SessionId":
            return f"ASP.NET_SessionId={cookie.value}"
    return ""


def click_on_screen(sb, image_name: str, message_title: str, message_text: str):
    """Locates and clicks an image on screen using PyAutoGUI."""
    image_path = os.path.join(IMAGE_FOLDER, image_name)
    try:
        pyautogui.screenshot("screen.png")
        object_location = pyautogui.locateOnScreen(image_path, confidence=0.7)
        if object_location:
            pyautogui.click(pyautogui.center(object_location))
            sb.sleep(2)
    except ImageNotFoundException:
        notification.notify(
            title=message_title,
            message=message_text,
            app_icon=None,
            timeout=7,
        )
        _ = input(message_text)


def click_captcha_button(sb, button_name: str):
    """Helper to click captcha UI buttons (reload, verify, close)."""
    button_map = {
        "reload": "reload.jpg",
        "verify": "verify.jpg",
        "close": "close.jpg",
        "captcha": "captcha.jpg",
    }

    if button_name not in button_map:
        raise ValueError(f"Unknown button: {button_name}")

    click_on_screen(
        sb,
        image_name=button_map[button_name],
        message_title=f"{button_name.capitalize()} button not found",
        message_text=f"Press {button_name} manually and press enter to continue...",
    )


def get_label_and_grid_size(sb) -> Tuple[str, Tuple[int, int], bool]:
    """Extracts target label and grid configuration from reCAPTCHA."""
    sb.sleep(2)

    raw_instructions = sb.get_text(
        selector=".rc-imageselect-instructions",
        by="css selector",
        timeout=CAPTCHA_TIMEOUT,
    )

    instructions = raw_instructions.split("\n")
    raw_label = instructions[-1] if len(instructions) == 2 else instructions[-2]

    if raw_label == "a fire hydrant":
        target_label = "fire hydrant"
    elif raw_label == "bus":
        target_label = "bus"
    else:
        target_label = engine.singular_noun(raw_label) or raw_label

    grid_size = (
        (4, 4) if "select all squares with" in raw_instructions.lower() else (3, 3)
    )

    solve_again = any(
        phrase in raw_instructions.lower()
        for phrase in [
            "if there are none, click skip",
            "click verify once there are none left",
        ]
    )

    return target_label, grid_size, solve_again


def get_image_data(sb) -> BytesIO:
    """Captures captcha image as BytesIO."""
    image = sb.find_element(
        "/html/body/div/div/div[2]/div[2]/div", timeout=CAPTCHA_TIMEOUT
    )
    png_bytes = image.screenshot_as_png

    with open("captcha_screenshot.png", "wb") as f:
        f.write(png_bytes)

    return BytesIO(png_bytes)


def detect_objects_in_captcha(
    image_data: BytesIO, target_label: str, grid_size: Tuple[int, int]
) -> Dict:
    """Sends image to detection API and returns results."""
    response = requests.post(
        f"{CAPTCHA_API_URL}/detect",
        files={"image": ("image.jpg", image_data, "image/jpeg")},
        data={
            "target_label": target_label,
            "grid_rows": grid_size[0],
            "grid_cols": grid_size[1],
        },
    )

    return response.json()


def click_captcha_grid_cells(sb, grid_indexes: list, cols: int):
    """Clicks specified grid cells in the captcha."""
    for grid_index in grid_indexes:
        row = (grid_index // cols) + 1
        col = (grid_index % cols) + 1

        element = sb.find_element(
            f"/html/body/div/div/div[2]/div[2]/div/table/tbody/tr[{row}]/td[{col}]"
        )

        ActionChains(sb.driver).move_to_element(element).click().perform()


def check_captcha_error(sb) -> Optional[str]:
    """Checks for captcha error messages."""
    error_selectors = [
        "div.rc-imageselect-incorrect-response",
        "/html/body/div/div/div[2]/div[4]",
    ]

    for selector in error_selectors:
        try:
            by = "css selector" if selector.startswith("div") else "xpath"
            error_msg = sb.get_text(
                selector=selector, by=by, timeout=CAPTCHA_TIMEOUT
            ).strip()
            if error_msg:
                return error_msg
        except ElementNotVisibleException:
            continue

    return None


def solve_image_captcha(sb) -> bool:
    """Main function to solve image-based reCAPTCHA."""
    target_label, grid_size, solve_again = get_label_and_grid_size(sb)
    no_of_times_solved = 0
    first_time = True

    def reload_captcha():
        nonlocal first_time, target_label, grid_size, solve_again

        click_captcha_button(sb, "reload")
        first_time = True
        sb.sleep(2)
        target_label, grid_size, solve_again = get_label_and_grid_size(sb)

    while True:
        if no_of_times_solved >= 10:
            is_solved = solve_captcha(sb, already_inside_iframe=True)
            if is_solved:
                break

        # Validate label
        if target_label not in COCO_CLASSES.values():
            reload_captcha()
            continue

        # Get detection results
        image_data = get_image_data(sb)
        response = detect_objects_in_captcha(image_data, target_label, grid_size)

        total_detections = response["total_detections"]
        grid_indexes = response["grid_indexes"]
        cols = response["grid_size"]["cols"]

        # Handle no detections on first attempt
        if first_time and not total_detections:
            reload_captcha()
            continue

        # Handle no detections on subsequent attempts
        if not first_time and not total_detections:
            # Check if captcha still visible
            try:
                pyautogui.screenshot("screen.png")
                pyautogui.locateOnScreen(
                    f"./{IMAGE_FOLDER}/captcha-solved.jpg", confidence=0.7
                )
                click_captcha_button(sb, "close")
            except ImageNotFoundException:
                click_captcha_button(sb, "verify")

                error_msg = check_captcha_error(sb)
                if error_msg:
                    reload_captcha()
                    continue

                break

        # Click detected grid cells
        if total_detections:
            click_captcha_grid_cells(sb, grid_indexes, cols)
            no_of_times_solved += 1

        # Handle multi-round solving for 3x3 grids
        if solve_again and grid_size[0] != 4:
            first_time = False
            sb.sleep(6)
            continue

        # Verify solution
        click_captcha_button(sb, "verify")

        error_msg = check_captcha_error(sb)
        if error_msg:
            reload_captcha()
            continue

        try:
            pyautogui.screenshot("screen.png")
            pyautogui.locateOnScreen(
                f"./{IMAGE_FOLDER}/captcha-solved.jpg", confidence=0.7
            )
            click_captcha_button(sb, "close")
            break
        except ImageNotFoundException:
            reload_captcha()
            continue


def solve_captcha(sb, already_inside_iframe: bool = False) -> bool:
    """Orchestrates the complete captcha solving process."""
    if not already_inside_iframe:
        sb.uc_gui_click_captcha()
        sb.sleep(2)

        # Switch to captcha iframe
        if sb.is_element_visible("/html/body/div/div[4]/iframe"):
            try:
                sb.switch_to_frame(frame="/html/body/div/div[4]/iframe", timeout=20)
                print("[+] Switched to iframe!\n")
            except Exception:
                sb.switch_to_frame(
                    frame="/html/body/form/div/div/div/iframe", timeout=20
                )
                if sb.is_element_visible(
                    "/html/body/div[2]/div[3]/div[1]/div/div/span/div[4]"
                ):
                    sb.switch_to_default_content()
                    return True
        else:
            print("[+] Captcha auto-solved...")
            return True

    # Try audio captcha
    sb.click('//*[@id="recaptcha-audio-button"]')

    try:
        audio_url = sb.get_attribute("/html/body/div/div/div[7]/a", "href", timeout=3)
        response = requests.get(audio_url)
        with open("audio.mp3", "wb") as f:
            f.write(response.content)
        sb.sleep(1)
    except Exception:
        print("[-] Could not download audio!")
        return False

    # Transcribe audio
    with open("audio.mp3", "rb") as f:
        response = requests.post(f"{CAPTCHA_API_URL}/transcribe", files={"audio": f})

    text = response.json()["text"]

    sb.send_keys("//*[@id='audio-response']", text, timeout=3)
    sb.click("//*[@id='recaptcha-verify-button']")
    sb.switch_to_default_content()
    sb.sleep(1)

    return True


def is_file_downloaded(download_dir: str, file_name: str, timeout: int = 200) -> bool:
    """Checks if file download is complete."""
    file_path = os.path.join(download_dir, file_name)
    crdownload_path = file_path + ".crdownload"
    seconds_waited = 0
    extend_threshold = 10

    while seconds_waited < timeout:
        if os.path.exists(crdownload_path):
            time.sleep(1)
            seconds_waited += 1

            if timeout - seconds_waited <= extend_threshold:
                seconds_waited = 0

            continue

        if os.path.exists(file_path):
            initial_size = os.path.getsize(file_path)
            time.sleep(1)
            final_size = os.path.getsize(file_path)

            if initial_size == final_size:
                return True

        time.sleep(1)
        seconds_waited += 1

    return False


def sanitize_filename(filename: str) -> str:
    """
    Sanitizes filename while preserving dots to prevent
    double-extension issues (e.g., .docx.pdf).
    """
    root, ext = os.path.splitext(filename)
    root = re.sub(r"[^a-zA-Z0-9_.-]", "_", root)
    return f"{root}{ext}"


def get_similarity(str1: str, str2: str) -> float:
    """Returns the similarity index between two strings."""
    return SequenceMatcher(None, str1, str2).ratio()


def download_file(
    sb,
    file_element: WebElement,
    script_directory: str,
    download_path: str,
    ecgains: str,
    bid: Dict,
    bid_index: int,
    file_index: int,
    smi_data_url: str,
) -> Tuple[Dict, int]:
    """Downloads a file from the bid page and returns file info."""
    file = {}

    # download_links = file_element.find_elements(
    #     By.CSS_SELECTOR, "a[href*='download_public']"
    # )

    download_links = file_element.find_elements(
        By.CSS_SELECTOR, "a[href*='download_public']"
    ) or []

    if not download_links:
        return {}, file_index

    for download_link in download_links:
        file_url = download_link.get_attribute("href")
        filename = download_link.get_attribute("data-html")

        raw = download_link.get_attribute("data-html") or ""
        raw = html.unescape(html.unescape(raw))   # <-- IMPORTANT for &amp;amp;

        match = re.search(DOWNLOAD_PATTERN, raw)
        if match:
            filename = match.group(1).strip()
        else:
            filename = download_link.text.strip()  # fallback

        new_file_name = sanitize_filename(filename)

        md5_hash = generate_md5_hash(
            ecgain=ecgains,
            bidno=bid[bid_index]["bid_no"],
            filename=new_file_name,
        )

        duplicate_hash_session = None

        try:

            duplicate_hash_session, _ = create_database_session(database_url=smi_data_url)

            is_duplicate = check_for_duplicate_hash(
                session=duplicate_hash_session,
                hash=md5_hash
            )

            if is_duplicate:
                print(f"[{bid_index}] Attachment {new_file_name} duplicate. Skipping...")
                continue

        except Exception as e:

            print(f"[{bid_index}] Hash check issue: {e}")
            continue

        finally:

            if duplicate_hash_session:

                try:
                    duplicate_hash_session.close()
                except Exception:
                    pass


        # if check_for_duplicate_hash(session=db_session, hash=md5_hash):
        #     print("Duplicate file detected. Skipping...")
        #     continue


        # Download file
        print(f"[+] Downloading {file_index} - {new_file_name}...")
        download_link.click()
        sb.sleep(2)

        # Switch to new window
        sb.switch_to_window(sb.driver.window_handles[-1])
        sb.sleep(1)
        sb.switch_to_window(sb.driver.window_handles[-1])

        # Check for captcha
        try:
            sb.assert_element_present("table#body_x_plhCaptcha", timeout=10)
        except Exception:
            print("[-] Captcha not found!")
            sb.driver.quit()
            sys.exit()

        click_captcha_button(sb, "captcha")
        sb.sleep(2)
        # Captcha may auto solve itself
        try:
            sb.switch_to_frame("/html/body/div/div[4]/iframe")
            # Solve image captcha
            solve_image_captcha(sb)
        except Exception:
            # Close captcha window
            click_captcha_button(sb, "close")

        # Wait for download
        # print(sb.get_downloaded_files(regex=None, browser=False))     # RETURNS FILENAMES IN A LIST
        try:
            sb.assert_downloaded_file(new_file_name, timeout=180, browser=False)
        except Exception:
            continue

        # OPTIONAL CHECK: USE SIMILARITY INDEX BETWEEN DOWNLOADED FILENAME AND THE SANITIZED FILENAME

        sb.sleep(1)

        # Move file to final location
        shutil.move(
            os.path.join(script_directory, "downloaded_files", new_file_name),
            os.path.join(download_path, new_file_name),
        )

        sb.sleep(1)

        # Calculate file metadata
        file_size_in_mb = f"{convert_to_mb(size=os.path.getsize(os.path.join(download_path, new_file_name)), original_unit='B')} MB"
        iconverted = get_iconverted_value(filename=new_file_name)

        file[file_index] = {
            "file_name": filename,
            "new_file_name": new_file_name,
            "file_size_in_mb": file_size_in_mb,
            "file_url": file_url,
            "hash": md5_hash,
            "iconverted": iconverted,
        }

        # Return to main window
        sb.switch_to_window(sb.driver.window_handles[0])

        file_index += 1

    return file, file_index
