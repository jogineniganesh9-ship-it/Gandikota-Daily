# ============================================================
# CODE 2 - YSR KADAPA RESERVOIRS AUTO CHECK
# File: gandikota_telegram.py
# GitHub Actions - Prathi 30 Mins ki - Run avuthundhi!
# 7 Dams - Eppudu - Telegram ki - Vasthayi!
# Miss ayithe - "SITE LO DORAKALEDHU" ani - Chepthundhi!
# Update Avvakapothe - "NO NEW UPDATE" ani - Chepthundhi!
# ============================================================

from playwright.sync_api import sync_playwright
import datetime, requests, os, json
from datetime import timedelta

print("START")

# NUVVU ICHINA KADAPA LIST - IDE TRACK CHESTHAM
TARGET_RESERVOIRS = [
    "Gandikota",
    "Mylavaram",
    "Brahmamsagar",
    "Chitravati",
    "Buggavanka",
    "Veligallu",
    "Pincha"
]

url = f"https://apwrims.ap.gov.in/mis/reservoir/summary/summaryTable?viewType=river&type=totalReservoirs&cType=SENSOR&pType=STATE&hierarchyId=RESERVOIR_MIS&location=AP%23%236f86292b-dd9a-4987-bb8f-c3940263b349&startDate={datetime.date.today().strftime('%Y-%m-%d')}&endDate={datetime.date.today().strftime('%Y-%m-%d')}&scadaLocation=&page="

def to_ist(raw_time):
    try:
        dt = None
        for fmt in ("%b %d- %Y %I:%M %p", "%b %d, %Y %I:%M %p", "%b %d- %Y %H:%M"):
            try:
                dt = datetime.datetime.strptime(raw_time.strip(), fmt)
                break
            except:
                continue
        if dt is None:
            return raw_time.strip()
        return (dt + timedelta(hours=5, minutes=30)).strftime("%b %d- %Y %I:%M %p")
    except:
        return raw_time.strip()

def clear_search_properly(page, box):
    # Search ni - 100% Clear cheyadaniki!
    try:
        box.click()
    except:
        pass
    try:
        box.fill("")
    except:
        pass
    try:
        page.keyboard.press("Control+A")
    except:
        pass
    try:
        page.keyboard.press("Backspace")
    except:
        pass
    try:
        page.keyboard.press("Enter")
    except:
        pass
    page.wait_for_timeout(2500)
    try:
        val = box.input_value()
        if val.strip() != "":
            box.fill("")
            page.keyboard.press("Enter")
            page.wait_for_timeout(2000)
    except:
        pass

found_data = {}  # name -> data

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(url, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(12000)

    # Table - Vachindha - Check chey!
    for _ in range(5):
        if page.locator("table").count() > 0:
            break
        page.wait_for_timeout(3000)
    print(f"Tables Loaded: {page.locator('table').count()}")

    # Prathi Reservoir ni okkokati ga search chesi teesukuntam
    for target_name in TARGET_RESERVOIRS:
        found = False
        # Dorakakapothe - 3 Sarlu - Retry!
        for attempt in range(3):
            try:
                print(f"\n--- SEARCHING: {target_name} - Attempt {attempt+1}/3 ---")
                box = page.locator("input").nth(1)
                clear_search_properly(page, box)

                box.click()
                page.keyboard.type(target_name, delay=80)
                page.keyboard.press("Enter")
                page.wait_for_timeout(6000)

                rows = page.locator("table tbody tr")
                print(f"  Total Rows in Page: {rows.count()}")

                for i in range(rows.count()):
                    try:
                        row_text = rows.nth(i).inner_text().lower()
                    except:
                        continue
                    if target_name.lower() not in row_text:
                        continue
                    cells = rows.nth(i).locator("td")
                    if cells.count() < 12:
                        print(f"  Row dorikindhi kani cells < 12: {cells.count()} - Skip")
                        continue
                    data = [cells.nth(j).inner_text().strip().replace("\n", " ") for j in range(cells.count())]
                    print(f"FOUND {target_name}: {data}")
                    found_data[target_name] = data
                    found = True
                    break

                if found:
                    break
                else:
                    print(f"  Attempt {attempt+1} - NOT FOUND - Malli Try!")
                    page.wait_for_timeout(3000)

            except Exception as e:
                print(f"ERROR for {target_name} Attempt {attempt+1}: {e}")
                continue

        if not found:
            print(f"❌ NOT FOUND FINAL: {target_name} - 3 Sarlu Try chesina Dorakaledhu!")

    browser.close()

print(f"\nFound: {list(found_data.keys())}")
missing = [t for t in TARGET_RESERVOIRS if t not in found_data]
print(f"Missing: {missing}")

if not found_data:
    print("EM RESERVOIR DORAKALEDHU")
    exit()

# Last sent times - prathi reservoir ki okati
last_file = "last_sent_kadapa.json"
last_data = {}
if os.path.exists(last_file):
    with open(last_file, "r") as f:
        try:
            last_data = json.load(f)
        except:
            last_data = {}

print(f"LAST DATA: {last_data}")

updated_list = []
new_last_data = dict(last_data)

for name in TARGET_RESERVOIRS:
    if name not in found_data:
        continue
    data = found_data[name]
    ist_time = to_ist(data[2])
    last_time = last_data.get(name, "")
    print(f"{name} | LAST: {last_time} | CURRENT: {ist_time}")
    if last_time == ist_time:
        continue
    updated_list.append((name, data, ist_time))
    new_last_data[name] = ist_time

print(f"Updated List: {[n for n, _, _ in updated_list]}")

token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHAT_ID"]

# Miss ayina Dams gurinchi - Separate ga - Telegram lo - Cheppu!
if missing:
    miss_msg = f"⚠️ KADAPA - MISSING DAMS!\n📅 {datetime.datetime.now().strftime('%d %b %Y %I:%M %p')}\n\nEe Dams - Site lo Dorakaledhu:\n"
    for m in missing:
        miss_msg += f"❌ {m}\n"
    miss_msg += "\nSite lo peru marindha / Data update avvaledha - Check cheyandi!"
    print(miss_msg)
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat_id, "text": miss_msg})
    except Exception as e:
        print(f"Miss Msg Fail: {e}")

# Anni 7 Dams - Kalipi - Okate Neat Message!
# Update ayina - ✅ - Update avvakapoyina - ⏸️ - Ani - Chupistham!
# Anduke - Eppudu - 6 kadhu - 7 - Vasthayi!
msg = f"🌊 YSR KADAPA - RESERVOIRS UPDATE\n📅 {datetime.datetime.now().strftime('%d %b %Y %I:%M %p')}\n"
for name in TARGET_RESERVOIRS:
    if name not in found_data:
        msg += f"\n━━━━━━━━━━━━━━\n📍 {name}\n❌ SITE LO DORAKALEDHU!\n"
        continue
    data = found_data[name]
    ist_time = to_ist(data[2])
    is_updated = any(n == name for n, _, _ in updated_list)
    status = "✅ NEW UPDATE" if is_updated else "⏸️ NO NEW UPDATE - Old Data Same"
    msg += f"\n━━━━━━━━━━━━━━\n📍 {name}\n{status}\n🕒 Updated: {ist_time}\n📏 Level: {data[4]} Feet\n💧 Storage: {data[5]} TMC\n🏊 Capacity: {data[3]} TMC\n⬇️ Inflow: {data[8]} Cusecs | ⬆️ Outflow: {data[9]} Cusecs\n"

print(msg)
r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat_id, "text": msg})
print(r.text)

if r.status_code == 200:
    with open(last_file, "w") as f:
        json.dump(new_last_data, f, indent=2)
    print(f"TELEGRAM PAMPINCHAM - {len(updated_list)} UPDATED / {len(found_data)} FOUND / {len(TARGET_RESERVOIRS)} TOTAL!")
else:
    print("TELEGRAM FAIL - TIME SAVE CHEYALEDHU")
