"""
fetch_data.py — Tasi Terminal (مشروع مستقل بالكامل)
المرحلة 4: تغطية كاملة للسوق الرئيسي السعودي (251 سهم، بدون نمو وبدون صناديق ريت)
+ كل شركات S&P 500 الأمريكية (503 سهم). أسماء عربية لـ185 شركة سعودية معروفة.

يكتب النتيجة الموحّدة إلى data/data.json
"""

import json
import os
import math
import datetime
import numpy as np
import pandas as pd
import yfinance as yf

SECTORS = {
    "sa": {
        "label": "السوق السعودي",
        "currency": "ر.س",
        "sectors": {
            "الطاقة": {
                "2222.SR": "أرامكو السعودية",
                "2381.SR": "الحفر العربية",
            },
            "البنوك": {
                "1120.SR": "مصرف الراجحي",
                "1180.SR": "البنك الأهلي السعودي",
                "1010.SR": "بنك الرياض",
                "1150.SR": "مصرف الإنماء",
                "1060.SR": "البنك السعودي الأول",
                "1050.SR": "البنك السعودي الفرنسي",
                "1080.SR": "البنك العربي الوطني",
                "1140.SR": "بنك البلاد",
                "1030.SR": "البنك السعودي للاستثمار",
                "1020.SR": "بنك الجزيرة",
            },
            "التعدين": {
                "1211.SR": "معادن",
                "1322.SR": "أماك",
            },
            "الاتصالات": {
                "7010.SR": "إس تي سي",
                "7020.SR": "موبايلي",
                "4142.SR": "كابلات الرياض",
                "7030.SR": "زين السعودية",
                "7040.SR": "قو للإتصالات",
                "2370.SR": "مسك",
                "2110.SR": "الكابلات السعودية",
            },
            "الصناعة": {
                "2010.SR": "سابك",
                "1303.SR": "الصناعات الكهربائية",
                "1212.SR": "أسترا الصناعية",
                "2250.SR": "المجموعة السعودية",
                "1321.SR": "أنابيب الشرق",
                "2060.SR": "التصنيع",
                "4071.SR": "العربية",
                "1320.SR": "أنابيب السعودية",
                "2040.SR": "الخزف السعودي",
                "1302.SR": "بوان",
                "1304.SR": "اليمامة للحديد",
                "2300.SR": "صناعة الورق",
                "2240.SR": "صناعات",
                "1202.SR": "مبكو",
                "2200.SR": "أنابيب",
                "4143.SR": "تالكو",
                "2150.SR": "زجاج",
                "4230.SR": "البحر الأحمر",
                "1323.SR": "يو سي آي سي",
                "2120.SR": "متطورة",
                "2340.SR": "ارتيكس",
                "4145.SR": "أو جي سي",
                "4148.SR": "الوسائل الصناعية",
                "1210.SR": "بي سي آي",
                "2160.SR": "أميانتيت",
                "1301.SR": "أسلاك",
                "4140.SR": "صادرات",
                "2090.SR": "جبسكو",
                "2210.SR": "نماء للكيماويات",
                "2220.SR": "معدنية",
                "1201.SR": "تكوين",
                "2180.SR": "فيبكو",
                "2360.SR": "الفخارية",
            },
            "المرافق": {
                "2082.SR": "أكوا باور",
                "5110.SR": "الكهرباء السعودية",
                "2083.SR": "مرافق",
                "2080.SR": "الغاز القابضة",
                "2320.SR": "البابطين",
                "2081.SR": "الخريف",
                "1834.SR": "سماسكو",
                "4146.SR": "جاز",
                "2084.SR": "مياهنا",
                "1833.SR": "الموارد",
                "2282.SR": "نقي",
            },
            "الرعاية الصحية والأدوية": {
                "4013.SR": "سليمان الحبيب",
                "4002.SR": "المواساة",
                "4164.SR": "النهدي",
                "4004.SR": "دله الصحية",
                "4015.SR": "جمجوم فارما",
                "4017.SR": "فقيه الطبية",
                "4018.SR": "الموسى",
                "4005.SR": "رعاية",
                "4019.SR": "اس ام سي للرعاية الصحية",
                "4163.SR": "الدواء",
                "2070.SR": "الدوائية",
                "4009.SR": "السعودي الألماني الصحية",
                "4016.SR": "أفالون فارما",
                "4014.SR": "دار المعدات",
                "4021.SR": "المركز الكندي الطبي",
            },
            "البتروكيماويات": {
                "2020.SR": "سابك للمغذيات الزراعية",
                "2380.SR": "بترو رابغ",
                "2223.SR": "لوبريف",
                "2290.SR": "ينساب",
                "2310.SR": "سبكيم العالمية",
                "2350.SR": "كيان السعودية",
                "2230.SR": "الكيميائية",
                "2330.SR": "المتقدمة",
                "2170.SR": "اللجين",
                "2030.SR": "المصافي",
                "2001.SR": "كيمانول",
            },
            "البرمجيات والتقنية": {
                "7203.SR": "علم",
                "7202.SR": "سلوشنز",
                "8313.SR": "رسن",
                "7200.SR": "ام آي اس",
                "6017.SR": "جاهز",
                "7211.SR": "عزم",
                "7201.SR": "بحر العرب",
            },
            "الأغذية": {
                "2280.SR": "المراعي",
                "6015.SR": "أمريكانا",
                "2050.SR": "صافولا",
                "2270.SR": "سدافكو",
                "4162.SR": "المنجم",
                "2283.SR": "المطاحن الأولى",
                "2285.SR": "المطاحن العربية",
                "2284.SR": "المطاحن الحديثة",
                "2286.SR": "المطاحن الرابعة",
                "2281.SR": "تنمية",
                "6001.SR": "حلواني إخوان",
                "6014.SR": "الآمار",
                "6002.SR": "هرفي للأغذية",
                "2288.SR": "نفوذ",
                "6016.SR": "برغرايززر",
                "6050.SR": "الأسماك",
                "6013.SR": "التطويرية الغذائية",
                "6012.SR": "ريدان",
            },
            "الاستثمار المتعدد": {
                "4280.SR": "المملكة القابضة",
                "2382.SR": "أديس",
                "1111.SR": "مجموعة تداول",
                "4090.SR": "طيبة",
                "6004.SR": "كاتريون",
                "4007.SR": "الحمادي",
                "2190.SR": "سيسكو القابضة",
                "4083.SR": "تسهيل",
                "4240.SR": "سينومي ريتيل",
                "4080.SR": "سناد القابضة",
                "2140.SR": "أيان",
                "1214.SR": "شاكر",
                "1324.SR": "صالح الراشد",
                "4147.SR": "سي جي إس",
                "4180.SR": "مجموعة فتيحي",
                "1820.SR": "بان",
                "4130.SR": "درب السعودية",
                "4061.SR": "أنعام القابضة",
                "6020.SR": "جاكو",
                "3008.SR": "الكثيري",
                "4160.SR": "ثمار",
            },
            "النقل": {
                "4030.SR": "البحري",
                "4263.SR": "سال",
                "4200.SR": "الدريس",
                "4264.SR": "طيران ناس",
                "4031.SR": "الخدمات الأرضية",
                "4260.SR": "بدجت السعودية",
                "4050.SR": "ساسكو",
                "4262.SR": "لومي",
                "4261.SR": "ذيب",
                "4040.SR": "سابتكو",
                "4110.SR": "باتك",
                "1832.SR": "صدر",
            },
            "التأمين": {
                "8210.SR": "بوبا العربية",
                "8010.SR": "التعاونية",
                "8230.SR": "تكافل الراجحي",
                "8200.SR": "الإعادة السعودية",
                "8030.SR": "ميدغلف للتأمين",
                "8250.SR": "جي آي جي",
                "8060.SR": "ولاء",
                "8070.SR": "الدرع العربي",
                "8240.SR": "تْشب",
                "8012.SR": "جزيرة تكافل",
                "8120.SR": "إتحاد الخليج الأهلية",
                "8040.SR": "متكاملة",
                "8300.SR": "الوطنية",
                "8280.SR": "ليفا",
                "8020.SR": "ملاذ للتأمين",
                "8160.SR": "التأمين العربية",
                "8180.SR": "الصقر للتأمين",
                "8170.SR": "الاتحاد",
                "8100.SR": "سايكو",
                "8310.SR": "أمانة للتأمين",
                "8311.SR": "عناية",
                "8050.SR": "سلامة",
                "8150.SR": "أسيج",
                "8190.SR": "المتحدة للتأمين",
                "8260.SR": "الخليجية العامة",
            },
            "العقار": {
                "4325.SR": "مسار",
                "4300.SR": "دار الأركان",
                "4100.SR": "مكة للإنشاء",
                "4250.SR": "جبل عمر",
                "4220.SR": "إعمار المدينة الاقتصادية",
                "4321.SR": "سينومي سنترز",
                "4020.SR": "العقارية",
                "4322.SR": "رتال",
                "4150.SR": "الرياض للتعمير",
                "4310.SR": "مدينة المعرفة",
                "4327.SR": "الرمز",
                "4326.SR": "الماجدية",
                "4323.SR": "سمو",
                "4320.SR": "الأندلس",
                "4324.SR": "بنان",
                "2130.SR": "صدق",
                "6090.SR": "جازادكو",
                "6060.SR": "الشرقية للتنمية",
            },
            "التجزئة": {
                "4190.SR": "جرير",
                "4161.SR": "بن داود",
                "4003.SR": "إكسترا",
                "4001.SR": "أسواق عبدالله العثيم",
                "4192.SR": "السيف غاليري",
                "4193.SR": "نايس ون",
                "4191.SR": "أبو معطي",
                "4008.SR": "ساكو",
                "4144.SR": "رؤوم",
                "4265.SR": "شري",
                "4194.SR": "محطة البناء",
                "4006.SR": "أسواق المزرعة",
                "3007.SR": "الواحة",
                "4051.SR": "باعظيم",
                "4070.SR": "تهامة",
                "1213.SR": "نسيج",
                "4141.SR": "العمران",
            },
            "الإعلام": {
                "4072.SR": "مجموعة إم بي سي",
                "4210.SR": "الأبحاث والإعلام",
            },
            "التعليم": {
                "4291.SR": "الوطنية للتعليم",
                "6019.SR": "المسار الشامل",
                "4292.SR": "عطاء",
                "4290.SR": "الخليج للتدريب",
            },
            "الفنادق والسياحة": {
                "1810.SR": "سيرا",
                "4170.SR": "شمس",
            },
            "الخدمات المالية": {
                "4084.SR": "دراية",
                "1183.SR": "سهل",
                "4081.SR": "النايفات",
                "1182.SR": "أملاك",
                "4082.SR": "مرنة",
            },
            "الأسمنت": {
                "3020.SR": "أسمنت اليمامة",
                "3040.SR": "أسمنت القصيم",
                "3030.SR": "أسمنت السعودية",
                "3092.SR": "أسمنت الرياض",
                "3050.SR": "أسمنت الجنوب",
                "3060.SR": "أسمنت ينبع",
                "3010.SR": "أسمنت العربية",
                "3080.SR": "أسمنت الشرقية",
                "3003.SR": "أسمنت المدينة",
                "3004.SR": "أسمنت الشمالية",
                "3002.SR": "أسمنت نجران",
                "3005.SR": "أسمنت أم القرى",
                "3090.SR": "أسمنت تبوك",
                "3091.SR": "أسمنت الجوف",
            },
            "الزراعة": {
                "6010.SR": "نادك",
                "6070.SR": "الجوف",
                "2287.SR": "إنتاج",
                "2100.SR": "وفرة",
                "6040.SR": "تبوك الزراعية",
            },
            "الترفيه والرياضة": {
                "1830.SR": "لجام للرياضة",
                "6018.SR": "الأندية للرياضة",
            },
            "السلع الاستهلاكية المعمرة": {
                "4165.SR": "الماجد للعود",
                "4012.SR": "الأصيل",
                "4011.SR": "لازوردي",
            },
            "الخدمات التجارية": {
                "1831.SR": "مهارة",
                "7204.SR": "توبي",
                "1835.SR": "تمكين",
                "7205.SR": "دي بي اس",
            },
            "الورق والتغليف": {
                "4270.SR": "طباعة وتغليف",
            },
        },
    },
    "us": {
        "label": "السوق الأمريكي",
        "currency": "$",
        "sectors": {
            "الصناعة": {
                "MMM": "3M",
                "AOS": "A. O. Smith",
                "ALLE": "Allegion",
                "AME": "Ametek",
                "ADP": "Automatic Data Processing",
                "AXON": "Axon Enterprise",
                "BA": "Boeing",
                "BR": "Broadridge Financial Solutions",
                "BLDR": "Builders FirstSource",
                "CHRW": "C.H. Robinson",
                "CARR": "Carrier Global",
                "CAT": "Caterpillar Inc.",
                "CTAS": "Cintas",
                "FIX": "Comfort Systems USA",
                "CPRT": "Copart",
                "CSX": "CSX Corporation",
                "CMI": "Cummins",
                "DE": "Deere & Company",
                "DAL": "Delta Air Lines",
                "DOV": "Dover Corporation",
                "ETN": "Eaton Corporation",
                "EME": "Emcor",
                "EMR": "Emerson Electric",
                "EFX": "Equifax",
                "EXPD": "Expeditors International",
                "FAST": "Fastenal",
                "FDX": "FedEx",
                "FTV": "Fortive",
                "GE": "GE Aerospace",
                "GEV": "GE Vernova",
                "GNRC": "Generac",
                "GD": "General Dynamics",
                "HON": "Honeywell",
                "HWM": "Howmet Aerospace",
                "HUBB": "Hubbell Incorporated",
                "HII": "Huntington Ingalls Industries",
                "IEX": "IDEX Corporation",
                "ITW": "Illinois Tool Works",
                "IR": "Ingersoll Rand",
                "JBHT": "J.B. Hunt",
                "J": "Jacobs Solutions",
                "JCI": "Johnson Controls",
                "LHX": "L3Harris",
                "LDOS": "Leidos",
                "LII": "Lennox International",
                "LMT": "Lockheed Martin",
                "MAS": "Masco",
                "NDSN": "Nordson Corporation",
                "NSC": "Norfolk Southern",
                "NOC": "Northrop Grumman",
                "ODFL": "Old Dominion",
                "OTIS": "Otis Worldwide",
                "PCAR": "Paccar",
                "PH": "Parker Hannifin",
                "PAYX": "Paychex",
                "PNR": "Pentair",
                "PWR": "Quanta Services",
                "RTX": "RTX Corporation",
                "RSG": "Republic Services",
                "ROK": "Rockwell Automation",
                "ROL": "Rollins, Inc.",
                "SNA": "Snap-on",
                "LUV": "Southwest Airlines",
                "SWK": "Stanley Black & Decker",
                "TXT": "Textron",
                "TT": "Trane Technologies",
                "TDG": "TransDigm Group",
                "UBER": "Uber",
                "UNP": "Union Pacific Corporation",
                "UAL": "United Airlines Holdings",
                "UPS": "United Parcel Service",
                "URI": "United Rentals",
                "VLTO": "Veralto",
                "VRSK": "Verisk Analytics",
                "VRT": "Vertiv",
                "GWW": "W. W. Grainger",
                "WAB": "Wabtec",
                "WM": "Waste Management",
                "XYL": "Xylem Inc.",
            },
            "الرعاية الصحية": {
                "ABT": "Abbott Laboratories",
                "ABBV": "AbbVie",
                "A": "Agilent Technologies",
                "ALGN": "Align Technology",
                "AMGN": "Amgen",
                "BAX": "Baxter International",
                "BDX": "Becton Dickinson",
                "TECH": "Bio-Techne",
                "BIIB": "Biogen",
                "BSX": "Boston Scientific",
                "BMY": "Bristol Myers Squibb",
                "CAH": "Cardinal Health",
                "COR": "Cencora",
                "CNC": "Centene Corporation",
                "CRL": "Charles River Laboratories",
                "CI": "Cigna",
                "COO": "Cooper Companies",
                "CVS": "CVS Health",
                "DHR": "Danaher Corporation",
                "DVA": "DaVita",
                "DXCM": "Dexcom",
                "EW": "Edwards Lifesciences",
                "ELV": "Elevance Health",
                "GEHC": "GE HealthCare",
                "GILD": "Gilead Sciences",
                "HCA": "HCA Healthcare",
                "HSIC": "Henry Schein",
                "HUM": "Humana",
                "IDXX": "Idexx Laboratories",
                "INCY": "Incyte",
                "PODD": "Insulet Corporation",
                "ISRG": "Intuitive Surgical",
                "IQV": "IQVIA",
                "JNJ": "Johnson & Johnson",
                "LH": "Labcorp",
                "LLY": "Lilly (Eli)",
                "MCK": "McKesson Corporation",
                "MDT": "Medtronic",
                "MRK": "Merck & Co.",
                "MTD": "Mettler Toledo",
                "MRNA": "Moderna",
                "PFE": "Pfizer",
                "DGX": "Quest Diagnostics",
                "REGN": "Regeneron Pharmaceuticals",
                "RMD": "ResMed",
                "RVTY": "Revvity",
                "SOLV": "Solventum",
                "STE": "Steris",
                "SYK": "Stryker Corporation",
                "TMO": "Thermo Fisher Scientific",
                "UNH": "UnitedHealth Group",
                "UHS": "Universal Health Services",
                "VEEV": "Veeva Systems",
                "VRTX": "Vertex Pharmaceuticals",
                "VTRS": "Viatris",
                "WAT": "Waters Corporation",
                "WST": "West Pharmaceutical Services",
                "ZBH": "Zimmer Biomet",
                "ZTS": "Zoetis",
            },
            "التقنية": {
                "ACN": "Accenture",
                "ADBE": "Adobe Inc.",
                "AMD": "Advanced Micro Devices",
                "AKAM": "Akamai Technologies",
                "APH": "Amphenol",
                "ADI": "Analog Devices",
                "AAPL": "Apple Inc.",
                "AMAT": "Applied Materials",
                "APP": "AppLovin",
                "ANET": "Arista Networks",
                "ADSK": "Autodesk",
                "AVGO": "Broadcom",
                "CDNS": "Cadence Design Systems",
                "CDW": "CDW Corporation",
                "CIEN": "Ciena",
                "CSCO": "Cisco",
                "CTSH": "Cognizant",
                "COHR": "Coherent Corp.",
                "GLW": "Corning Inc.",
                "CRWD": "CrowdStrike",
                "DDOG": "Datadog",
                "DELL": "Dell Technologies",
                "EPAM": "EPAM Systems",
                "FFIV": "F5, Inc.",
                "FICO": "Fair Isaac",
                "FSLR": "First Solar",
                "FTNT": "Fortinet",
                "IT": "Gartner",
                "GEN": "Gen Digital",
                "GDDY": "GoDaddy",
                "HPE": "Hewlett Packard Enterprise",
                "HPQ": "HP Inc.",
                "IBM": "IBM",
                "INTC": "Intel",
                "INTU": "Intuit",
                "JBL": "Jabil",
                "KEYS": "Keysight Technologies",
                "KLAC": "KLA Corporation",
                "LRCX": "Lam Research",
                "LITE": "Lumentum",
                "MCHP": "Microchip Technology",
                "MU": "Micron Technology",
                "MSFT": "Microsoft",
                "MPWR": "Monolithic Power Systems",
                "MSI": "Motorola Solutions",
                "NTAP": "NetApp",
                "NVDA": "Nvidia",
                "NXPI": "NXP Semiconductors",
                "ON": "ON Semiconductor",
                "ORCL": "Oracle Corporation",
                "PLTR": "Palantir Technologies",
                "PANW": "Palo Alto Networks",
                "PTC": "PTC Inc.",
                "QCOM": "Qualcomm",
                "Q": "Qnity Electronics",
                "ROP": "Roper Technologies",
                "CRM": "Salesforce",
                "SNDK": "Sandisk",
                "STX": "Seagate Technology",
                "NOW": "ServiceNow",
                "SWKS": "Skyworks Solutions",
                "SMCI": "Supermicro",
                "SNPS": "Synopsys",
                "TEL": "TE Connectivity",
                "TDY": "Teledyne Technologies",
                "TER": "Teradyne",
                "TXN": "Texas Instruments",
                "TRMB": "Trimble Inc.",
                "TYL": "Tyler Technologies",
                "VRSN": "Verisign",
                "WDC": "Western Digital",
                "WDAY": "Workday, Inc.",
                "ZBRA": "Zebra Technologies",
            },
            "المرافق": {
                "AES": "AES Corporation",
                "LNT": "Alliant Energy",
                "AEE": "Ameren",
                "AEP": "American Electric Power",
                "AWK": "American Water Works",
                "ATO": "Atmos Energy",
                "CNP": "CenterPoint Energy",
                "CMS": "CMS Energy",
                "ED": "Consolidated Edison",
                "CEG": "Constellation Energy",
                "D": "Dominion Energy",
                "DTE": "DTE Energy",
                "DUK": "Duke Energy",
                "EIX": "Edison International",
                "ETR": "Entergy",
                "EVRG": "Evergy",
                "ES": "Eversource Energy",
                "EXC": "Exelon",
                "FE": "FirstEnergy",
                "NEE": "NextEra Energy",
                "NI": "NiSource",
                "NRG": "NRG Energy",
                "PCG": "PG&E Corporation",
                "PNW": "Pinnacle West Capital",
                "PPL": "PPL Corporation",
                "PEG": "Public Service Enterprise Group",
                "SRE": "Sempra",
                "SO": "Southern Company",
                "VST": "Vistra Corp.",
                "WEC": "WEC Energy Group",
                "XEL": "Xcel Energy",
            },
            "الخدمات المالية": {
                "AFL": "Aflac",
                "ALL": "Allstate",
                "AXP": "American Express",
                "AIG": "American International Group",
                "AMP": "Ameriprise Financial",
                "AON": "Aon plc",
                "APO": "Apollo Global Management",
                "ACGL": "Arch Capital Group",
                "ARES": "Ares Management",
                "AJG": "Arthur J. Gallagher & Co.",
                "AIZ": "Assurant",
                "BAC": "Bank of America",
                "BRK-B": "Berkshire Hathaway",
                "BLK": "BlackRock",
                "BX": "Blackstone Inc.",
                "XYZ": "Block, Inc.",
                "BNY": "BNY Mellon",
                "BRO": "Brown & Brown",
                "COF": "Capital One",
                "CBOE": "Cboe Global Markets",
                "SCHW": "Charles Schwab Corporation",
                "CB": "Chubb Limited",
                "CINF": "Cincinnati Financial",
                "C": "Citigroup",
                "CFG": "Citizens Financial Group",
                "CME": "CME Group",
                "COIN": "Coinbase",
                "CPAY": "Corpay",
                "ERIE": "Erie Indemnity",
                "EG": "Everest Group",
                "FDS": "FactSet",
                "FIS": "Fidelity National Information Services",
                "FITB": "Fifth Third Bancorp",
                "FISV": "Fiserv",
                "BEN": "Franklin Resources",
                "GPN": "Global Payments",
                "GL": "Globe Life",
                "GS": "Goldman Sachs",
                "HIG": "Hartford",
                "HBAN": "Huntington Bancshares",
                "IBKR": "Interactive Brokers",
                "ICE": "Intercontinental Exchange",
                "IVZ": "Invesco",
                "JKHY": "Jack Henry & Associates",
                "JPM": "JPMorgan Chase",
                "KEY": "KeyCorp",
                "KKR": "KKR & Co.",
                "L": "Loews Corporation",
                "MTB": "M&T Bank",
                "MMC": "Marsh McLennan",
                "MA": "Mastercard",
                "MET": "MetLife",
                "MCO": "Moody's Corporation",
                "MS": "Morgan Stanley",
                "MSCI": "MSCI Inc.",
                "NDAQ": "Nasdaq, Inc.",
                "NTRS": "Northern Trust",
                "PYPL": "PayPal",
                "PNC": "PNC Financial Services",
                "PFG": "Principal Financial Group",
                "PGR": "Progressive Corporation",
                "PRU": "Prudential Financial",
                "RJF": "Raymond James Financial",
                "RF": "Regions Financial Corporation",
                "HOOD": "Robinhood Markets",
                "SPGI": "S&P Global",
                "STT": "State Street Corporation",
                "SYF": "Synchrony Financial",
                "TROW": "T. Rowe Price",
                "TRV": "Travelers Companies",
                "TFC": "Truist Financial",
                "USB": "U.S. Bancorp",
                "V": "Visa Inc.",
                "WRB": "W. R. Berkley Corporation",
                "WFC": "Wells Fargo",
                "WTW": "Willis Towers Watson",
            },
            "المواد الأساسية": {
                "APD": "Air Products",
                "ALB": "Albemarle Corporation",
                "AMCR": "Amcor",
                "AVY": "Avery Dennison",
                "BALL": "Ball Corporation",
                "CF": "CF Industries",
                "CTVA": "Corteva",
                "CRH": "CRH plc",
                "DOW": "Dow Inc.",
                "DD": "DuPont",
                "ECL": "Ecolab",
                "FCX": "Freeport-McMoRan",
                "IFF": "International Flavors & Fragrances",
                "IP": "International Paper",
                "LIN": "Linde plc",
                "LYB": "LyondellBasell",
                "MLM": "Martin Marietta Materials",
                "MOS": "Mosaic Company",
                "NEM": "Newmont",
                "NUE": "Nucor",
                "PKG": "Packaging Corporation of America",
                "PPG": "PPG Industries",
                "SHW": "Sherwin-Williams",
                "SW": "Smurfit Westrock",
                "STLD": "Steel Dynamics",
                "VMC": "Vulcan Materials Company",
            },
            "السلع الكمالية": {
                "ABNB": "Airbnb",
                "AMZN": "Amazon",
                "APTV": "Aptiv",
                "AZO": "AutoZone",
                "BBY": "Best Buy",
                "BKNG": "Booking Holdings",
                "CCL": "Carnival Corporation",
                "CVNA": "Carvana",
                "CMG": "Chipotle Mexican Grill",
                "DRI": "Darden Restaurants",
                "DECK": "Deckers Brands",
                "DPZ": "Domino's",
                "DASH": "DoorDash",
                "DHI": "D. R. Horton",
                "EBAY": "eBay Inc.",
                "EXPE": "Expedia Group",
                "F": "Ford Motor Company",
                "GRMN": "Garmin",
                "GM": "General Motors",
                "GPC": "Genuine Parts Company",
                "HAS": "Hasbro",
                "HLT": "Hilton Worldwide",
                "HD": "Home Depot",
                "LVS": "Las Vegas Sands",
                "LEN": "Lennar",
                "LOW": "Lowe's",
                "LULU": "Lululemon Athletica",
                "MAR": "Marriott International",
                "MCD": "McDonald's",
                "MGM": "MGM Resorts",
                "NKE": "Nike, Inc.",
                "NCLH": "Norwegian Cruise Line Holdings",
                "NVR": "NVR, Inc.",
                "ORLY": "O'Reilly Automotive",
                "POOL": "Pool Corporation",
                "PHM": "PulteGroup",
                "RL": "Ralph Lauren Corporation",
                "ROST": "Ross Stores",
                "RCL": "Royal Caribbean Group",
                "SBUX": "Starbucks",
                "TPR": "Tapestry, Inc.",
                "TSLA": "Tesla, Inc.",
                "TJX": "TJX Companies",
                "TSCO": "Tractor Supply",
                "ULTA": "Ulta Beauty",
                "WSM": "Williams-Sonoma, Inc.",
                "WYNN": "Wynn Resorts",
                "YUM": "Yum! Brands",
            },
            "العقار": {
                "ARE": "Alexandria Real Estate Equities",
                "AMT": "American Tower",
                "AVB": "AvalonBay Communities",
                "BXP": "BXP, Inc.",
                "CPT": "Camden Property Trust",
                "CBRE": "CBRE Group",
                "CSGP": "CoStar Group",
                "CCI": "Crown Castle",
                "DLR": "Digital Realty",
                "EQIX": "Equinix",
                "EQR": "Equity Residential",
                "ESS": "Essex Property Trust",
                "EXR": "Extra Space Storage",
                "FRT": "Federal Realty Investment Trust",
                "DOC": "Healthpeak Properties",
                "HST": "Host Hotels & Resorts",
                "INVH": "Invitation Homes",
                "IRM": "Iron Mountain",
                "KIM": "Kimco Realty",
                "MAA": "Mid-America Apartment Communities",
                "PLD": "Prologis",
                "PSA": "Public Storage",
                "O": "Realty Income",
                "REG": "Regency Centers",
                "SBAC": "SBA Communications",
                "SPG": "Simon Property Group",
                "UDR": "UDR, Inc.",
                "VTR": "Ventas",
                "VICI": "Vici Properties",
                "WELL": "Welltower",
                "WY": "Weyerhaeuser",
            },
            "الاتصالات والإعلام": {
                "GOOGL": "Alphabet Inc. (Class A)",
                "GOOG": "Alphabet Inc. (Class C)",
                "T": "AT&T",
                "CHTR": "Charter Communications",
                "CMCSA": "Comcast",
                "SATS": "EchoStar",
                "EA": "Electronic Arts",
                "FOXA": "Fox Corporation (Class A)",
                "FOX": "Fox Corporation (Class B)",
                "LYV": "Live Nation Entertainment",
                "META": "Meta Platforms",
                "NFLX": "Netflix",
                "NWSA": "News Corp (Class A)",
                "NWS": "News Corp (Class B)",
                "OMC": "Omnicom Group",
                "PSKY": "Paramount Skydance Corporation",
                "TMUS": "T-Mobile US",
                "TTWO": "Take-Two Interactive",
                "TKO": "TKO Group Holdings",
                "TTD": "Trade Desk",
                "VZ": "Verizon",
                "DIS": "Walt Disney Company",
                "WBD": "Warner Bros. Discovery",
            },
            "السلع الأساسية": {
                "MO": "Altria",
                "ADM": "Archer Daniels Midland",
                "BF-B": "Brown-Forman",
                "BG": "Bunge Global",
                "CPB": "Campbell's Company",
                "CASY": "Casey's",
                "CHD": "Church & Dwight",
                "CLX": "Clorox",
                "KO": "Coca-Cola Company",
                "CL": "Colgate-Palmolive",
                "CAG": "Conagra Brands",
                "STZ": "Constellation Brands",
                "COST": "Costco",
                "DG": "Dollar General",
                "DLTR": "Dollar Tree",
                "EL": "Estee Lauder Companies",
                "GIS": "General Mills",
                "HSY": "Hershey Company",
                "HRL": "Hormel Foods",
                "KVUE": "Kenvue",
                "KDP": "Keurig Dr Pepper",
                "KMB": "Kimberly-Clark",
                "KHC": "Kraft Heinz",
                "KR": "Kroger",
                "MKC": "McCormick & Company",
                "TAP": "Molson Coors Beverage Company",
                "MDLZ": "Mondelez International",
                "MNST": "Monster Beverage",
                "PEP": "PepsiCo",
                "PM": "Philip Morris International",
                "PG": "Procter & Gamble",
                "SJM": "J.M. Smucker Company",
                "SYY": "Sysco",
                "TGT": "Target Corporation",
                "TSN": "Tyson Foods",
                "WMT": "Walmart",
            },
            "الطاقة": {
                "APA": "APA Corporation",
                "BKR": "Baker Hughes",
                "CVX": "Chevron Corporation",
                "COP": "ConocoPhillips",
                "DVN": "Devon Energy",
                "FANG": "Diamondback Energy",
                "EOG": "EOG Resources",
                "EQT": "EQT Corporation",
                "EXE": "Expand Energy",
                "XOM": "ExxonMobil",
                "HAL": "Halliburton",
                "KMI": "Kinder Morgan",
                "MPC": "Marathon Petroleum",
                "OXY": "Occidental Petroleum",
                "OKE": "Oneok",
                "PSX": "Phillips 66",
                "SLB": "Schlumberger",
                "TRGP": "Targa Resources",
                "TPL": "Texas Pacific Land Corporation",
                "VLO": "Valero Energy",
                "WMB": "Williams Companies",
            },
        },
    },
}

OUTPUT_PATH = "data/data.json"


def compute_rsi(closes, period=14):
    delta = closes.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1]) if not np.isnan(rsi.iloc[-1]) else 50.0


def compute_obv_slope(closes, volumes, lookback=10):
    direction = np.sign(closes.diff().fillna(0))
    obv = (direction * volumes).cumsum()
    recent = obv.tail(lookback)
    if len(recent) < 2:
        return 0.0
    x = np.arange(len(recent))
    slope = np.polyfit(x, recent.values, 1)[0]
    norm = slope / (volumes.tail(lookback).mean() + 1e-9)
    return float(np.clip(norm * 100, -100, 100))


def market_price_status(market_key):
    now = datetime.datetime.utcnow()
    weekday = now.weekday()
    hour = now.hour + now.minute / 60
    if market_key == "sa":
        is_open = weekday in (6, 0, 1, 2, 3) and 7.0 <= hour <= 12.33
    elif market_key == "us":
        is_open = weekday in (0, 1, 2, 3, 4) and 13.5 <= hour <= 20.0
    else:
        is_open = False
    return "لحظي أثناء التداول" if is_open else "إغلاق رسمي (آخر جلسة مكتملة)"


def classify(accumulation_score, rsi):
    if accumulation_score >= 65 and rsi < 70:
        return "تجميع نشط"
    if accumulation_score <= 35 and rsi > 30:
        return "تصريف"
    if rsi >= 70:
        return "تشبع شرائي"
    if rsi <= 30:
        return "تشبع بيعي"
    return "محايد"


# التاريخ اليومي في Yahoo يُفرغ سعر آخر جلسة ليلًا أو يحذف يومها حتى اليوم التالي، فيظهر سعر قديم على أنه الإغلاق أو تغيّر يومين على أنه يوم.
# نعيد بناء اليوم الناقص من أسعار الساعة ومن «السعر الحالي» و«الإغلاق السابق» الرسميين، وإن تعذّر نُبقي آخر قراءة محفوظة.
BLANK = "blank"
REFERENCE = {"sa": "2222.SR", "us": "AAPL"}   # سهم يتداول كل جلسة، نعرف منه أيام الجلسات الأخيرة
BARS = ["Open", "High", "Low", "Close", "Volume"]


def recent_sessions(market_key):
    try:
        hours = yf.Ticker(REFERENCE[market_key]).history(period="5d", interval="1h")
        return sorted({t.date() for t in hours.index[hours["Close"].notna()]})[-3:]
    except Exception as e:
        print(f"[تنبيه] تعذرت معرفة أيام الجلسات الأخيرة ({market_key}): {e}")
        return []


def repair_history(symbol, hist, sessions):
    have = {t.date() for t in hist.index[hist["Close"].notna()]}
    gaps = [d for d in sessions if d not in have]
    if not gaps:
        return hist
    ticker = yf.Ticker(symbol)
    hours = ticker.history(period="5d", interval="1h").dropna(subset=["Close"])
    ticker.history(period="1d", interval="1d")
    meta = ticker.history_metadata
    last = meta.get("regularMarketTime")
    last = pd.Timestamp(last, unit="s", tz="UTC") if isinstance(last, (int, float)) else pd.Timestamp(last)
    last = last.tz_convert(hist.index.tz).date()
    before = max((d for d in sessions if d < last), default=None)
    official = {before: meta.get("chartPreviousClose"), last: meta.get("regularMarketPrice")}
    rows = {}
    for day in gaps:
        bars = hours[hours.index.date == day]
        if len(bars):
            rows[pd.Timestamp(day).tz_localize(hist.index.tz)] = [
                bars["Open"].iloc[0], bars["High"].max(), bars["Low"].min(), official.get(day) or bars["Close"].iloc[-1], bars["Volume"].sum()]
    if not rows:
        return hist
    new = pd.DataFrame.from_dict(rows, orient="index", columns=BARS).astype(float)
    return pd.concat([hist.loc[~hist.index.isin(new.index), BARS].astype(float), new]).sort_index()


def load_saved():
    try:
        with open(OUTPUT_PATH, encoding="utf-8") as f:
            return json.load(f)["markets"]
    except (OSError, ValueError, KeyError):
        return {}


def analyze_ticker(symbol, name, sessions=()):
    try:
        hist = yf.Ticker(symbol).history(period="1y", interval="1d")
    except Exception as e:
        print(f"[خطأ] {symbol} ({name}): استثناء أثناء الجلب -> {e}")
        return None
    if hist is None or len(hist) < 30:
        return None
    try:
        hist = repair_history(symbol, hist, sessions)
    except Exception as e:
        print(f"[تنبيه] {symbol} ({name}): تعذر إكمال آخر جلسة -> {e}")
    if math.isnan(hist["Close"].iloc[-1]):
        return BLANK

    closes = hist["Close"].ffill().bfill()
    volumes = hist["Volume"].fillna(0)

    price = float(closes.iloc[-1])
    prev_price = float(closes.iloc[-2])
    if math.isnan(price) or math.isnan(prev_price) or prev_price == 0:
        return None
    change_pct = ((price - prev_price) / prev_price) * 100

    rsi14 = compute_rsi(closes)
    avg_vol_20 = float(volumes.tail(20).mean())
    today_vol = float(volumes.iloc[-1])
    volume_ratio = (today_vol / avg_vol_20) if avg_vol_20 > 0 else 1.0
    obv_slope = compute_obv_slope(closes, volumes)

    support = float(closes.tail(20).min())
    resistance = float(closes.tail(20).max())
    week52_low = float(closes.min())
    week52_high = float(closes.max())

    proximity_to_support = max(0.0, 1 - ((price - support) / (resistance - support + 1e-9)))
    accumulation_score = float(np.clip(
        (obv_slope * 0.5) + (min(volume_ratio, 3) / 3 * 30) + (proximity_to_support * 20) + 50,
        0, 100
    ))
    classification = classify(accumulation_score, rsi14)

    atr = float((hist["High"].ffill().bfill() - hist["Low"].ffill().bfill()).tail(14).mean())
    stop_loss = round(support - atr * 0.5, 2)
    target1 = round(price + atr * 1.5, 2)
    target2 = round(price + atr * 3, 2)
    target3 = round(resistance, 2)

    row = {
        "code": symbol.replace(".SR", ""),
        "name": name,
        "price": round(price, 2),
        "change_pct": round(change_pct, 2),
        "rsi14": round(rsi14, 1),
        "volume_ratio": round(volume_ratio, 2),
        "accumulation_score": round(accumulation_score, 1),
        "classification": classification,
        "support": round(support, 2),
        "resistance": round(resistance, 2),
        "week52_low": round(week52_low, 2),
        "week52_high": round(week52_high, 2),
        "stop_loss": stop_loss,
        "target1": target1,
        "target2": target2,
        "target3": target3,
    }

    for key, value in row.items():
        if isinstance(value, float) and math.isnan(value):
            return None

    return row


def main():
    output = {"updated_at": datetime.datetime.utcnow().isoformat() + "Z", "markets": {}}
    saved = load_saved()

    for market_key, market in SECTORS.items():
        sectors_out, blank, sessions = [], 0, recent_sessions(market_key)
        old = {s["code"]: s for sec in saved.get(market_key, {}).get("sectors", []) for s in sec["stocks"]}
        for sector_name, tickers in market["sectors"].items():
            stocks = []
            for symbol, name in tickers.items():
                row = analyze_ticker(symbol, name, sessions)
                if row is BLANK:
                    blank += 1
                    row = old.get(symbol.replace(".SR", ""))
                if row:
                    stocks.append(row)
            if stocks:
                sector_score = round(float(np.mean([s["accumulation_score"] for s in stocks])), 1)
                sectors_out.append({
                    "name": sector_name,
                    "score": sector_score,
                    "stocks": sorted(stocks, key=lambda s: s["accumulation_score"], reverse=True),
                })
        if old and blank > len(old) / 2:
            print(f"{market['label']}: أسعار آخر جلسة غير منشورة لـ {blank} سهم، أبقينا آخر بيانات محفوظة")
            output["markets"][market_key] = saved[market_key]
            continue
        sectors_out.sort(key=lambda s: s["score"], reverse=True)
        output["markets"][market_key] = {
            "label": market["label"],
            "currency": market["currency"],
            "price_status": market_price_status(market_key),
            "sectors": sectors_out,
        }

    os.makedirs("data", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    total = sum(len(s["stocks"]) for m in output["markets"].values() for s in m["sectors"])
    print(f"تم تحليل {total} سهم عبر {len(output['markets'])} سوق، وكتابتها إلى {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
