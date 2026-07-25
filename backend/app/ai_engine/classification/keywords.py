"""Keyword rules for rule-based document classification. Matching is case-insensitive substring search."""

DOCUMENT_KEYWORDS: dict[str, list[str]] = {
    "Aadhaar": [
      "aadhaar", "aadhar", "aadhaae", "uidai", "uid number",
      "unique identification", "my aadhaar", "government of india",
      "proof of identity", "proof of identiry", "proof of identiery",
      "enrollment no", "enrolment no", "vid",
      "dob :", "/ dob", "/ male", "/ female", "/ fem", "fem.",
    ],
    "PAN": [
        "income tax department", "permanent account number", "pan card",
        "पैन", "govt. of india",
        "govt of india",
        "father's name",
    ],
    "Passport": [
        "passport", "republic of india passport", "type p", "passport no",
    ],
    "Driving_License": [
      "driving licence", "driving license", "dl no", "dl number",
      "transport", "motor vehicles", "licensing authority",
      "blood group", "organ donor",
      "son of", "daughter of", "son/daughter",
      "doi", "see rule 16", "reg/fc",
    ],
    "Telecom_Bill": [
      "jio number", "jiofiber", "jio fiber", "airtel", "vodafone", "vi ",
      "bsnl", "statement no", "account payable statement",
      "connectivity services", "plan validity", "plan name",
      "broadband", "data usage", "recharge", "postpaid", "prepaid",
      "sim card", "mobile bill", "internet bill","broadband bill", "data plan", "wifi bill",
    ],
    "Bank_Statement": [
        "statement of account", "account statement", "ifsc", "bank statement",
        "credit card statement", "previous balance", "minimum amount due",
        "total amount due", "indusind", "state bank of india", "hdfc bank", "icici bank",
        "current outstanding", "linked cards",
        "axis bank", "kotak mahindra", "canara bank", "indian bank", "union bank",
        "karur vysya", "opening balance", "closing balance",
        "बैंक", "बँक", "வங்கி", "బ్యాంక్", "ಬ್ಯಾಂಕ್", "બેંક", "ব্যাংক",
    ],
    "Electricity_Bill": [
        "electricity bill", "electricity bile", "tneb", "discom", "kwh", "electricity board",
        "tangedco", "power consumption", "bill of supply", "mahavitaran", "msedcl","msedcl","consumer portal",
        "bescom", "kseb", "uppcl", "pspcl", "wbsedcl", "tssspdcl", "apspdcl","KSEB",
        "tgspdcl", "lt-electricity", "bill-cum notice", "tnpdcl", "dgvcl","CESC",
        "dhbvn", "cesc","tsspdcl", "bill cum notice", "electricity bile",
        "bijli vitran nigam", "vidyut vitran nigam", "bijli bill","ccc monthly bill", "rajarhat",
        "your electricity", "curr month demand", "arrears amount","electricity",
        "torrent power", "adani electricity", "bses", "tata power","ELECTRICITY",
        "consumer no", "meter no", "sanctioned load", "units consumed","BEST","Brihan Mumbai Electricity",
        "energy charges", "meter reading","பாரத் பில் கட்டண முறை",
        "மின் கட்டணம் எண்","மின் இணைப்பு எண்","ரசீது","கட்டணம்",
        "கட்டண முறை","தொகை","நுகர்வோர்","மின் நுகர்வோர்","பாரத் பில் பேமெண்ட் சிஸ்டம்",
        "वीज", "देयक", "बिजली बिल", "வீட்டுமின்", "மின் கட்டணம்", "విద్యుత్ బిల్లు",
        "ವಿದ್ಯುತ್ ಬಿಲ್", "वीज बिल", "વીજ બિલ", "বিদ্যুৎ বিল","mahavitaran","महावितरण","वीज पुरवठा","वीज पुरवठा देयक",
        "बिल","ग्राहक","युनिट","देय दिनांक",
    ],
    "Water_Bill": [
        "water bill", "water board", "water supply", "water tax",
        "water price", "sewer", "public health engineering",
        "sewer charges", "drainage charges", "holding number",
        "पानी बिल", "पाणी बिल", "தண்ணீர் கட்டணம்", "నీటి బిల్లు",
        "ನೀರಿನ ಬಿಲ್", "પાણી બિલ", "জল বিল",
    ],
    "Gas_Bill": [
        "gas bill", "lpg", "indane", "hp gas", "bharat gas", "bharatgas", "piped natural gas",
        "indian oil", "refill order", "lpg cylinder", "cylinder", "subsidy",
        "booking no", "domestic gas", "gas agency","BHARATGAS SERVICE","Bharatgas",
        "गैस", "सिलेंडर", "எரிவாயு", "గ్యాస్", "ಅನಿಲ", "गॅस", "ગેસ", "గ్యాస",
    ],
    "Vehicle_RC": [
        "reg.date", "chassis.no", "engine.no",
        "reg no", "reg/fc upto", "mfgdate",
        "ownername", "rc book", "vehicle registration",
    ],
    "Udyam_Certificate": [
        "udyam registration", "udyam certificate", "name of enterprise",
        "msme", "ministry of micro", "classification year",
    ],
    "Voter_ID": [
        "election commission of india", "elector photo identity card",
        "elector photo", "identity card", "epic", "voter id", "electoral roll",
        "election commission", "electors photo",
    ],
    "Attendance_Report": [
        "punch report", "mis punch", "paycode", "in punch", "shift date",
        "attendance report", "employee attendance",
    ],
    "Salary_Slip": [
        "salary slip", "payslip", "pay slip", "gross salary", "net pay",
        "by salary", "salary credited", "salary of rs", "earnings statement",
        "वेतन पर्ची", "சம்பள சீட்டு", "జీత స్లిప్", "ವೇತన ಚೀಟಿ",
    ],
    "Fee_Receipt": [
        "fee receipt", "tuition fee", "school fee", "college fee",
        "admission fee", "examination fee", "hostel fee",
        "fees paid", "fee paid", "fee payment",
        "term fee", "annual fee", "semester fee",
        "student name", "roll no", "institution",
        "school receipt", "college receipt",
    ],
    "Government_Challan": [
        "challan", "treasury challan", "court fee", "court fees",
        "stamp duty", "e-challan", "grn no",
        "neft challan", "government receipt",
        "ministry of", "department of",
        "pay and accounts", "public account",
        "national payment", "npci", "bharat kosh",
        "चालान",
    ],
    "Professional_Invoice": [
        "consultation fee", "professional fee", "consulting fee",
        "doctor fee", "medical consultation", "advocate",
        "legal fees", "lawyer fee", "chartered accountant",
        "ca firm", "audit fee", "retainer fee",
        "professional services", "consultancy charges",
        "doctor receipt", "hospital consultation",
    ],
    "Hotel_Bill": [
        "hotel bill", "hotel invoice", "room charges", "room tariff",
        "check in", "check out", "checkout", "checkin",
        "accommodation", "lodging", "room rent",
        "guest name", "room no", "folio no",
        "hotel receipt", "resort", "lodge",
        "restaurant bill", "food charges", "dining",
    ],
    "Insurance": [
        "insurance policy", "policy no", "policy number",
        "premium", "sum insured", "insured amount",
        "life insurance", "health insurance", "motor insurance",
        "vehicle insurance", "term insurance", "lic",
        "icici prudential", "hdfc life", "bajaj allianz",
        "new india assurance", "united india", "star health",
        "claim no", "nominee", "maturity date",
        "renewal premium", "policy holder",
        "बीमा", "विमा", "காப்பீடு",
    ],
    "Medical_Report": [
        "blood report", "lab report", "test report",
        "haemoglobin", "hemoglobin", "blood glucose",
        "cholesterol", "creatinine", "platelet",
        "pathology", "diagnostic", "clinical laboratory",
        "patient name", "sample id", "specimen",
        "radiology", "x-ray", "mri", "ct scan",
        "ultrasound", "ecg", "echo",
        "thyroid", "hba1c", "urine report",
    ],
    "Prescription": [
        "prescription", "rx", "drug", "tablet", "capsule",
        "syrup", "ointment", "injection",
        "doctor name", "dr.", "mbbs",
        "diagnosis", "advised", "dosage",
        "morning", "afternoon", "night", "twice daily",
        "before food", "after food",
    ],
    "Train_Ticket": [
        "indian railways", "irctc", "pnr", "pnr no",
        "train no", "train name", "coach no",
        "berth", "seat no", "departure", "arrival",
        "from station", "to station", "journey date",
        "reservation", "waiting list", "rac",
        "superfast", "express", "rajdhani", "shatabdi",
    ],
    "Flight_Ticket": [
        "boarding pass", "flight no", "flight number",
        "airline", "indigo", "air india", "spicejet",
        "vistara", "akasa", "go first",
        "departure gate", "baggage allowance",
        "booking reference", "e-ticket",
        "passenger name", "terminal",
    ],
    "Bus_Ticket": [
        "bus ticket", "bus pass", "ksrtc", "msrtc", "apsrtc",
        "tsrtc", "gsrtc", "upsrtc", "rsrtc",
        "redbus", "abhibus", "ticket no",
        "boarding point", "dropping point",
        "seat number", "travels", "bus service",
    ],
    "Rent_Agreement": [
        "rent agreement", "rental agreement", "lease agreement",
        "lease deed", "tenancy agreement","rental",
        "landlord", "tenant", "lessor", "lessee",
        "monthly rent", "security deposit",
        "lock in period", "notice period",
    ],
    "Property_Document": [
        "sale deed", "sale agreement", "gift deed",
        "property tax", "khata", "patta",
        "sub registrar", "registrar office",
        "market value", "guidance value",
        "encumbrance certificate",
        "mutation", "revenue department",
        "municipal corporation",
    ],
    "ITR": [
        "income tax return", "itr",
        "acknowledgement number",
        "assessment year", "ay 20",
        "gross total income", "total income",
        "tax payable",
        "form 16", "form 26as",
        "efiling", "intimation under section 143",
    ],
    "Cheque": [
        "cheque", "a/c payee",
        "bank cheque", "cheque no", "cheque number",
        "drawn on", "bearer",
        "micr",
    ],
    "Recharge_Receipt": [
        "recharge", "mobile recharge", "talktime",
        "data pack", "validity", "operator",
        "jio recharge", "airtel recharge", "vi recharge",
        "bsnl recharge", "top up", "balance added",
        "prepaid recharge",
    ],
    "Shopping_Bill": [
        "cash memo", "retail invoice",
        "net payable", "total payable",
        "sgst",
        "amazon", "flipkart", "myntra", "meesho",
        "swiggy instamart", "zepto", "blinkit",
        "bigbasket",
    ],
    "Food_Bill": [
        "swiggy", "zomato",
        "delivery charges", "food order", "items ordered",
        "delivery fee",
        "dominos", "pizza hut", "mcdonalds",
        "kfc", "burger king",
    ],
    "Tax_Document": [
        "income tax return", "itr", "form 16", "tax deducted", "assessment year",
    ],
    "Invoice": [
        "invoice number", "bill to", "tax invoice", "billed by", "billed to",
        "invoice no", "invoice date", "place of supply", "country of supply",
        "gst invoice",
    ],
    "Supermarket_Bill": [
        "dmart", "avenue supermarts", "supermarket", "big bazaar",
        "reliance fresh", "reliance smart", "more supermarket",
        "spencers", "star bazaar", "hypermarket",
        "grocery", "cash memo",
    ],
    "Certificate": [
        "this is to certify", "certificate", "certified that", "authorized signature",
        "company seal", "work experience", "experience certificate",
        "skilled work", "certificate of completion",
        "e-stamp", "e stamp", "non judicial", "stamp certificate",
        "in-ka", "in-mh", "in-ap", "in-ts", "in-tn",
        "certificate issued date", "certificate no",
    ],
    "Receipt": [
        "receipt", "payment received", "amount paid", "cash receipt",
        "mode of transfer", "upi", "transaction date", "phonepe business",
        "sale tc", "appl label", "bharat bill payment", "bbps", "transaction id", "txn id",
        "payment successful", "paid successfully",
        "रसीद", "पावती", "ரசீது", "రసీదు", "ರಶೀದಿ", "રસીદ", "রসিদ",
    ],
    "KYC_Document": [
        "kyc form", "kyc document", "customer due diligence",
        "customer onboarding form", "kyc verification",
    ],
    "GST_Document": [
        "gst registration", "gst certificate", "gstr-", "gst portal",
        "gst return filing", "goods and services tax registration",
    ],
    "Form16": [
        "form 16", "tds certificate", "tax deducted at source certificate",
        "employer tan", "deductor",
    ],
    "Form26AS": [
        "form 26as", "tax credit statement", "annual tax statement",
    ],
    "PF_Document": [
        "provident fund", "epfo", "uan", "universal account number",
        "employee provident fund", "pf balance", "pf statement",
    ],
    "ESI_Document": [
        "employee state insurance", "esic", "esi card",
    ],
    "Loan_Document": [
        "loan account", "loan agreement", "equated monthly installment",
        "principal outstanding", "loan sanction", "loan sanction letter",
        "emi",
    ],
    "Home_Loan": [
        "housing loan", "home loan", "property loan", "loan disbursement",
    ],
    "Vehicle_Loan": [
        "vehicle loan", "car loan", "two wheeler loan",
    ],
    "Loan_Statement": [
        "loan statement", "amortization schedule", "emi schedule",
    ],
    "Mutual_Fund": [
        "mutual fund", "folio number", "systematic investment plan",
        "asset management company", "nav as on",
    ],
    "Demat_Account": [
        "demat account", "dp id", "client id", "holding statement",
        "nsdl", "cdsl",
    ],
    "Share_Statement": [
        "stock holding statement", "equity shares held", "portfolio statement",
        "trading account statement",
    ],
    "Post_Office": [
        "india post", "post office savings", "postal life insurance",
    ],
    "Pension_Document": [
        "pension payment order", "ppo number", "pension order",
    ],
    "NPS_Document": [
        "national pension system", "pran number",
    ],
    "Scholarship": [
        "scholarship sanction", "student scholarship", "scholarship amount",
    ],
    "Education_Certificate": [
        "marksheet", "mark sheet", "provisional certificate",
        "degree certificate", "transfer certificate", "bonafide certificate",
        "statement of marks",
    ],
    "Birth_Certificate": [
        "birth certificate", "certificate of birth",
    ],
    "Death_Certificate": [
        "death certificate", "certificate of death", "date of death",
    ],
    "Marriage_Certificate": [
        "marriage certificate", "registration of marriage",
        "certificate of marriage",
    ],
    "Caste_Certificate": [
        "caste certificate", "community certificate", "scheduled caste certificate",
    ],
    "Income_Certificate": [
        "income certificate", "annual income certificate",
    ],
    "Domicile_Certificate": [
        "domicile certificate", "residence certificate",
    ],
    "Police_Document": [
        "first information report", "police station", "crime number",
        "complaint number registered",
    ],
    "Court_Document": [
        "court order", "high court", "district court", "judgment",
        "civil petition", "writ petition",
    ],
    "Legal_Notice": [
        "legal notice", "advocate notice", "notice issued by",
    ],
    "NOC": [
        "no objection certificate",
    ],
    "Employment_Document": [
        "offer letter", "appointment letter", "joining letter",
        "experience letter", "relieving letter",
    ],
    "Bonus_Document": [
        "bonus payment advice", "performance bonus payout",
    ],
    "Business_Registration": [
        "trade license", "shop act registration", "business registration certificate",
    ],
    "FSSAI": [
        "fssai license", "fssai registration", "food license number",
    ],
    "Pollution_Certificate": [
        "pollution under control", "puc certificate",
    ],
    "Fastag": [
        "fastag", "toll transaction history", "tag id",
    ],
    "Metro_Ticket": [
        "metro rail ticket", "metro card recharge",
    ],
    "Toll_Receipt": [
        "toll plaza receipt", "toll receipt",
    ],
    "Courier_Receipt": [
        "tracking number", "awb number", "consignment note",
        "courier service receipt", "shipment tracking",
    ],
    "Donation_Receipt": [
        "donation receipt", "charitable trust donation", "80g certificate",
    ],
    "Temple_Receipt": [
        "hundi receipt", "darshan ticket", "temple donation receipt",
    ],
    "Utility_Application": [
        "new connection application", "consumer application form",
        "service connection application",
    ],
    "Service_Receipt": [
        "repair invoice", "service center receipt", "imei",
        "job sheet", "job sequence", "warranty card", "guarantee card",
        "service warranty",
    ],
}

BANK_PATTERNS = {
    "SBI":      ["state bank of india", "sbin0"],
    "Canara":   ["canara bank", "cnrb0"],
    "KVB":      ["karur vysya", "kvbl0"],
    "HDFC":     ["hdfc bank", "hdfc0"],
    "ICICI":    ["icici bank", "icic0"],
    "Axis":     ["axis bank", "utib0"],
    "Kotak":    ["kotak mahindra", "kkbk0"],
    "PNB":      ["punjab national", "punb0"],
    "BOB":      ["bank of baroda", "barb0"],
    "Union":    ["union bank of india", "ubin0"],
    "IndusInd": ["indusind bank", "indb0"],
    "Yes":      ["yes bank", "yesb0"],
    "IOB":      ["indian overseas bank", "ioba0"],
    "Federal":  ["federal bank", "fdrl0"],
    "IDBI":     ["idbi bank", "ibkl0"],
    "Indian":   ["indian bank", "idib0"],
    "UCO":      ["uco bank", "ucba0"],
    "Central":  ["central bank of india", "cbin0"],
}

REGEX_PATTERNS = {
    "Aadhaar":         r"\b\d{4}\s?\d{4}\s?\d{4}\b",
    "PAN":             r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    "Passport":        r"\b[A-Z][0-9]{7}\b",
    "Driving_License": r"\b[A-Z]{2}[0-9]{2}[0-9]{11}\b",
    "IFSC":            r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
    "GST":             r"\b\d{2}[A-Z]{5}[0-9]{4}[A-Z][A-Z0-9]Z[A-Z0-9]\b",
}

NEGATIVE_KEYWORDS = {
    "Aadhaar":         ["sonyliv", "jiocinema", "ott", "netflix"],
    "Driving_License": ["jiofiber", "broadband"],
    "Gas_Bill":        ["gas station", "petrol"],
    "Medical_Report":  ["admission to medical college", "medical college admission",
                        "medical university admission", "mbbs admission",
                        "neet counselling"],
}

CATEGORY_PRIORITY = {
    "Aadhaar":          100,
    "PAN":              100,
    "Passport":          95,
    "Driving_License":   95,
    "Voter_ID":          90,
    "Bank_Statement":    85,
    "Salary_Slip":       80,
    "Electricity_Bill":  75,
    "Gas_Bill":          75,
    "Water_Bill":        75,
    "Insurance":         70,
    "Medical_Report":    70,
    "ITR":               65,
    "Loan_Document":     60,
    "Train_Ticket":      55,
    "Flight_Ticket":     55,
    "Invoice":           40,
    "Receipt":           20,
}

def detect_bank(text: str) -> str:
    lower = text.lower()
    scores = {}
    for bank, patterns in BANK_PATTERNS.items():
        score = 0
        for pattern in patterns:
            if pattern in lower:
                if len(pattern) == 5 and pattern.endswith("0"):
                    score += 10
                elif "bank" in pattern or "india" in pattern:
                    score += 3
                else:
                    score += 1
        if score > 0:
            scores[bank] = score
    if not scores:
        return "Others"
    return max(scores, key=scores.get)