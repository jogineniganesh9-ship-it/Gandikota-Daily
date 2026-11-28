from playwright.sync_api import sync_playwright
import datetime, requests, os, subprocess
from datetime import timedelta

print("START")
url = f"https://apwrims.ap.gov.in/mis/reservoir/summary/summaryTable?viewType=river&type=totalReservoirs&cType=SENSOR&pType=STATE&hierarchyId=RESERVOIR_MIS&location=AP%23%236f86292b-dd9a-4987-bb8f-c3940263b349&startDate={datetime.date.today().strftime('%Y-%m-%d')}&endDate={datetime.date.today().strftime('%Y-%m-%d')}&scadaLocation=&page="

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(url)
    page.wait_for_timeout(10000)
    box = page.locator("input").nth(1)
    box.click()
    page.keyboard.type("gandikota", delay=100)
    page.wait_for_timeout(5000)
    tables = page.locator("table")
    target = None
    for i in range(tables.count()):
        if "Gandikota" in tables.nth(i).inner_text():
            target = tables.nth(i)
            break
    if target is None:
        print("GANDIKOTA TABLE DORAKALEDHU")
        exit()
    row = target.locator("tr:has-text('Gandikota')").first
    cells = row.locator("td")
    data = [cells.nth(i).inner_text().strip().replace("\n", " ") for i in range(cells.count())]
    print("DATA:", data)
    browser.close()

# Time ni UTC nunchi IST ki marchadam (+5:30)
try:
    raw_time = data[2].strip()
    print("RAW TIME:", raw_time)
    # Format konchem marina handle avvalani 2 formats try chestham
    for fmt in ("%b %d- %Y %I:%M %p", "%b %d, %Y %I:%M %p", "%b %d- %Y %H:%M"):
        try:
            dt = datetime.datetime.strptime(raw_time, fmt)
            break
        except:
            continue
    dt_ist = dt + timedelta(hours=5, minutes=30)
    ist_time = dt_ist.strftime("%b %d- %Y %I:%M %p")
except Exception as e:
    print("TIME PARSE ERROR:", e)
    ist_time = data[2]

# --- KOTHA UPDATE VACHINDHA CHECK CHEYADAM ---
last_file = "last_sent.txt"
last_time = ""
if os.path.exists(last_file):
    with open(last_file, "r") as f:
        last_time = f.read().strip()

print(f"LAST SENT: {last_time}")
print(f"CURRENT: {ist_time}")

if last_time == ist_time:
    print("NO NEW UPDATE - MESSAGE PAMPALEDHU")
    exit()

# Kotha update vachindhi, message pampali
msg = f"""🌊 GANDIKOTA RESERVOIR - DAILY UPDATE
📅 {ist_time}

📏 Level: {data[4]} Feet
💧 Storage: {data[5]}
🏊 Gross Capacity: {data[3]} T.M.C
🌊 Flood Cushion: {data[6]}

⬇️ Inflow: {data[8]} Cusecs
⬆️ Outflow: {data[9]} Cusecs
📍 District: {data[11]} | Basin: {data[10]}"""

print(msg)
token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHAT_ID"]
r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat_id, "text": msg})
print(r.text)

# Kotha time ni save cheyadam + GITHUB LO PUSH CHEYADAM - IDE MAIN FIX
if r.status_code == 200:
    with open(last_file, "w") as f:
        f.write(ist_time)
    print("TELEGRAM PAMPINCHAM + TIME SAVE CHESAM!")

    # GitHub ki file ni push chey - lekpothe repu marchipothundhi
    try:
        subprocess.run(["git", "config", "--global", "user.name", "gandikota-bot"], check=False)
        subprocess.run(["git", "config", "--global", "user.email", "bot@bot.com"], check=False)
        subprocess.run(["git", "add", last_file], check=False)
        subprocess.run(["git", "commit", "-m", f"Update last_sent {ist_time}"], check=False)
        subprocess.run(["git", "push"], check=False)
        print("GITHUB KI PUSH CHESAM!")
    except Exception as e:
        print("GIT PUSH ERROR:", e)
else:
    print("TELEGRAM FAIL - TIME SAVE CHEYALEDHU")
