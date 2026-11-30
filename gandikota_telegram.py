# ============================================================
# CODE 2 - FINAL - ERR_NAME_NOT_RESOLVED FIX
# Site Down ayina - Retry chesthundhi! Fail Avvadhu!
# ============================================================
from playwright.sync_api import sync_playwright
import datetime, requests, os, json, time, traceback
from datetime import timedelta

print("START", flush=True)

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

def send_telegram(text):
    try:
        token = os.environ.get("BOT_TOKEN", "")
        chat_id = os.environ.get("CHAT_ID", "")
        if not token or not chat_id:
            print("BOT_TOKEN / CHAT_ID - Ledu!")
            return
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat_id, "text": text}, timeout=20)
        print(f"Telegram: {r.status_code}")
    except Exception as e:
        print(f"Telegram Fail: {e}")

# Mottham - Try lo!
try:
    found_data = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # ✅ FIX - ERR_NAME_NOT_RESOLVED kosam - 3 Sarlu Retry!
        page_loaded = False
        for attempt in range(3):
            try:
                print(f"Opening Site - Attempt {attempt+1}/3 ...", flush=True)
                page.goto(url, timeout=60000)
                print("Goto OK - Site Open Ayindhi!", flush=True)
                page_loaded = True
                break
            except Exception as e:
                print(f"Attempt {attempt+1} Fail: {e}", flush=True)
                if "ERR_NAME_NOT_RESOLVED" in str(e):
                    print("DNS Problem! - 20 Sec Aagi - Malli Try!", flush=True)
                if attempt < 2:
                    time.sleep(20)
                else:
                    print("3 Sarlu Try Chesina - Site Raledhu!", flush=True)

        if not page_loaded:
            send_telegram(f"⚠️ KADAPA BOT - SITE DOWN!\n📅 {datetime.datetime.now().strftime('%d %b %Y %I:%M %p')}\n\napwrims.ap.gov.in - Open Avvatledhu!\nError: ERR_NAME_NOT_RESOLVED\nAP Govt Server / DNS Problem!\n\nSite Vachaka - Malli Auto ga - Vasthundhi!")
            print("SITE DOWN - Telegram Pampincham - Exit 0 - Fail Avvatledhu!")
            browser.close()
            exit(0)

        page.wait_for_timeout(10000)
        print(f"Tables: {page.locator('table').count()} Inputs: {page.locator('input').count()}", flush=True)

        for target_name in TARGET_RESERVOIRS:
            try:
                print(f"\n--- SEARCHING: {target_name} ---", flush=True)
                box = page.locator("input").nth(1)
                box.click(timeout=10000)
                box.fill("")
                page.keyboard.type(target_name, delay=100)
                page.wait_for_timeout(4000)

                tables = page.locator("table")
                got = False
                for i in range(tables.count()):
                    try:
                        txt = tables.nth(i).inner_text().lower()
                    except:
                        continue
                    if target_name.lower() in txt:
                        row = tables.nth(i).locator(f"tr:has-text('{target_name}')").first
                        if row.count() == 0:
                            continue
                        cells = row.locator("td")
                        if cells.count() < 12:
                            continue
                        data = [cells.nth(j).inner_text().strip().replace("\n", " ") for j in range(cells.count())]
                        print(f"FOUND {target_name}: {data}", flush=True)
                        found_data[target_name] = data
                        got = True
                        break
                if not got:
                    print(f"NOT FOUND: {target_name}", flush=True)
                box.click()
                page.keyboard.press("Control+A")
                page.keyboard.press("Backspace")
                page.wait_for_timeout(1000)
            except Exception as e:
                print(f"ERROR for {target_name}: {e}", flush=True)
                continue
        browser.close()

    print(f"Found: {list(found_data.keys())}", flush=True)

    if not found_data:
        send_telegram(f"⚠️ KADAPA - DATA DORAKALEDHU!\n📅 {datetime.datetime.now().strftime('%d %b %Y %I:%M %p')}\nSite Open Ayindhi - Kani - Table Raledhu!")
        exit(0)

    last_file = "last_sent_kadapa.json"
    last_data = {}
    if os.path.exists(last_file):
        with open(last_file, "r") as f:
            try:
                last_data = json.load(f)
            except:
                last_data = {}

    updated_list = []
    new_last_data = dict(last_data)
    for name in TARGET_RESERVOIRS:
        if name not in found_data:
            continue
        data = found_data[name]
        ist_time = to_ist(data[2])
        last_time = last_data.get(name, "")
        print(f"{name} | LAST: {last_time} | CURRENT: {ist_time}", flush=True)
        if last_time == ist_time:
            continue
        updated_list.append((name, data, ist_time))
        new_last_data[name] = ist_time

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

    print(msg, flush=True)
    send_telegram(msg)
    with open(last_file, "w") as f:
        json.dump(new_last_data, f, indent=2)
    print(f"DONE - {len(updated_list)} UPDATED / {len(found_data)} FOUND!")

except Exception as e:
    print(f"FULL ERROR: {e}", flush=True)
    traceback.print_exc()
    send_telegram(f"❌ KADAPA BOT ERROR!\n📅 {datetime.datetime.now().strftime('%d %b %Y %I:%M %p')}\nError: {str(e)[:400]}")
    print("Error Vachina - Fail Avvatledhu!")

exit(0)
