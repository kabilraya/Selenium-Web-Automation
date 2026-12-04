from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from seleniumbase import SB
import sys
import os 
import json
from lxml import html
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..","..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import time
from kabil_utils.get_env import get_env
from kabil_utils.md5_generator import generate_md5_hash
from kabil_utils.session_creator import create_database_session
from kabil_utils.db_duplicate_hash_checker import check_for_duplicate_hash
from functions import download_files, regex_date_filter,solve_recaptcha, captcha_present
from urllib.parse import urljoin,quote
from datetime import datetime
from model.smi_model import SMI
from kabil_utils.multi_agency_db_insertion import extract_from_json_and_insert
from kabil_utils.record_data_insertion import insert_into_record_db
from kabil_utils.db_value_updater import update_value
from kabil_utils.file_remover import delete_files_in_directory
from kabil_utils.extract_bid_number import extract_bid_no
from kabil_utils.extract_date_from_textblock import extract_raw_date
import re
from dotenv import load_dotenv
#make all the path 

import atexit
from datetime import datetime


agency_ecgains = {
    "Accountancy Board": "02-04-008-0019-000029",
    "Acupuncture Board of Examiners": "02-04-008-0019-000059",
    "African-American Affairs": "02-04-008-0019-000050",
    "AHCCCS": "02-04-008-0019-000023",
    "Arizona Attorney General": "02-04-008-0019-000015",
    "Arizona Auto Theft Authority": "02-04-008-0019-000051",
    "Arizona Board of Athletic Training": "02-04-008-0019-000052",
    "Arizona Board of Podiatry Examiners": "02-04-008-0019-000060",
    "Arizona Board of Psychologist Examiners": "02-04-008-0019-000043",
    "Arizona Board of Tax Appeals": "02-04-008-0019-000044",
    "Arizona Board of Technical Registration": "02-04-008-0019-000045",
    "Arizona Commission for Deaf & Hard of Hearing": "02-04-008-0019-000027",
    "Arizona Commission on the Arts": "02-04-008-0019-000046",
    "Arizona Cotton Research and Protection Council": "02-04-008-0019-000047",
    "Arizona Criminal Justice Commission": "02-04-008-0019-000048",
    "Arizona Department of Administration": "02-04-008-0019-000000",
    "Arizona Department of Agriculture": "02-04-008-0019-000017",
    "Arizona Department of Child Safety": "02-04-008-0019-000053",
    "Arizona Department of Corrections": "02-04-008-0019-000008",
    "Arizona Department of Economic Security": "02-04-008-0019-000001",
    "Arizona Department of Education": "02-04-008-0019-000011",
    "Arizona Department of Emergency & Military Afffairs": "02-04-008-0019-000012",
    "Arizona Department of Environmental Quality": "02-04-008-0019-000014",
    "Arizona Department of Gaming": "02-04-008-0019-000054",
    "Arizona Department of Health Services": "02-04-008-0019-000005",
    "Arizona Department of Homeland Security": "02-04-008-0019-000057",
    "Arizona Department of Public Safety": "02-04-008-0019-000003",
    "Arizona Department of Real Estate": "02-04-008-0019-000055",
    "Arizona Department of Revenue": "02-04-008-0019-000004",
    "Arizona Department of Veteran's Services": "02-04-008-0019-000016",
    "Arizona Department of Water Resources": "02-04-008-0019-000056",
    "Arizona Exposition & State Fair": "02-04-008-0019-000006",
    "Arizona Finance Authority": "02-04-008-0019-000058",
    "Arizona Historical Society": "02-04-012-0006-000000",
    "Arizona Medical Board": "02-04-008-0019-000049",
    "Arizona Navigable Stream Adjudication Commission": "02-04-008-0019-000037",
    "Arizona Office of Tourism": "02-04-008-0019-000022",
    "Arizona Pioneers' Home": "02-04-015-0013-000000",
    "Arizona State Board for Charter Schools": "02-04-008-0019-000036",
    "Arizona State Board of Chiropractic Examiners": "02-04-008-0019-000040",
    "Arizona State Board of Dental Examiners": "02-04-008-0019-000041",
    "Arizona State Board of Dispensing Opticians": "02-04-008-0019-000042",
    "Arizona State Board of Massage Therapy": "02-04-008-0019-000038",
    "Arizona State Board of Optometry": "02-04-008-0019-000039",
    "Arizona State Board of Respiratory Care": "02-04-008-0019-000035",
    "Arizona State Land Department": "02-04-008-0019-000021",
    "Arizona State Mine Inspector": "02-04-008-0019-000092",
    "Arizona State Parks Board": "02-04-008-0019-000013",
    "Arizona State Personnel Board": "02-04-008-0019-000062",
    "Arizona State Retirement System": "02-04-008-0019-000032",
    "Arizona State Treasurer": "02-04-008-0019-000061",
    "Arizona Veterinary Medical Examining Board": "02-04-008-0029-000000",
    "Board for Private Post-Secondary Education": "02-04-008-0019-000063",
    "Board of Barbers": "02-04-008-0019-000064",
    "Board of Behavioral Health Examiners": "02-04-008-0019-000065",
    "Board of Cosmetology": "02-04-008-0019-000066",
    "Board of Equalization": "02-04-008-0019-000067",
    "Board of Executive Clemency": "02-04-008-0019-000068",
    "Board of Fingerprinting": "02-04-008-0019-000069",
    "Board of Funeral Directors and Embalmers": "02-04-008-0019-000070",
    "Board of Homeopathic Medical Examiners": "02-04-008-0019-000071",
    "Board of Occupational Therapy Examiners": "02-04-008-0019-000072",
    "Board of Osteopathic Examiners in Medicine and Surgery": "02-04-008-0019-000073",
    "Board of Physical Therapy": "02-04-008-0019-000074",
    "Citizens Clean Election Commission": "02-04-008-0019-000082",
    "City of Buckeye": "05-04-008-0019-000001",
    "City of Chandler": "05-04-008-0007-000000",
    "City of Goodyear": "05-04-008-0027-000000",
    "City of Mesa": "05-04-008-0016-000000",
    "Commission for Postsecondary Education": "02-04-008-0019-000024",
    "Constable Ethics Standards and Training Board": "02-04-008-0019-000085",
    "Department of Financial Institutions": "02-04-008-0019-000075",
    "Department of Forestry and Fire Management": "02-04-008-0019-000076",
    "Department of Housing": "02-04-008-0019-000077",
    "Department of Insurance": "02-04-008-0019-000078",
    "Department of Juvenile Corrections": "02-04-008-0019-000010",
    "Department of Liquor Licenses": "02-04-008-0019-000079",
    "Department of Transportation": "02-04-008-0019-000002",
    "Early Childhood Development and Health Board": "02-04-008-0019-000090",
    "Game and Fish Department": "02-04-008-0019-000009",
    "Governor's Office of Highway Safety": "02-04-008-0019-000080",
    "Industrial Commission of Arizona": "02-04-008-0019-000081",
    "Lottery Commission": "02-04-008-0019-000007",
    "Maricopa Integrated Health System": "09-04-008-0019-000001",
    "Mohave Community College": "11-04-009-0003-000000",
    "Naturopathic Physicians Medical Board": "02-04-008-0019-000083",
    "Nursing Care Board of Examiners": "02-04-008-0019-000086",
    "Office of Administrative Hearings": "02-04-008-0019-000091",
    "Office of Economic Opportunity": "02-04-008-0019-000084",
    "Office of the Auditor General": "02-04-008-0019-000087",
    "Office of the Governor": "02-04-008-0019-000089",
    "Pharmacy Board": "02-04-008-0019-000088",
    "Prescott Historical Society": "02-04-015-0013-000001",
    "Registrar of Contractors": "02-04-008-0019-000094",
    "Residential Utility Consumer Office": "02-04-008-0019-000095",
    "School Facilities Board": "02-04-008-0019-000097",
    "School for the Deaf and Blind": "02-04-012-0006-000001",
    "Secretary of State": "02-04-008-0019-000093",
    "Sonoran Schools": "12-04-008-0011-000000",
    "State Board of Education": "02-04-008-0019-000096",
    "State Board of Nursing": "02-04-008-0019-000098",
    "Town of Gilbert": "05-04-008-0011-000000",
    "Town of Paradise Valley": "05-04-008-0031-000000",
    "Yavapai County Community College District": "11-04-015-0013-000000",
}
class Tee:
    """Writes everything to both the terminal and a log file."""
    def __init__(self, stream, log_file):
        self.stream = stream
        self.log_file = log_file

    def write(self, data):
        self.stream.write(data)
        self.log_file.write(data)
        self.log_file.flush()   # so logs survive a crash

    def flush(self):
        self.stream.flush()
        self.log_file.flush()

    def isatty(self):
        return self.stream.isatty()

    def __getattr__(self, name):
        # fall back to the original stream for anything else (fileno, encoding, etc.)
        return getattr(self.stream, name)


log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs.txt")
log_file = open(log_path, "w", encoding="utf-8")   # "a" = append, keeps old runs

log_file.write(f"\n{'=' * 70}\n")
log_file.write(f"RUN STARTED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
log_file.write(f"{'=' * 70}\n")
log_file.flush()

sys.stdout = Tee(sys.__stdout__, log_file)
sys.stderr = Tee(sys.__stderr__, log_file)


def _close_log():
    log_file.write(f"\nRUN ENDED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    log_file.flush()
    # put the real streams back BEFORE closing, so late shutdown output is safe
    sys.stdout = sys.__stdout__
    sys.stderr = sys.__stderr__
    log_file.close()

atexit.register(_close_log)
start_time = time.perf_counter()

script_path = os.path.abspath(__file__)
script_directory = os.path.dirname(script_path)
env_path = os.path.join(script_directory,".env")
load_dotenv()
[
    ecgains,
    module_name,
    main_url,
    download_path,
    server_path,
    smi_data_url,
    smi_record_url,
    region_name,
    endpoint_url,
    aws_access_key_id,
    aws_secret_access_key
] = get_env(env_path)

download_path=os.path.join(script_directory, "download")

with SB (
    uc = True,
    test = True,
    headless = False,
    incognito = False,
    undetectable= True,
    xvfb=False,
    guest_mode=False,
    disable_features = "ChromePDFViewer",
    external_pdf = True,
    chromium_arg="--disable-popup-blocking",
    locale = "en",
) as sb:
    sb.uc_open_with_reconnect(main_url, reconnect_time=6)

    sb.uc_gui_click_captcha()
    sb.sleep(3)
    sb.switch_to_default_content()
    sb.sleep(10)
    
    
    #Creating a top level directory which consists the top level infomation common for all the bids in one websites
    bid_details = {
    "ecgains": ecgains,
    "module_name": module_name,
    "base_url" : main_url,
    "download_path" : download_path,
    "server_path" : server_path
    }
    status_dropdown_icon = "//label[contains(normalize-space(),'Status')]/following-sibling::div//i[contains(@class,'dropdown')]"
    sb.hover_and_click(hover_selector=status_dropdown_icon, click_selector=status_dropdown_icon)
    sb.sleep(2)
    option_open_to_bid = "//span[@class='text' and normalize-space()='Open for Bidding']"
    sb.hover_and_click(hover_selector=option_open_to_bid, click_selector=option_open_to_bid)
    sb.sleep(2)

    search_button = "//span[normalize-space()='Search']"
    sb.hover_and_click(hover_selector = search_button, click_selector = search_button)
    sb.sleep(5)
    next_page = True
    seen_bid_no = set()
    all_bids = []
    while next_page:
        old_bids = 0
        page_source = sb.get_page_source()
        sb.sleep(2)
        tree = html.fromstring(page_source)
        
        
        project_nodes = tree.xpath("//table[.//input and not(@role)]/tbody/tr")
        all_bids.extend(project_nodes)

        disabled_next_button = "//button[@aria-label = 'Next page' and contains(@class,'disabled')]"
        if sb.is_element_present(disabled_next_button):
            print("No next page left")
            break
        sb.hover_and_click(hover_selector = "//button[@aria-label = 'Next page']", click_selector = "//button[@aria-label = 'Next page']")

        sb.sleep(5)
        
    print(len(all_bids))   
    for node_idx, node in enumerate(all_bids,start=1):
        
        bid_title = node.xpath("./td[3]")[0].text_content().strip()

        bid_no = node.xpath("./td[2]")[0].text_content().strip()
        if bid_no in seen_bid_no:
            continue
        seen_bid_no.add(bid_no)
        if node.xpath("./td[6]/ul"):
            agency = node.xpath("./td[6]/ul/li[1]")[0].text_content().strip()
        else:
            agency = node.xpath("./td[6]")[0].text_content().strip()
        ecgain_to_store = agency_ecgains.get(agency, ecgains)
        
        bid_due_date = node.xpath("./td[12]")[0].text_content().strip()
        formatted_date = regex_date_filter(bid_due_date)
        date_obj = None
        if formatted_date:
            try:
                date_obj = datetime.strptime(formatted_date,"%m/%d/%y").date()
            except ValueError as e:
                try:
                    date_obj = datetime.strptime(formatted_date,"%m/%d/%Y").date()
                except ValueError as e:
                    print(f"Date cannot be parsed with error {e}")
                    continue
        if date_obj and date_obj <= datetime.today().date():
            continue
        
        print(f"Bid Title: {bid_title}\nBid Number: {bid_no}\nBid Due Date: {formatted_date}\nECGAIN: {ecgain_to_store}")
        directed_link = node.xpath("./td[1]/a")[0].get("href","").strip()
        directed_link = urljoin("https://app.az.gov/",directed_link)
        sb.uc_open(directed_link)
        sb.sleep(5)
        if captcha_present(sb):
            if not solve_recaptcha(sb):
                print("Couldn't solve the recaptcha.... Skipping")
                continue
        else:
            print("No captcha on bid page")

        live_tree = html.fromstring(sb.get_page_source())
        file_links = live_tree.xpath("//table[.//td[contains(normalize-space(),'Solicitation Documents')] and contains(@class,'ui')]/tbody/tr")
        print(len(file_links))
        if not file_links:
            continue
        bid_details[node_idx] = {
            "bid_no": bid_no,
            "bid_title": bid_title,          
            "bid_due_date": formatted_date,        
            "agency_name": agency,
            "agency_ecgain" : ecgain_to_store,
            "files_info": {}
        }
        for file_idx, file_link in enumerate(file_links, start = 1):
            
            file_url = file_link.xpath("./td[3]//a")[0].get("href","").strip()
            file_url = urljoin("https://app.az.gov/",file_url)
            download_name = file_link.xpath("./td[1]")[0].text_content().strip()
            print(download_name)
            file_hash = generate_md5_hash(ecgain = ecgain_to_store, bidno = bid_no, filename = download_name )
            # create a session of database to check for duplication of hash and kill the session immediately
            try:
                session, _ = create_database_session(database_url=smi_data_url)
                is_duplicate_hash = check_for_duplicate_hash(session=session, hash=file_hash)
                session.close()
                if is_duplicate_hash:
                    print("Hash Duplication found")
                    continue
            except Exception as e:
                print(f"Session creation failed {e}")
                continue
            new_file_index = len(bid_details[node_idx]["files_info"]) + 1
            file = download_files(sb = sb,
                                  file_url = file_url,
                                  script_directory=script_directory,
                                  download_path=download_path,
                                  file_index=new_file_index,
                                  file_hash=file_hash)
            bid_details[node_idx]["files_info"].update(file)
            
    
    
    has_downloads = any(
        bid["files_info"]
        for key, bid in bid_details.items()
        if isinstance(key, int)
        )
    
    if not has_downloads:
        print("No new files downloaded. Skipping JSON creation and database insertion.")
    else:
        json_path = os.path.join(script_directory, "projects.json")

        with open(json_path, "w", encoding="utf-8") as json_file:
            
            json.dump(bid_details, json_file, indent=4, ensure_ascii=False)

        print(f"JSON saved to: {json_path}")

        bid_counts = extract_from_json_and_insert(
            json_path=json_path,
            db_url=smi_data_url,
            region_name=region_name,
            endpoint_url=endpoint_url,
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
        )
        end_time = time.perf_counter()
        total_execution_time = round((end_time - start_time) / 60)
        total_bids = bid_counts["total_bid"]
        total_new_bid = bid_counts["total_new_bid"]
        total_new_bid_file = bid_counts["total_new_bid_file"]
        print(f"Total bids: {total_bids}")
        print(f"Total new bids: {total_new_bid}")
        print(f"Total new bid files: {total_new_bid_file}")
        print(f"Process took around {total_execution_time}")

        #Inserting the records such as total_bids, total_new_bids, total_new_bid_files and execution_time into Record DB

        session, _ = create_database_session(database_url=smi_record_url)
        insert_into_record_db(
            session = session,
            ecgain=ecgains,
            module_name=module_name.split(".")[0],
            total_bid= total_bids,
            total_new_bid=total_new_bid,
            total_new_bid_files=total_new_bid_file,
            timeelapsed=total_execution_time
        )

        update_value(
                    db_url=smi_record_url, 
                    query="UPDATE tbl_smirecord SET brokenFlag = :broken_flag_value, server = :server_value, " \
                    "baseURL = :baseURL_value WHERE moduleName = :module_name_value", 
                    new_values={"broken_flag_value": 0, "server_value": "nplproductionSelenium1", "baseURL_value": main_url}, 
                    condition_values={"module_name_value": module_name.split(".")[0]},
                    )
        delete_files_in_directory(download_path)
    
        print("Scraping Successful")

    

