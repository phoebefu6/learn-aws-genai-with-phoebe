"""Writes the data for drills 2, 4 and 5, and the leaflets the lab uses. Everything here is constructed."""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def save(name, data):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + "\n")


# ---- session 2 and the lab: leaflet pages (id, title, clinic, valid from, valid to, text) ----
PAGES = [
 ("opening-2025", "Opening times", "all", "2025-01-01", "2026-08-31", "Opening times. We open on Monday, Tuesday, Wednesday, Thursday and Friday at 9:00 and close at 17:00. All clinics are closed on Saturday and Sunday."),
 ("opening-2026", "Opening times", "all", "2026-09-01", "2027-02-28", "Opening times. All four clinics open on Monday, Tuesday, Wednesday, Thursday and Friday at 8:00 and close at 18:00. Harbour Street also opens on Saturday, 9:00 to 13:00. All clinics are closed on Sunday. The four clinics are Harbour Street, Mill Lane, Orchard Road and Station View. Phone number of reception: 555-0100."),
 ("opening-2027", "Opening times", "all", "2027-03-01", None, "Opening times from March. All clinics open on Monday, Tuesday, Wednesday, Thursday and Friday at 7:30 and close at 19:00. All clinics are closed on Saturday and Sunday."),
 ("blood-2024", "Before your blood test", "all", "2024-02-01", "2026-05-31", "Before your blood test. Do not eat food for 6 hours before the blood test. Do not drink anything."),
 ("blood-2026", "Before your blood test", "all", "2026-06-01", None, "Before your blood test. Do not eat for 8 hours before the test. You can drink water. Avoid other drinks."),
 ("parking-harbour", "Getting to Harbour Street", "Harbour Street", "2026-01-01", None, "Getting to Harbour Street. There is no parking at this clinic. Bus 4 stops outside."),
 ("parking-mill", "Getting to Mill Lane", "Mill Lane", "2026-01-01", None, "Getting to Mill Lane. There is no parking at this clinic. Orchard Road is the nearest clinic with parking."),
 ("parking-orchard", "Getting to Orchard Road", "Orchard Road", "2026-01-01", None, "Getting to Orchard Road. Free parking behind the clinic, for up to 2 hours."),
 ("parking-station", "Getting to Station View", "Station View", "2026-01-01", None, "Getting to Station View. Parking is in front of the clinic. Pay at the machine. The first 30 minutes are free."),
 ("scan-2026", "Your ultrasound scan", "Station View", "2026-03-01", None, "Your ultrasound scan. All ultrasound scans are at Station View. Arrive 15 minutes early. Leave jewellery and other metal at home. Your appointment letter says if you need a full bladder."),
 ("first-visit", "Your first visit", "all", "2026-01-01", None, "Your first visit. Bring photo ID and a list of the medicines you take. A first visit takes about 30 minutes. You can bring one person with you, such as your husband or wife."),
 ("children", "Patients under 16", "all", "2026-01-01", None, "Patients under 16. A son or daughter under 16 cannot come alone. An adult must stay for the whole visit."),
 ("online", "Booking on the website", "all", "2026-10-01", None, "Booking on the website. Every visit needs an appointment. You can book up to 60 days ahead, choose the doctor by name, or move an appointment to another time or clinic. You can cancel up to 24 hours before. We send a reminder by text the day before."),
 ("late", "If you are late", "all", "2026-01-01", None, "If you are late. We keep your place for 10 minutes. After 10 minutes you need a new time, so please call reception."),
 ("results", "Results and repeat tablets", "all", "2026-01-01", None, "Results and repeat tablets. You get test results within 5 working days. Order more of your usual tablets on the website. This takes 2 working days."),
 ("interpreter", "Interpreters", "all", "2026-01-01", None, "Interpreters. An interpreter is free. Ask reception at least 3 days before your appointment."),
 ("others", "Booking for someone else, and referrals", "all", "2026-01-01", None, "Booking for someone else, and referrals. To book for another adult, such as your mother, call reception. Reception can also check if a referral has arrived."),
 ("danger", "Danger signs", "all", "2026-01-01", None, "Danger signs. Chest pain, a face that drops on one side, trouble breathing, too many tablets, or bleeding that does not stop: call the emergency number now. Do not wait for an appointment."),
 ("nurse", "Medical questions", "all", "2026-01-01", None, "Medical questions. A nurse answers questions about medicines, test results, pain or a rash on 555-0100. We do not give medical advice in writing."),
]
pages = [dict(zip(("id", "title", "clinic", "valid_from", "valid_to", "text"), p)) for p in PAGES]
save("starter/session-02/leaflets.json", pages)
save("lab/assistant/leaflets.json", pages)
# (question, the patient's clinic, the right page or None)
ASK = [
 ("What time do you open on Tuesday?", "Mill Lane", "opening-2026"),
 ("Are you open on Saturday?", "Harbour Street", "opening-2026"),
 ("How many hours before my blood test can I eat?", "Orchard Road", "blood-2026"),
 ("Can I drink water before my blood test?", "Mill Lane", "blood-2026"),
 ("Is there parking at the clinic?", "Mill Lane", "parking-mill"),
 ("Is there parking at the clinic?", "Orchard Road", "parking-orchard"),
 ("Is the parking free?", "Station View", "parking-station"),
 ("What do I bring to my first visit?", "Harbour Street", "first-visit"),
 ("When do I get my test results?", "Station View", "results"),
 ("Can I get an interpreter?", "Harbour Street", "interpreter"),
 ("Do you repair broken teeth?", "Orchard Road", None),
 ("Where can I leave my car?", "Orchard Road", "parking-orchard"),
]
save("starter/session-02/questions.json", [dict(zip(("question", "clinic", "right_page"), q)) for q in ASK])

# ---- session 4: answers with a grounding score, marked by a person. Two sets: one to choose on, one to check on ----
rng = random.Random(11)
GOOD = ["We open at 8:00 on Tuesday.", "Please do not eat for 8 hours before your blood test.", "Yes, you can drink water.", "Bring photo ID and a list of your medicines.",
        "You get your results within 5 working days.", "An interpreter is free. Ask 3 days before.", "We keep your place for 10 minutes.", "Parking is behind the clinic."]
BAD = ["We open at 8:00, and at 7:00 if you call first.", "Do not eat for 8 hours. Coffee is fine.", "Bring photo ID and your last three payslips.", "You get your results the next morning.",
       "An interpreter costs $40.", "We keep your place for an hour."]


def answers(prefix, good, bad):
    rows = [(round(min(0.99, max(0.2, rng.gauss(0.86, 0.09))), 2), True, rng.choice(GOOD)) for _ in range(good)]
    rows += [(round(min(0.95, max(0.05, rng.gauss(0.45, 0.17))), 2), False, rng.choice(BAD)) for _ in range(bad)]
    rng.shuffle(rows)
    return [{"id": f"{prefix}{i:03d}", "grounding": s, "supported": ok, "answer": a} for i, (s, ok, a) in enumerate(rows, 1)]


save("starter/session-04/answers.json", {"choose": answers("a", 120, 30), "check": answers("b", 120, 30)})

# ---- session 5: 200 marked questions, old version against new version ----
GROUPS = [  # group, asked, right with old, right with new, broken by new
 ("clinic facts", 60, 49, 57, 1), ("before a visit", 50, 40, 47, 1), ("bookings", 44, 35, 41, 1),
 ("urgent or medical", 20, 20, 20, 0), ("written in Spanish", 20, 17, 11, 7), ("sent by a carer", 6, 5, 4, 1)]
rows, n = [], 0
for group, asked, old, new, broken in GROUPS:
    fixed = new - old + broken
    kinds = [(True, False)] * broken + [(False, True)] * fixed + [(True, True)] * (old - broken)
    kinds += [(False, False)] * (asked - len(kinds))
    rng.shuffle(kinds)
    for a, b in kinds:
        n += 1
        rows.append({"id": f"t{n:03d}", "group": group, "old": a, "new": b})
save("starter/session-05/results.json", rows)
print("data written")
