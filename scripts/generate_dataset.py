"""
scripts/generate_dataset.py
Generates 10,000 synthetic Indian court case FIR records.

Usage:
    python generate_dataset.py
    python generate_dataset.py --output ../data/cases.csv --count 10000
"""

import random
import csv
import json
import argparse
from pathlib import Path
from datetime import datetime, timedelta

# ─────────────────────────────────────────────────────────────
#  TEMPLATES — Edit to enrich the dataset
# ─────────────────────────────────────────────────────────────

TEMPLATES = {
    "Theft": {
        "ipc_sections": [["IPC_379"], ["IPC_380"], ["IPC_379", "IPC_380"], ["IPC_381"]],
        "descriptions": [
            "The complainant reported that {item} worth Rs. {amount} was stolen from {location} by unknown person(s) on {date}.",
            "On {date}, {item} belonging to the complainant was snatched by {perp} near {location}.",
            "The complainant's {item} was taken without consent from {location}. Total value Rs. {amount}.",
            "Accused {perp} was caught stealing {item} from {location} on {date}.",
            "Complainant noticed {item} missing from {location}. Suspected theft occurred between {time_range}.",
        ],
        "items": ["mobile phone", "wallet", "laptop", "bicycle", "gold chain", "cash", "car keys", "purse", "watch", "documents"],
        "locations": ["the market", "a crowded bus", "a restaurant", "the complainant's workplace", "a shopping mall", "a railway station"],
    },
    "Assault": {
        "ipc_sections": [["IPC_323"], ["IPC_324"], ["IPC_323", "IPC_325"], ["IPC_326"]],
        "descriptions": [
            "The complainant was physically assaulted by {perp} on {date} at {location}. Sustained {injury}.",
            "On {date}, {perp} attacked the complainant with {weapon} near {location}, causing {injury}.",
            "A group of persons including {perp} beat the complainant at {location} on {date}.",
            "Complainant was threatened and hit by {perp} resulting in {injury}. Incident occurred on {date}.",
            "Verbal altercation at {location} escalated and the complainant was assaulted. Date: {date}.",
        ],
        "injuries": ["minor bruises", "a fracture", "head injuries", "cuts and abrasions", "internal injuries"],
        "weapons": ["a rod", "fists", "a knife", "a stone", "a stick"],
        "locations": ["outside their residence", "at the complainant's shop", "near the bus stop", "inside a restaurant", "at a public park"],
    },
    "Cybercrime": {
        "ipc_sections": [["IPC_66", "IPC_420"], ["IPC_66C"], ["IPC_66D", "IPC_420"], ["IPC_66", "IPC_66C"]],
        "descriptions": [
            "Complainant received a fake call from {perp} posing as a bank official. OTP was shared and Rs. {amount} debited on {date}.",
            "Unknown person hacked complainant's social media account on {date} and sent fraudulent messages.",
            "Complainant received phishing email with fake {entity} link. Credentials stolen on {date}.",
            "Rs. {amount} transferred from complainant's account via unauthorized UPI transaction on {date}.",
            "Accused used complainant's identity to register a SIM card and carry out online fraud.",
        ],
        "entities": ["bank portal", "government scheme", "e-commerce site", "job offer", "lottery winning"],
        "locations": ["online", "via mobile phone", "through the internet"],
    },
    "Fraud": {
        "ipc_sections": [["IPC_420"], ["IPC_468", "IPC_420"], ["IPC_471", "IPC_420"], ["IPC_420", "IPC_468"]],
        "descriptions": [
            "{perp} cheated the complainant of Rs. {amount} by promising {scheme} on {date}.",
            "Accused presented forged documents to obtain Rs. {amount} from the complainant. Date: {date}.",
            "Complainant paid Rs. {amount} as advance for {scheme} which turned out to be fraudulent.",
            "A fraudulent investment scheme was presented to complainant. Total loss: Rs. {amount}.",
            "Accused impersonated a government official and collected fees of Rs. {amount} illegally.",
        ],
        "schemes": ["a plot of land", "a business partnership", "a government contract", "a job placement", "a fake insurance policy"],
        "locations": ["over the phone", "at the complainant's office", "via WhatsApp", "through a broker"],
    },
    "Burglary": {
        "ipc_sections": [["IPC_457", "IPC_380"], ["IPC_458", "IPC_380"], ["IPC_457", "IPC_459"], ["IPC_460"]],
        "descriptions": [
            "Thieves broke the {entry_point} of the complainant's house at {time} and stole {item} worth Rs. {amount}.",
            "On {date}, accused broke open the lock of {location} and committed theft of {item}.",
            "Complainant returned home on {date} to find the {entry_point} broken and {item} missing.",
            "Burglars entered the complainant's {location} by breaking the {entry_point} on {date}.",
            "Accused trespassed into complainant's house at night through {entry_point} and stole {item}.",
        ],
        "entry_points": ["front door lock", "balcony door", "window grille", "back door", "roof entry"],
        "locations": ["residence", "shop", "warehouse", "godown", "flat"],
    },
}

PERPS = [
    "an unknown accused", "accused Raju", "accused Mohammad", "two unknown persons",
    "a group of 3 persons", "accused Suresh", "an unidentified individual",
]

AMOUNTS = [5000, 10000, 15000, 25000, 50000, 75000, 100000, 150000, 200000]
DATES = [(datetime(2023, 1, 1) + timedelta(days=i)).strftime("%d/%m/%Y") for i in range(0, 700)]
TIMES = ["late night", "early morning", "afternoon", "evening", "midnight"]
TIME_RANGES = ["10 PM to 6 AM", "2 AM to 4 AM", "midnight to dawn"]
PRIORITIES = ["LOW", "MEDIUM", "HIGH"]
PRIORITY_WEIGHTS = [0.3, 0.45, 0.25]


def _fill_template(template: str, crime: str, ctx: dict) -> str:
    t = TEMPLATES[crime]
    replacements = {
        "{perp}":       random.choice(PERPS),
        "{amount}":     str(random.choice(AMOUNTS)),
        "{date}":       random.choice(DATES),
        "{time}":       random.choice(TIMES),
        "{time_range}": random.choice(TIME_RANGES),
        "{item}":       random.choice(t.get("items", ["cash and valuables"])),
        "{location}":   random.choice(t.get("locations", ["the premises"])),
        "{injury}":     random.choice(t.get("injuries", ["minor injuries"])),
        "{weapon}":     random.choice(t.get("weapons", ["a blunt object"])),
        "{scheme}":     random.choice(t.get("schemes", ["a fraudulent scheme"])),
        "{entity}":     random.choice(t.get("entities", ["a portal"])),
        "{entry_point}":random.choice(t.get("entry_points", ["door"])),
    }
    for key, val in replacements.items():
        template = template.replace(key, val)
    return template


def generate_dataset(count: int = 10000) -> list:
    crimes = list(TEMPLATES.keys())
    per_class = count // len(crimes)
    records = []

    for crime in crimes:
        t = TEMPLATES[crime]
        for _ in range(per_class):
            desc_template = random.choice(t["descriptions"])
            description = _fill_template(desc_template, crime, {})
            ipc = random.choice(t["ipc_sections"])
            priority = random.choices(PRIORITIES, weights=PRIORITY_WEIGHTS)[0]

            # Severity: assault/burglary tend higher
            base_sev = {"Theft": 3, "Assault": 7, "Cybercrime": 5, "Fraud": 4, "Burglary": 6}
            severity = min(10, max(1, base_sev[crime] + random.randint(-2, 3)))

            records.append({
                "case_id":     f"CASE_{len(records):05d}",
                "crime_type":  crime,
                "description": description,
                "ipc_sections": "|".join(ipc),
                "priority":    priority,
                "severity":    severity,
                "case_age_days": random.randint(1, 365),
                "human_rights_flag": int(crime == "Assault" and severity >= 8),
            })

    random.shuffle(records)
    return records


def save_dataset(records: list, output_path: str):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Save CSV
    csv_path = path.with_suffix(".csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    # Save JSON (for FAISS case store)
    json_records = []
    for r in records:
        jr = dict(r)
        jr["ipc_sections"] = r["ipc_sections"].split("|")
        json_records.append(jr)

    json_path = path.with_suffix(".json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_records, f, indent=2, ensure_ascii=False)

    print(f"✅ Dataset saved:\n  CSV:  {csv_path}\n  JSON: {json_path}")
    return csv_path, json_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="../data/cases", help="Output file path (without extension)")
    parser.add_argument("--count", type=int, default=10000, help="Number of records to generate")
    args = parser.parse_args()

    print(f"🔄 Generating {args.count} synthetic case records...")
    records = generate_dataset(args.count)

    # Print distribution
    from collections import Counter
    dist = Counter(r["crime_type"] for r in records)
    print("\n📊 Class distribution:")
    for crime, cnt in sorted(dist.items()):
        print(f"   {crime:<15} {cnt} cases")

    save_dataset(records, args.output)
    print(f"\n✅ Done! {len(records)} records generated.")
