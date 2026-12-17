import csv
import json
import os
import random
from datetime import datetime, timedelta

SEED = 42
random.seed(SEED)

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

INSTITUTIONS = ["UBS", "PostFinance", "TopCard"]
SCHEMES = ["VISA", "MASTERCARD"]
CARD_PRODUCTS = ["Standard", "Gold", "Platinum"]
BILLING_CURRENCIES = ["CHF", "EUR", "USD"]
DEVICE_TYPES = ["SMARTPHONE", "TABLET", "WEARABLE"]
OS_BY_DEVICE = {
    "SMARTPHONE": ["iOS", "Android"],
    "TABLET": ["iOS", "Android"],
    "WEARABLE": ["watchOS", "Android"],
}
WSPS_BY_OS = {
    "iOS": ["APPLE_PAY", "CLICK_TO_PAY"],
    "watchOS": ["APPLE_PAY", "GARMIN"],
    "Android": ["GOOGLE_PAY", "SAMSUNG_PAY", "GARMIN", "CLICK_TO_PAY"],
}

FIRST_NAMES = [
    "Lukas", "Noah", "Liam", "Matteo", "Leon", "Anna", "Mia", "Sofia",
    "Elena", "Laura", "Sophie", "Marc", "Pascal", "Fabian", "Julia",
    "Nina", "Claire", "Davide", "Chiara", "Stefan", "Beatrice", "Reto",
]
LAST_NAMES = [
    "Müller", "Meier", "Schmid", "Keller", "Weber", "Huber", "Schneider",
    "Meyer", "Steiner", "Fischer", "Gerber", "Brunner", "Baumann", "Frei",
    "Zimmermann", "Moser", "Graf", "Roth", "Dubois", "Favre", "Bernasconi",
]
CORP_SUFFIXES = ["AG", "GmbH", "SA", "Sàrl", "Holding AG", "Consulting AG"]
CORP_WORDS = ["Alpen", "Helvetia", "Züri", "Rhône", "Ticino", "Nord", "Tech", "Fin"]

SWISS_CITIES = [
    ("8001", "Zürich", "de"), ("8953", "Dietikon", "de"), ("3011", "Bern", "de"),
    ("4001", "Basel", "de"), ("6003", "Luzern", "de"), ("9000", "St. Gallen", "de"),
    ("1201", "Genève", "fr"), ("1003", "Lausanne", "fr"), ("2000", "Neuchâtel", "fr"),
    ("6900", "Lugano", "it"), ("6600", "Locarno", "it"), ("8002", "Zürich", "en"),
]
STREETS = [
    "Bahnhofstrasse", "Hauptstrasse", "Limmatquai", "Seestrasse",
    "Rue du Rhône", "Avenue de la Gare", "Via Nassa", "Marktgasse",
]

MERCHANTS = [
    ("M001", "Migros", "5411", "CH"), ("M002", "Coop", "5411", "CH"),
    ("M003", "SBB CFF FFS", "4112", "CH"), ("M004", "Digitec Galaxus", "5732", "CH"),
    ("M005", "Amazon EU", "5999", "DE"), ("M006", "Uber", "4121", "NL"),
    ("M007", "Apple Services", "5734", "IE"), ("M008", "Netflix", "4899", "NL"),
    ("M009", "Starbucks London", "5814", "GB"), ("M010", "Carrefour Paris", "5411", "FR"),
    ("M011", "Booking.com", "4722", "NL"), ("M012", "Zara Madrid", "5651", "ES"),
]
HIGH_RISK_OR_FOREIGN_COUNTRIES = ["US", "GB", "DE", "FR", "IT", "TH", "BR", "SG", "JP"]

NOW = datetime(2026, 12, 17, 16, 0, 0)


def rand_dt(days_back_start=1000, days_back_end=1):
    delta_days = random.randint(days_back_end, days_back_start)
    delta_secs = random.randint(0, 86399)
    return NOW - timedelta(days=delta_days, seconds=delta_secs)


def fmt_dt(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else None


def mask_pan(scheme):
    prefix = "411111" if scheme == "VISA" else "550000"
    last4 = f"{random.randint(0, 9999):04d}"
    return f"{prefix}******{last4}"


def mask_phone(phone):
    return f"{phone[:5]}******{phone[-2:]}"


def synthetic_phone():
    prefix = random.choice(["+4179", "+4178", "+4176", "+4177"])
    return f"{prefix}{random.randint(1000000, 9999999)}"


customers, cards, devices, wallets = [], [], [], []
tokens, token_events, transactions, notifications = [], [], [], []

# 1. Generate 1,000 customers (some share an underlying person/company across institutions)
for i in range(1, 1001):
    cid = f"CUST-{i:04d}"
    inst = random.choice(INSTITUTIONS)
    ctype = "corporate" if random.random() < 0.15 else "private"
    fn = random.choice(FIRST_NAMES)
    ln = random.choice(LAST_NAMES)
    if ctype == "corporate":
        company = f"{random.choice(CORP_WORDS)}{random.choice(CORP_WORDS)} {random.choice(CORP_SUFFIXES)}"
        email = f"{fn.lower()}.{ln.lower()}@{company.lower().replace(' ', '').replace('à', 'a').replace('ü', 'u')}.example.ch"
    else:
        email = f"{fn.lower()}.{ln.lower()}.{i}@example.ch"

    postal, city, lang = random.choices(
        SWISS_CITIES,
        weights=[18, 5, 12, 10, 6, 5, 12, 10, 4, 8, 4, 6],
        k=1,
    )[0]
    dob_year = random.randint(1955, 2004)
    dob = f"{dob_year}-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
    phone = synthetic_phone()

    customers.append({
        "customer_id": cid,
        "institution": inst,
        "customer_type": ctype,
        "first_name": fn,
        "last_name": ln,
        "date_of_birth": dob,
        "domicile_country": "Switzerland",
        "address_line": f"{random.choice(STREETS)} {random.randint(1, 180)}",
        "postal_code": postal,
        "city": city,
        "language": lang,
        "email": email,
        "phone_number": phone,
    })

# 2. Generate Devices (pool of ~1,200 devices so some are shared across people/institutions)
DEVICE_POOL_SIZE = 1200
for d in range(1, DEVICE_POOL_SIZE + 1):
    dtype = random.choices(DEVICE_TYPES, weights=[70, 15, 15], k=1)[0]
    os_name = random.choice(OS_BY_DEVICE[dtype])
    is_null_name = random.random() < 0.05  # ~5% null device_name
    dname = None if is_null_name else f"{os_name} {dtype.title()} #{d:04d}"
    devices.append({
        "device_id": f"DEV-{d:04d}",
        "device_name": dname,
        "device_type": dtype,
        "os": os_name,
        "institution_visibility": [],  # populated from linked tokens
    })

device_map = {d["device_id"]: d for d in devices}
device_wallets = {}

# Counters
card_seq = wallet_seq = token_seq = event_seq = tx_seq = notif_seq = 1


def add_event(token_id, etype, ts, channel, reason, triggered_by, cust_id, send_notif=True):
    global event_seq, notif_seq
    eid = f"EVT-{event_seq:06d}"
    event_seq += 1
    token_events.append({
        "token_event_id": eid,
        "token_id": token_id,
        "event_type": etype,
        "event_timestamp": fmt_dt(ts),
        "event_channel": channel,
        "event_reason": reason,
        "triggered_by": triggered_by,
    })
    if send_notif:
        nid = f"NTF-{notif_seq:06d}"
        notif_seq += 1
        notif_ch = random.choice(["SMS", "EMAIL", "PUSH"])
        template_map = {
            "ACTIVATED": "TOKEN_ACTIVATED",
            "SUSPENDED": "TOKEN_SUSPENDED",
            "CARD_BLOCKED": "CARD_BLOCKED",
            "CARD_UNBLOCKED": "CARD_UNBLOCKED",
            "REACTIVATED": "TOKEN_REACTIVATED",
        }
        notifications.append({
            "notification_id": nid,
            "token_event_id": eid,
            "customer_id": cust_id,
            "channel": notif_ch,
            "sent_timestamp": fmt_dt(ts + timedelta(seconds=random.randint(5, 120))),
            "status": random.choices(["DELIVERED", "SENT", "FAILED"], weights=[85, 12, 3], k=1)[0],
            "template_type": template_map.get(etype, f"TOKEN_{etype}"),
        })


# 3. Generate Cards, Wallets, Tokens, Events, Transactions, Notifications
for cust in customers:
    cid = cust["customer_id"]
    primary_inst = cust["institution"]
    num_cards = random.choices([1, 2, 3, 4], weights=[40, 35, 18, 7], k=1)[0]

    for c_idx in range(num_cards):
        card_id = f"CRD-{card_seq:04d}"
        card_seq += 1
        # Allow a customer to hold a card at another institution occasionally
        card_inst = primary_inst if c_idx == 0 or random.random() < 0.85 else random.choice(INSTITUTIONS)
        scheme = random.choice(SCHEMES)
        issue_dt = rand_dt(1100, 120)
        exp_dt = issue_dt + timedelta(days=365 * 4)

        status_roll = random.random()
        if status_roll < 0.82:
            c_status = "ACTIVE"
        elif status_roll < 0.94:
            c_status = "BLOCKED"
        else:
            c_status = "CLOSED"
        c_status_since = rand_dt(90, 1) if c_status != "ACTIVE" else issue_dt

        cards.append({
            "card_id": card_id,
            "customer_id": cid,
            "institution": card_inst,
            "scheme": scheme,
            "masked_pan": mask_pan(scheme),
            "card_status": c_status,
            "card_status_since": fmt_dt(c_status_since),
            "card_product": random.choices(CARD_PRODUCTS, weights=[55, 30, 15], k=1)[0],
            "issue_date": issue_dt.strftime("%Y-%m-%d"),
            "expiry_date": exp_dt.strftime("%Y-%m-%d"),
            "billing_currency": random.choices(BILLING_CURRENCIES, weights=[80, 15, 5], k=1)[0],
        })

        # Create 1–4 tokens per card
        num_tokens = random.randint(1, 4)
        for t_idx in range(num_tokens):
            tok_id = f"TOK-{token_seq:05d}"
            token_seq += 1
            is_merchant_tok = random.random() < 0.30
            token_type = "MERCHANT_CARD_ON_FILE" if is_merchant_tok else "DEVICE"

            if is_merchant_tok:
                dev = None
                wallet_id = None
                wsp = None
                m_id, m_name, _, _ = random.choice(MERCHANTS)
                if random.random() < 0.10:
                    m_name = "UNKNOWN"
            else:
                dev = random.choice(devices)  # enables shared devices across people/institutions
                if card_inst not in dev["institution_visibility"]:
                    dev["institution_visibility"].append(card_inst)

                w_key = (dev["device_id"], random.choice(WSPS_BY_OS[dev["os"]]))
                if w_key not in device_wallets:
                    wid = f"WAL-{wallet_seq:05d}"
                    wallet_seq += 1
                    device_wallets[w_key] = wid
                    wallets.append({
                        "wallet_id": wid,
                        "device_id": dev["device_id"],
                        "wallet_service_provider": w_key[1],
                        "wallet_status": random.choices(["ACTIVE", "SUSPENDED"], weights=[92, 8], k=1)[0],
                        "created_at": fmt_dt(rand_dt(800, 150)),
                    })
                wallet_id = device_wallets[w_key]
                wsp = w_key[1]
                m_id, m_name = None, None

            # Activation path logic
            act_type = random.choices(["GREEN_PATH", "YELLOW_PATH", "RED_PATH"], weights=[60, 28, 12], k=1)[0]
            created_ts = rand_dt(700, 100)
            apple_path = None

            if act_type == "GREEN_PATH":
                act_method = "IN_APP"
                act_date = created_ts + timedelta(minutes=2)
                tok_status = "ACTIVE"
                if wsp == "APPLE_PAY":
                    apple_path = random.choice(["GREEN_PATH_APP", "GREEN_PATH_FORCED_BY_APPLE"])
            elif act_type == "YELLOW_PATH":
                act_method = random.choice(["SMS_OTP", "CALL_CENTER"])
                act_date = created_ts + timedelta(minutes=random.randint(3, 45))
                tok_status = random.choices(["ACTIVE", "SUSPENDED", "DELETED"], weights=[75, 15, 10], k=1)[0]
                if wsp == "APPLE_PAY":
                    apple_path = "YELLOW_PATH"
            else:  # RED_PATH
                act_method = "TOKEN_FOR_TOKEN"
                act_date = None
                tok_status = random.choice(["DECLINED", "DELETED"])
                if wsp == "APPLE_PAY":
                    apple_path = "RED_PATH"

            act_channel = (
                "APPLE_PATH" if wsp == "APPLE_PAY"
                else "GOOGLE_PATH" if wsp == "GOOGLE_PAY"
                else "SMS" if act_method == "SMS_OTP"
                else "CONTACT_CENTER_CALL" if act_method == "CALL_CENTER"
                else "IN_APP"
            )
            act_country = "CH" if random.random() < 0.85 else random.choice(HIGH_RISK_OR_FOREIGN_COUNTRIES)

            # Card status context
            if c_status == "ACTIVE":
                card_ctx = "CARD_ACTIVE"
            elif c_status == "BLOCKED":
                card_ctx = "CARD_BLOCKED_CAN_BE_UNBLOCKED"
                if tok_status == "ACTIVE":
                    tok_status = "LINKED_TO_BLOCKED_CARD"
            else:
                card_ctx = "CARD_PERMANENTLY_BLOCKED"
                tok_status = "DELETED"

            # Events: CREATED -> ACTIVATED / DECLINED
            add_event(tok_id, "CREATED", created_ts, "SYSTEM", "PROVISIONING", "CUSTOMER", cid, send_notif=False)
            if act_type == "RED_PATH":
                add_event(tok_id, "DECLINED", created_ts + timedelta(minutes=1), "SYSTEM", "FRAUD_SUSPECTED", "SYSTEM", cid)
            else:
                add_event(tok_id, "ACTIVATED", act_date, act_channel, "PROVISIONING_COMPLETE", "SYSTEM", cid)

                # Panic button scenario (device tokens only!)
                if token_type == "DEVICE" and random.random() < 0.05:
                    pb_ts = act_date + timedelta(days=random.randint(10, 120))
                    add_event(tok_id, "SUSPENDED", pb_ts, "CUSTOMER_APP", "PANIC_BUTTON", "CUSTOMER", cid)
                    tok_status = "SUSPENDED"
                # Customer support lifecycle: CARD_BLOCKED -> TOKEN_SUSPENDED -> CARD_UNBLOCKED -> TOKEN_REACTIVATED
                elif c_status == "ACTIVE" and random.random() < 0.06:
                    t1 = act_date + timedelta(days=15)
                    add_event(tok_id, "CARD_BLOCKED", t1, "CONTACT_CENTER", "FRAUD_SUSPECTED", "BANK", cid)
                    add_event(tok_id, "SUSPENDED", t1 + timedelta(minutes=2), "SYSTEM", "CARD_BLOCKED", "SYSTEM", cid)
                    add_event(tok_id, "CARD_UNBLOCKED", t1 + timedelta(days=3), "CONTACT_CENTER", "CUSTOMER_REQUEST", "BANK", cid)
                    add_event(tok_id, "REACTIVATED", t1 + timedelta(days=3, minutes=5), "SYSTEM", "CARD_UNBLOCKED", "SYSTEM", cid)

            tokens.append({
                "token_id": tok_id,
                "card_id": card_id,
                "wallet_id": wallet_id,
                "device_id": dev["device_id"] if dev else None,
                "token_type": token_type,
                "token_status": tok_status,
                "activation_date": fmt_dt(act_date),
                "activation_method": act_method,
                "activation_channel": act_channel,
                "activation_type": act_type,
                "apple_activation_path": apple_path,
                "sms_destination_mobile_number": mask_phone(cust["phone_number"]),
                "activation_location_country": act_country,
                "linked_merchant_id": m_id,
                "linked_merchant_name": m_name,
                "linked_wallet_services": [wsp] if wsp else [],
                "card_status_context": card_ctx,
                "institution_visibility": card_inst,
            })

            # Transactions for activated tokens
            if act_type != "RED_PATH":
                for _ in range(random.randint(1, 5)):
                    m_id_tx, m_name_tx, mcc, m_cc = random.choice(MERCHANTS)
                    tx_ts = act_date + timedelta(days=random.randint(1, 300))
                    if tx_ts > NOW:
                        tx_ts = NOW - timedelta(hours=random.randint(1, 48))
                    transactions.append({
                        "transaction_id": f"TX-{tx_seq:07d}",
                        "token_id": tok_id,
                        "card_id": card_id,
                        "customer_id": cid,
                        "institution": card_inst,
                        "transaction_timestamp": fmt_dt(tx_ts),
                        "amount": round(random.uniform(4.50, 1250.00), 2),
                        "currency": "CHF" if m_cc == "CH" else random.choice(["EUR", "USD", "GBP"]),
                        "merchant_id": m_id_tx,
                        "merchant_name": m_name_tx,
                        "merchant_category_code": mcc,
                        "merchant_country": m_cc,
                        "authorization_status": random.choices(["APPROVED", "DECLINED"], weights=[94, 6], k=1)[0],
                        "channel": "ECOMMERCE" if is_merchant_tok else random.choice(["POS", "CONTACTLESS", "IN_APP"]),
                    })
                    tx_seq += 1


def write_table(name, rows):
    # JSON
    with open(os.path.join(OUTPUT_DIR, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)
    # CSV
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with open(os.path.join(OUTPUT_DIR, f"{name}.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            row_copy = {
                k: json.dumps(v) if isinstance(v, list) else v
                for k, v in r.items()
            }
            writer.writerow(row_copy)


tables = {
    "customers": customers,
    "cards": cards,
    "devices": devices,
    "wallets": wallets,
    "tokens": tokens,
    "token_events": token_events,
    "transactions": transactions,
    "notifications": notifications,
}

for tbl_name, tbl_rows in tables.items():
    write_table(tbl_name, tbl_rows)
    print(f"Wrote {tbl_name}: {len(tbl_rows)} rows (JSON + CSV)")
