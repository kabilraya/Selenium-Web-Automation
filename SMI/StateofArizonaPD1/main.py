import json
import os
import sys
import time
from typing import Dict, Union

from seleniumbase import SB

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# sys.path.append(os.getcwd())

from functions import (
    add_cookie,
    download_file,
    extract_asp_net_session_id,
    get_bid_data,
    go_to_main_page,
    set_filter_and_search,
    solve_captcha,
)

from utils import (
    create_database_session,
    delete_files_in_directory,
    extract_from_json_and_add_to_db,
    get_env_variables,
    insert_to_spiderrecord_database,
)

start_time: float = time.perf_counter()
script_path: str = os.path.abspath(__file__)
script_directory: str = os.path.dirname(script_path)
env_path: str = os.path.join(script_directory, ".env")
[
    ecgains,
    module_name,
    base_url,
    executable_path,
    download_path,
    server_path,
    json_path,
    browser_type,
    smi_data_url,
    smi_record_url,
    region_name,
    endpoint_url,
    aws_access_key_id,
    aws_secret_access_key,
] = get_env_variables(env_path=env_path)

bid_details: Dict[str, Union[str, dict]] = {
    "ecgains": ecgains,
    "module_name": module_name,
    "base_url": base_url,
    "download_path": download_path,
    "server_path": server_path,
}


# db_session,_ = create_database_session(smi_data_url)
# session = Session()

agency_names_list = []
agency_ecgains = [
    "Accountancy Board=02-04-008-0019-000029",
    "Acupuncture Board of Examiners=02-04-008-0019-000059",
    "African-American Affairs=02-04-008-0019-000050",
    "AHCCCS=02-04-008-0019-000023",
    "Arizona Attorney General=02-04-008-0019-000015",
    "Arizona Auto Theft Authority=02-04-008-0019-000051",
    "Arizona Board of Athletic Training=02-04-008-0019-000052",
    "Arizona Board of Podiatry Examiners=02-04-008-0019-000060",
    "Arizona Board of Psychologist Examiners=02-04-008-0019-000043",
    "Arizona Board of Tax Appeals=02-04-008-0019-000044",
    "Arizona Board of Technical Registration=02-04-008-0019-000045",
    "Arizona Commission for Deaf & Hard of Hearing=02-04-008-0019-000027",
    "Arizona Commission on the Arts=02-04-008-0019-000046",
    "Arizona Cotton Research and Protection Council=02-04-008-0019-000047",
    "Arizona Criminal Justice Commission=02-04-008-0019-000048",
    "Arizona Department of Administration=02-04-008-0019-000000",
    "Arizona Department of Agriculture=02-04-008-0019-000017",
    "Arizona Department of Child Safety=02-04-008-0019-000053",
    "Arizona Department of Corrections=02-04-008-0019-000008",
    "Arizona Department of Economic Security=02-04-008-0019-000001",
    "Arizona Department of Education=02-04-008-0019-000011",
    "Arizona Department of Emergency & Military Afffairs=02-04-008-0019-000012",
    "Arizona Department of Environmental Quality=02-04-008-0019-000014",
    "Arizona Department of Gaming=02-04-008-0019-000054",
    "Arizona Department of Health Services=02-04-008-0019-000005",
    "Arizona Department of Homeland Security=02-04-008-0019-000057",
    "Arizona Department of Public Safety=02-04-008-0019-000003",
    "Arizona Department of Real Estate=02-04-008-0019-000055",
    "Arizona Department of Revenue=02-04-008-0019-000004",
    "Arizona Department of Veteran's Services=02-04-008-0019-000016",
    "Arizona Department of Water Resources=02-04-008-0019-000056",
    "Arizona Exposition & State Fair=02-04-008-0019-000006",
    "Arizona Finance Authority=02-04-008-0019-000058",
    "Arizona Historical Society=02-04-012-0006-000000",
    "Arizona Medical Board=02-04-008-0019-000049",
    "Arizona Navigable Stream Adjudication Commission=02-04-008-0019-000037",
    "Arizona Office of Tourism=02-04-008-0019-000022",
    "Arizona Pioneers' Home=02-04-015-0013-000000",
    "Arizona State Board for Charter Schools=02-04-008-0019-000036",
    "Arizona State Board of Chiropractic Examiners=02-04-008-0019-000040",
    "Arizona State Board of Dental Examiners=02-04-008-0019-000041",
    "Arizona State Board of Dispensing Opticians=02-04-008-0019-000042",
    "Arizona State Board of Massage Therapy=02-04-008-0019-000038",
    "Arizona State Board of Optometry=02-04-008-0019-000039",
    "Arizona State Board of Respiratory Care=02-04-008-0019-000035",
    "Arizona State Land Department=02-04-008-0019-000021",
    "Arizona State Mine Inspector=02-04-008-0019-000092",
    "Arizona State Parks Board=02-04-008-0019-000013",
    "Arizona State Personnel Board=02-04-008-0019-000062",
    "Arizona State Retirement System=02-04-008-0019-000032",
    "Arizona State Treasurer=02-04-008-0019-000061",
    "Arizona Veterinary Medical Examining Board=02-04-008-0029-000000",
    "Board for Private Post-Secondary Education=02-04-008-0019-000063",
    "Board of Barbers=02-04-008-0019-000064",
    "Board of Behavioral Health Examiners=02-04-008-0019-000065",
    "Board of Cosmetology=02-04-008-0019-000066",
    "Board of Equalization=02-04-008-0019-000067",
    "Board of Executive Clemency=02-04-008-0019-000068",
    "Board of Fingerprinting=02-04-008-0019-000069",
    "Board of Funeral Directors and Embalmers=02-04-008-0019-000070",
    "Board of Homeopathic Medical Examiners=02-04-008-0019-000071",
    "Board of Occupational Therapy Examiners=02-04-008-0019-000072",
    "Board of Osteopathic Examiners in Medicine and Surgery=02-04-008-0019-000073",
    "Board of Physical Therapy=02-04-008-0019-000074",
    "Citizens Clean Election Commission=02-04-008-0019-000082",
    "City of Buckeye=05-04-008-0019-000001",
    "City of Chandler=05-04-008-0007-000000",
    "City of Goodyear=05-04-008-0027-000000",
    "City of Mesa=05-04-008-0016-000000",
    "Commission for Postsecondary Education=02-04-008-0019-000024",
    "Constable Ethics Standards and Training Board=02-04-008-0019-000085",
    "Department of Financial Institutions=02-04-008-0019-000075",
    "Department of Forestry and Fire Management=02-04-008-0019-000076",
    "Department of Housing=02-04-008-0019-000077",
    "Department of Insurance=02-04-008-0019-000078",
    "Department of Juvenile Corrections=02-04-008-0019-000010",
    "Department of Liquor Licenses=02-04-008-0019-000079",
    "Department of Transportation=02-04-008-0019-000002",
    "Early Childhood Development and Health Board=02-04-008-0019-000090",
    "Game and Fish Department=02-04-008-0019-000009",
    "Governor's Office of Highway Safety=02-04-008-0019-000080",
    "Industrial Commission of Arizona=02-04-008-0019-000081",
    "Lottery Commission=02-04-008-0019-000007",
    "Maricopa Integrated Health System=09-04-008-0019-000001",
    "Mohave Community College=11-04-009-0003-000000",
    "Naturopathic Physicians Medical Board=02-04-008-0019-000083",
    "Nursing Care Board of Examiners=02-04-008-0019-000086",
    "Office of Administrative Hearings=02-04-008-0019-000091",
    "Office of Economic Opportunity=02-04-008-0019-000084",
    "Office of the Auditor General=02-04-008-0019-000087",
    "Office of the Governor=02-04-008-0019-000089",
    "Pharmacy Board=02-04-008-0019-000088",
    "Prescott Historical Society=02-04-015-0013-000001",
    "Registrar of Contractors=02-04-008-0019-000094",
    "Residential Utility Consumer Office=02-04-008-0019-000095",
    "School Facilities Board=02-04-008-0019-000097",
    "School for the Deaf and Blind=02-04-012-0006-000001",
    "Secretary of State=02-04-008-0019-000093",
    "Sonoran Schools=12-04-008-0011-000000",
    "State Board of Education=02-04-008-0019-000096",
    "State Board of Nursing=02-04-008-0019-000098",
    "Town of Gilbert=05-04-008-0011-000000",
    "Town of Paradise Valley=05-04-008-0031-000000",
    "Yavapai County Community College District=11-04-015-0013-000000",
]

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

# with SB(
#     uc=True,
#     test=True,
#     headless=False,
#     incognito=False,
#     guest_mode=False,
#     undetectable=True,
#     xvfb=False,
#     # binary_location="C:\\Users\\abc\\Downloads\\chrome-win64\\chrome-win64\\chrome.exe",
#     locale="en",
# ) as sb:
with SB(uc=True, test=True, headless=False, undetectable=True, external_pdf=True) as sb:
    # sb.activate_cdp_mode("https://app.az.gov/page.aspx/en/rfp/request_browse_public")
    sb.open("https://app.az.gov/page.aspx/en/rfp/request_browse_public")
    print(f"Opening url")
    sb.sleep(20)

    # Save screenshot
    # screenshot_path = "az_selenium_page.png"
    # sb.save_screenshot(screenshot_path)
    # print(f"[+] Screenshot saved: {screenshot_path}")


    if not sb.is_connected():
        print(f"Reconnecting again")
        sb.sleep(2)
        sb.reconnect()

    # html = sb.driver.execute_script(
    # "return document.documentElement.outerHTML;"
    # )

    # with open("opened_page.html", "w", encoding="utf-8") as f:
    #     f.write(html)

    # # Diagnostics
    # print("Current URL:", sb.get_current_url())
    # print("Page title:", sb.get_title())

    try:
        sb.assert_element_present("table#body_x_grid_grd", timeout=30)
        # sb.is_element_present("//table[@id='body_x_grid_grd']")
        print("Bid table found")
    except Exception:
        print("[-] Bid table not found!")
        sb.driver.quit()
        sys.exit()

    # set_filter_and_search(sb)
    # input('solve the Captcha to verify browser')

    bid_elements = sb.find_elements(
        "table#body_x_grid_grd > tbody > tr", by="css selector"
    )

    filter_and_search = False
    for bid_index, _ in enumerate(bid_elements[:5],start =1):
        # if filter_and_search:
        #     set_filter_and_search(sb)

        bid = get_bid_data(sb, bid_index)

        agency_names_list.append(bid.get(bid_index, {}).get("agency_name", None))

        # CAPTCHA PAGE > FILE PAGE
        sb.click(
            f"table#body_x_grid_grd > tbody > tr:nth-child({bid_index}) > td:nth-child(1) > a",
            by="css selector",
            timeout=10,
            delay=2,
            scroll=True,
        )

        try:
            sb.assert_element_present("div#body_x_captcha_x", timeout=30)
            is_captcha_present = sb.is_element_present("div#body_x_captcha_x", by="id")
            is_solved = solve_captcha(sb)

            if not is_solved:
                print("[-] Captcha not solved!")
                sb.driver.quit()
                sys.exit()

            cookies = extract_asp_net_session_id(sb.cdp.get_all_cookies("Cookie"))
            add_cookie(sb, cookies)

            sb.sleep(2)
        except Exception:
            pass

        file_elements = sb.find_elements(
            "table#body_x_tabc_rfp_ext_prxrfp_ext_x_prxDoc_x_grid_grd > tbody > tr",
            by="css selector",
        )

        print(f"Total files for the bid = {len(file_elements)}")

        file_index = 1
        has_new_files = False
        for file_element in file_elements:
            print(f"Document number = {file_index}")
            file, file_index = download_file(
                sb=sb,
                file_element=file_element,
                script_directory=script_directory,
                download_path=download_path,
                ecgains=ecgains,
                bid=bid,
                bid_index=bid_index,
                file_index=file_index,
                smi_data_url=smi_data_url,
            )

            # Skip updating when no new files were downloaded
            if not file:
                continue

            bid[bid_index]["files_info"].update(file)
            has_new_files = True

        # bid_details.update(bid)

        # Update bid_details only if new files were added
        if has_new_files:
            bid_details.update(bid)

            with open(os.path.join(json_path, "results.json"), "w") as f:
                json.dump(bid_details, f, indent=4)

        # BACK TO ORIGINAL PAGE
        print("\n[+] Back to original page...\n")
        go_to_main_page(sb)
        filter_and_search = True
        sb.sleep(1)
        
    # IMPLEMENT PAGINATION

    sb.driver.quit()


with open(os.path.join(json_path, "results.json"), "w") as f:
    json.dump(bid_details, f, indent=4)

spider_record_data: Dict[str, str] = extract_from_json_and_add_to_db(
    path_to_json=os.path.join(json_path, "results.json"),
    db_url=smi_data_url,
    region_name=region_name,
    endpoint_url=endpoint_url,
    aws_access_key_id=aws_access_key_id,
    aws_secret_access_key=aws_secret_access_key,
    agency_names_list=agency_names_list,
    agency_ecgains_list=agency_ecgains,
)

end_time: float = time.perf_counter()
total_execution_time: int = round((end_time - start_time) / 60)

session, engine = create_database_session(database_url=smi_record_url)
insert_to_spiderrecord_database(
    session=session,
    module_name=module_name.split(".")[0],
    ecgains=ecgains,
    time_elapsed=total_execution_time,
    **spider_record_data,
)

session.close()
engine.dispose()

delete_files_in_directory(download_path)
os.remove(os.path.join(json_path, "results.json"))

print(f"[+] End of script {script_path}!")
