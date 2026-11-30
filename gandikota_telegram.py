# ============================================================
# CODE 2 - YSR KADAPA - FIXED VERSION
# Paatha Working Code - Same! + 2 Safe Fixes Matrame!
# networkidle - LEDHU! - Fail Avvadhu!
# ============================================================

from playwright.sync_api import sync_playwright
import datetime, requests, os, json
from datetime import timedelta

print("START")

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

found_data = {}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    # ✅ FIX 1: Paatha Code la - Simple goto! networkidle - LEDHU!
    page.goto(url)
    page.wait_for_timeout(10000)

    # Prathi Reservoir ni okkokati ga search chesi teesukuntam
    for target_name in TARGET_RESERVOIRS:
        try:
            print(f"\n--- SEARCHING: {target_name} ---")
            box = page.locator("input").nth(1)
            box.click()
            box.fill("")
            page.keyboard.type(target_name, delay=100)
            page.wait_for_timeout(4000)

            tables = page.locator("table")
            got = False
            for i in range(tables.count()):
                if target_name.lower() in tables.nth(i).inner_text().lower():
                    row = tables.nth(i).locator(f"tr:has-text('{target_name}')").first
                    if row.count() == 0:
                        continue
                    cells = row.locator("td")
                    if cells.count() < 12:
                        continue
                    data = [cells.nth(j).inner_text().strip().replace("\n", " ") for j in range(cells.count())]
                    print(f"FOUND {target_name}: {data}")
                    found_data[target_name] = data
                    got = True
                    break
            if not got:
                print(f"NOT FOUND: {target_name} - Site lo peru verela undochu")

            # Next search kosam clear chey - Paatha Code - Same!
            box.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            page.wait_for_timeout(1000)

        except Exception as e:
            print(f"ERROR for {target_name}: {e}")
            continue

    browser.close()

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

# ✅ FIX 2: Ikkada Matrame - Marindhi!
# Mundhu: Update Lekapothe - Exit - Ayipoyedhi - Anduke - 6 ye - Vachevi!
# Ippudu: Update Lekapoyina - Anni 7 Dams - Pampistham!
# Anduke - Eppudu - 7 - Vasthayi!

token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHAT_ID"]

# Anni kalipi okate neat message - 7 Dams - Eppudu!
msg = f"🌊 YSR KADAPA - RESERVOIRS UPDATE\n📅 {datetime.datetime.now().strftime('%d %b %Y %I:%M %p')}\n"
for name in TARGET_RESERVOIRS:
    if name not in found_data:
        msg += f"\n━━━━━━━━━━━━━━\n📍 {name}\n❌ SITE LO DORAKALEDHU!\n"
        continue
    data = found_data[name]
    ist_time = to_ist(data[2])
    is_updated = any(n == name for n, _, _ in updated_list)
    status = "✅ NEW UPDATE" if is_updated else "⏸️ NO NEW UPDATE"
    msg += f"\n━━━━━━━━━━━━━━\n📍 {name}\n{status}\n🕒 Updated: {ist_time}\n📏 Level: {data[4]} Feet\n💧 Storage: {data[5]} TMC\n🏊 Capacity: {data[3]} TMC\n⬇️ Inflow: {data[8]} Cusecs | ⬆️ Outflow: {data[9]} Cusecs\n"

print(msg)
r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat_id, "text": msg})
print(r.text)

if r.status_code == 200:
    with open(last_file, "w") as f:
        json.dump(new_last_data, f, indent=2)
    print(f"TELEGRAM PAMPINCHAM - {len(updated_list)} UPDATED / {len(found_data)} FOUND!")
else:
    print("TELEGRAM FAIL - TIME SAVE CHEYALEDHU")
