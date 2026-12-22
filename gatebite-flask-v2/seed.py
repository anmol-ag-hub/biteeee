from models import db, College, Shop, MenuItem


SAMPLE_COLLEGES = [
    # ---- Noida / Greater Noida (15) ----
    {"name": "Galgotias College of Engineering and Technology", "short_name": "GCET", "city": "Noida", "address": "Knowledge Park II, Greater Noida", "logo_url": "", "active": True},
    {"name": "GL Bajaj Institute of Technology and Management", "short_name": "GLBITM", "city": "Noida", "address": "Plot No 2, Knowledge Park III, Greater Noida", "logo_url": "", "active": True},
    {"name": "NIET Greater Noida", "short_name": "NIET", "city": "Noida", "address": "19 Knowledge Park II, Greater Noida", "logo_url": "", "active": True},
    {"name": "IIMT College of Engineering", "short_name": "IIMT", "city": "Noida", "address": "Knowledge Park III, Greater Noida", "logo_url": "", "active": True},
    {"name": "JSS Academy of Technical Education", "short_name": "JSSATE", "city": "Noida", "address": "C-20/1, Sector 62, Noida", "logo_url": "", "active": True},
    {"name": "GNIOT Group of Institutions", "short_name": "GNIOT", "city": "Noida", "address": "Plot No 7, Knowledge Park II, Greater Noida", "logo_url": "", "active": True},
    {"name": "Lloyd Institute of Engineering and Technology", "short_name": "Lloyd", "city": "Noida", "address": "Knowledge Park II, Greater Noida", "logo_url": "", "active": True},
    {"name": "KCC Institute of Technology and Management", "short_name": "KCCITM", "city": "Noida", "address": "2B-2C, Knowledge Park III, Greater Noida", "logo_url": "", "active": True},
    {"name": "Mangalmay Institute of Management and Technology", "short_name": "MIMT", "city": "Noida", "address": "Knowledge Park II, Greater Noida", "logo_url": "", "active": True},
    {"name": "Dronacharya Group of Institutions", "short_name": "DGI", "city": "Noida", "address": "27 Knowledge Park III, Greater Noida", "logo_url": "", "active": True},
    {"name": "Accurate Institute of Management and Technology", "short_name": "AIMT", "city": "Noida", "address": "49 Knowledge Park III, Greater Noida", "logo_url": "", "active": True},
    {"name": "IEC College of Engineering and Technology", "short_name": "IEC", "city": "Noida", "address": "Knowledge Park I, Greater Noida", "logo_url": "", "active": True},
    {"name": "Skyline Institute of Engineering and Technology", "short_name": "SIET", "city": "Noida", "address": "Knowledge Park II, Greater Noida", "logo_url": "", "active": True},
    {"name": "ITS Engineering College", "short_name": "ITS", "city": "Noida", "address": "46 Knowledge Park III, Greater Noida", "logo_url": "", "active": True},
    {"name": "United College of Engineering and Research Noida", "short_name": "UCER Noida", "city": "Noida", "address": "Knowledge Park III, Greater Noida", "logo_url": "", "active": True},

    # ---- Delhi / NCR (13) ----
    {"name": "Maharaja Agrasen Institute of Technology", "short_name": "MAIT", "city": "Delhi", "address": "Sector 22, Rohini, Delhi", "logo_url": "", "active": True},
    {"name": "Maharaja Surajmal Institute of Technology", "short_name": "MSIT", "city": "Delhi", "address": "Janakpuri, New Delhi", "logo_url": "", "active": True},
    {"name": "Bhagwan Parshuram Institute of Technology", "short_name": "BPIT", "city": "Delhi", "address": "Sector 17, Rohini, Delhi", "logo_url": "", "active": True},
    {"name": "Bharati Vidyapeeth College of Engineering", "short_name": "BVCOE", "city": "Delhi", "address": "Paschim Vihar, New Delhi", "logo_url": "", "active": True},
    {"name": "Guru Tegh Bahadur Institute of Technology", "short_name": "GTBIT", "city": "Delhi", "address": "Rajouri Garden, New Delhi", "logo_url": "", "active": True},
    {"name": "Dr Akhilesh Das Gupta Institute of Technology", "short_name": "ADGITM", "city": "Delhi", "address": "Shastri Park, New Delhi", "logo_url": "", "active": True},
    {"name": "HMR Institute of Technology and Management", "short_name": "HMRITM", "city": "Delhi", "address": "Hamidpur, Delhi", "logo_url": "", "active": True},
    {"name": "Jagannath International Management School", "short_name": "JIMS", "city": "Delhi", "address": "Vasant Kunj, New Delhi", "logo_url": "", "active": True},
    {"name": "Tecnia Institute of Advanced Studies", "short_name": "TIAS", "city": "Delhi", "address": "Madhuban Chowk, Rohini, Delhi", "logo_url": "", "active": True},
    {"name": "Banarsidas Chandiwala Institute of Information Technology", "short_name": "BCIIT", "city": "Delhi", "address": "Kalkaji, New Delhi", "logo_url": "", "active": True},
    {"name": "Vivekananda Institute of Professional Studies", "short_name": "VIPS", "city": "Delhi", "address": "Pitampura, New Delhi", "logo_url": "", "active": True},
    {"name": "Rukmini Devi Institute of Advanced Studies", "short_name": "RDIAS", "city": "Delhi", "address": "Madhuban Chowk, Rohini, Delhi", "logo_url": "", "active": True},
    {"name": "Trinity Institute of Professional Studies", "short_name": "TIPS", "city": "Delhi", "address": "Sector 9, Dwarka, New Delhi", "logo_url": "", "active": True},

    # ---- Mathura / Vrindavan (11) ----
    {"name": "GLA University Mathura", "short_name": "GLA", "city": "Mathura", "address": "NH-2, Chaumuhan, Mathura", "logo_url": "", "active": True},
    {"name": "Sanskriti University Mathura", "short_name": "Sanskriti", "city": "Mathura", "address": "Chhata, NH-19, Mathura", "logo_url": "", "active": True},
    {"name": "KD Dental College and Hospital", "short_name": "KDDCH", "city": "Mathura", "address": "NH-2, Akbarpur, Mathura", "logo_url": "", "active": True},
    {"name": "BSA College of Engineering and Technology", "short_name": "BSACET", "city": "Mathura", "address": "Near New Bus Stand, Mathura", "logo_url": "", "active": True},
    {"name": "GL Bajaj Group of Institutions Mathura", "short_name": "GLB Mathura", "city": "Mathura", "address": "NH-2, Akbarpur, Mathura", "logo_url": "", "active": True},
    {"name": "Rajiv Academy for Technology and Management", "short_name": "RATM", "city": "Mathura", "address": "NH-2, Chhatikara, Mathura", "logo_url": "", "active": True},
    {"name": "Hindustan College of Science and Technology", "short_name": "HCST", "city": "Mathura", "address": "NH-2, Farah, Mathura", "logo_url": "", "active": True},
    {"name": "Hindustan Institute of Management and Computer Studies", "short_name": "HIMCS", "city": "Mathura", "address": "NH-2, Farah, Mathura", "logo_url": "", "active": True},
    {"name": "Amar Nath Girls Degree College", "short_name": "ANGDC", "city": "Mathura", "address": "Krishna Nagar, Mathura", "logo_url": "", "active": True},
    {"name": "Babu Shivnath Agrawal College", "short_name": "BSAC", "city": "Mathura", "address": "Near Bhuteshwar, Mathura", "logo_url": "", "active": True},
    {"name": "Sri Ji Baba Institute of Professional Studies", "short_name": "SJBIPS", "city": "Mathura", "address": "Goverdhan Road, Mathura", "logo_url": "", "active": True},

    # ---- Agra (11) ----
    {"name": "Anand Engineering College", "short_name": "AEC", "city": "Agra", "address": "NH-2, Keetham, Agra", "logo_url": "", "active": True},
    {"name": "Raja Balwant Singh Engineering Technical Campus", "short_name": "RBSETC", "city": "Agra", "address": "Bichpuri, Agra", "logo_url": "", "active": True},
    {"name": "Agra College", "short_name": "Agra College", "city": "Agra", "address": "MG Road, Agra", "logo_url": "", "active": True},
    {"name": "St Johns College Agra", "short_name": "St. Johns", "city": "Agra", "address": "Civil Lines, Agra", "logo_url": "", "active": True},
    {"name": "Eshan College of Engineering", "short_name": "ECE", "city": "Agra", "address": "NH-2, Farah Road, Agra", "logo_url": "", "active": True},
    {"name": "Khandari Engineering College", "short_name": "IET Khandari", "city": "Agra", "address": "Khandari Campus, Agra", "logo_url": "", "active": True},
    {"name": "Brijlal Biyani Engineering Institute Agra", "short_name": "BBEI", "city": "Agra", "address": "Sikandra Road, Agra", "logo_url": "", "active": True},
    {"name": "KP Engineering College", "short_name": "KPEC", "city": "Agra", "address": "NH-2, Etmadpur, Agra", "logo_url": "", "active": True},
    {"name": "Sharda Group Anand Campus", "short_name": "SGEI Agra", "city": "Agra", "address": "Keetham, Agra", "logo_url": "", "active": True},
    {"name": "Uttam Institute of Technology and Management", "short_name": "UITM", "city": "Agra", "address": "Runakta, Agra", "logo_url": "", "active": True},
    {"name": "Dr MPS Memorial College of Business Studies", "short_name": "MPS", "city": "Agra", "address": "Sikandra, Agra", "logo_url": "", "active": True},

    # ---- Ghaziabad (10) ----
    {"name": "ABES Engineering College", "short_name": "ABESEC", "city": "Ghaziabad", "address": "NH-24, Crossing Republik, Ghaziabad", "logo_url": "", "active": True},
    {"name": "KIET Group of Institutions", "short_name": "KIET", "city": "Ghaziabad", "address": "Delhi-NCR, Meerut Road, Ghaziabad", "logo_url": "", "active": True},
    {"name": "Ajay Kumar Garg Engineering College", "short_name": "AKGEC", "city": "Ghaziabad", "address": "NH-24, Adhyatmik Nagar, Ghaziabad", "logo_url": "", "active": True},
    {"name": "IMS Engineering College", "short_name": "IMSEC", "city": "Ghaziabad", "address": "NH-24, Adhyatmik Nagar, Ghaziabad", "logo_url": "", "active": True},
    {"name": "RKGIT Ghaziabad", "short_name": "RKGIT", "city": "Ghaziabad", "address": "5th KM Stone, Delhi-Meerut Road, Ghaziabad", "logo_url": "", "active": True},
    {"name": "Raj Kumar Goel Institute of Technology for Women", "short_name": "RKGITW", "city": "Ghaziabad", "address": "Delhi-Meerut Road, Ghaziabad", "logo_url": "", "active": True},
    {"name": "HR Institute of Technology", "short_name": "HRIT", "city": "Ghaziabad", "address": "Duhai, Delhi-Meerut Road, Ghaziabad", "logo_url": "", "active": True},
    {"name": "ABES Institute of Technology", "short_name": "ABESIT", "city": "Ghaziabad", "address": "Crossing Republik, NH-24, Ghaziabad", "logo_url": "", "active": True},
    {"name": "Ideal Institute of Technology", "short_name": "IIT GZB", "city": "Ghaziabad", "address": "Govindpuram, Ghaziabad", "logo_url": "", "active": True},
    {"name": "Hi-Tech Institute of Engineering and Technology", "short_name": "HIET", "city": "Ghaziabad", "address": "NH-24, Dasna, Ghaziabad", "logo_url": "", "active": True},

    # ---- Meerut (8) ----
    {"name": "MIET Meerut", "short_name": "MIET", "city": "Meerut", "address": "NH-58, Baghpat Bypass, Meerut", "logo_url": "", "active": True},
    {"name": "IIMT University Meerut", "short_name": "IIMT Meerut", "city": "Meerut", "address": "O Pocket, Ganga Nagar, Meerut", "logo_url": "", "active": True},
    {"name": "Subharti Institute of Technology and Engineering", "short_name": "SITE", "city": "Meerut", "address": "Subhartipuram, NH-58, Meerut", "logo_url": "", "active": True},
    {"name": "Bharat Institute of Technology", "short_name": "BIT Meerut", "city": "Meerut", "address": "Partapur Bypass, Meerut", "logo_url": "", "active": True},
    {"name": "Dewan VS Institute of Engineering and Technology", "short_name": "DVSIET", "city": "Meerut", "address": "NH-58, Bypass Road, Meerut", "logo_url": "", "active": True},
    {"name": "Vidya College of Engineering", "short_name": "VCE", "city": "Meerut", "address": "Baghpat Road, Meerut", "logo_url": "", "active": True},
    {"name": "Shri Ram Group of Colleges Muzaffarnagar", "short_name": "SRGC", "city": "Muzaffarnagar", "address": "Parikrama Marg, Muzaffarnagar", "logo_url": "", "active": True},
    {"name": "Shobhit University Meerut", "short_name": "Shobhit", "city": "Meerut", "address": "NH-58, Modipuram, Meerut", "logo_url": "", "active": True},

    # ---- Lucknow (9) ----
    {"name": "Babu Banarasi Das University", "short_name": "BBDU", "city": "Lucknow", "address": "Faizabad Road, Lucknow", "logo_url": "", "active": True},
    {"name": "Integral University Lucknow", "short_name": "Integral", "city": "Lucknow", "address": "Kursi Road, Lucknow", "logo_url": "", "active": True},
    {"name": "Shri Ramswaroop Memorial University", "short_name": "SRMU", "city": "Lucknow", "address": "Deva Road, Lucknow", "logo_url": "", "active": True},
    {"name": "Bansal Institute of Engineering and Technology", "short_name": "BIET", "city": "Lucknow", "address": "Sitapur Road, Lucknow", "logo_url": "", "active": True},
    {"name": "RR Institute of Modern Technology", "short_name": "RRIMT", "city": "Lucknow", "address": "Sitapur Road, Bakshi Ka Talab, Lucknow", "logo_url": "", "active": True},
    {"name": "Goel Institute of Technology and Management", "short_name": "GITM", "city": "Lucknow", "address": "Faizabad Road, Lucknow", "logo_url": "", "active": True},
    {"name": "SR Institute of Management and Technology", "short_name": "SRIMT", "city": "Lucknow", "address": "NH-24, Sitapur Road, Lucknow", "logo_url": "", "active": True},
    {"name": "Azad Institute of Engineering and Technology", "short_name": "AIET", "city": "Lucknow", "address": "Bijnor Road, Lucknow", "logo_url": "", "active": True},
    {"name": "Amity University Lucknow Campus", "short_name": "Amity LKO", "city": "Lucknow", "address": "Malhaur, Gomti Nagar Ext., Lucknow", "logo_url": "", "active": True},

    # ---- Kanpur, Prayagraj, Varanasi, Bareilly, Aligarh (13) ----
    {"name": "PSIT Kanpur", "short_name": "PSIT", "city": "Kanpur", "address": "NH-2, Bhauti, Kanpur", "logo_url": "", "active": True},
    {"name": "Axis Colleges Kanpur", "short_name": "Axis", "city": "Kanpur", "address": "Rooma, NH-2, Kanpur", "logo_url": "", "active": True},
    {"name": "Rama University Kanpur", "short_name": "Rama Univ", "city": "Kanpur", "address": "Mandhana, Kanpur", "logo_url": "", "active": True},
    {"name": "Allenhouse Institute of Technology", "short_name": "AIT Kanpur", "city": "Kanpur", "address": "Rooma, Kanpur", "logo_url": "", "active": True},
    {"name": "United College of Engineering and Research Prayagraj", "short_name": "UCER PRY", "city": "Prayagraj", "address": "Naini, Prayagraj", "logo_url": "", "active": True},
    {"name": "Shambhunath Institute of Engineering and Technology", "short_name": "SIET PRY", "city": "Prayagraj", "address": "Jhalwa, Prayagraj", "logo_url": "", "active": True},
    {"name": "BBS College of Engineering and Technology", "short_name": "BBSCET", "city": "Prayagraj", "address": "Phaphamau, Prayagraj", "logo_url": "", "active": True},
    {"name": "Ashoka Institute of Technology and Management", "short_name": "AITM VNS", "city": "Varanasi", "address": "Paharia, Sarnath, Varanasi", "logo_url": "", "active": True},
    {"name": "SMS Varanasi", "short_name": "SMS VNS", "city": "Varanasi", "address": "Khushipur, NH-2, Varanasi", "logo_url": "", "active": True},
    {"name": "Kashi Institute of Technology", "short_name": "KIT VNS", "city": "Varanasi", "address": "Mirzamurad, Varanasi", "logo_url": "", "active": True},
    {"name": "Invertis University Bareilly", "short_name": "Invertis", "city": "Bareilly", "address": "NH-24, Bareilly", "logo_url": "", "active": True},
    {"name": "Future Institute of Engineering and Technology", "short_name": "FIET", "city": "Bareilly", "address": "Faridpur, Bareilly", "logo_url": "", "active": True},
    {"name": "Aligarh College of Engineering and Technology", "short_name": "ACET", "city": "Aligarh", "address": "Mathura Road, Aligarh", "logo_url": "", "active": True},

    # ---- Delhi / NCR Additional (10) ----
    {"name": "Northern India Engineering College", "short_name": "NIEC", "city": "Delhi", "address": "Shastri Park, New Delhi", "logo_url": "", "active": True},
    {"name": "Delhi Technical Campus Greater Noida", "short_name": "DTC", "city": "Delhi", "address": "Knowledge Park III, Greater Noida", "logo_url": "", "active": True},
    {"name": "Fairfield Institute of Management and Technology", "short_name": "FIMT", "city": "Delhi", "address": "Kapashera, New Delhi", "logo_url": "", "active": True},
    {"name": "Institute of Innovation in Technology and Management", "short_name": "IITM Janakpuri", "city": "Delhi", "address": "D-29, Institutional Area, Janakpuri, Delhi", "logo_url": "", "active": True},
    {"name": "Kasturi Ram College of Higher Education", "short_name": "KRCHE", "city": "Delhi", "address": "Narela, Delhi", "logo_url": "", "active": True},
    {"name": "Gitarattan International Business School", "short_name": "GIBS", "city": "Delhi", "address": "Sector 14, Rohini, Delhi", "logo_url": "", "active": True},
    {"name": "Chanderprabhu Jain College of Higher Studies", "short_name": "CPJ", "city": "Delhi", "address": "Narela, New Delhi", "logo_url": "", "active": True},
    {"name": "Maharaja Agrasen Institute of Management Studies", "short_name": "MAIMS", "city": "Delhi", "address": "Sector 22, Rohini, Delhi", "logo_url": "", "active": True},
    {"name": "Lingayas Vidyapeeth", "short_name": "Lingayas", "city": "Delhi", "address": "Nachauli, Faridabad Border, NCR", "logo_url": "", "active": True},
    {"name": "Manav Rachna International Institute", "short_name": "MRIIRS", "city": "Delhi", "address": "Sector 43, Surajkund Road, NCR", "logo_url": "", "active": True},
]


# Real food shops near colleges gathered from Google Search / Maps data
SAMPLE_SHOPS = [
    # ---- GLA University Mathura ----
    {
        "college_name": "GLA University Mathura",
        "name": "Gottlich - Pizzeria & Cafe",
        "cuisines": "Pizza, Fast Food, Cafe",
        "address": "Near GLA University Gate, NH-19, Chaumuhan, Mathura",
        "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 10,
        "prep_time": "20 min",
        "offer": "10% off on pizzas",
        "is_open": True,
    },
    {
        "college_name": "GLA University Mathura",
        "name": "Rolls Nation",
        "cuisines": "Rolls, Wraps, Fast Food",
        "address": "Outside GLA University, NH-19, Chaumuhan, Mathura",
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 0,
        "prep_time": "15 min",
        "offer": "Free delivery on 2+ rolls",
        "is_open": True,
    },
    {
        "college_name": "GLA University Mathura",
        "name": "The Basement Cafe",
        "cuisines": "Coffee, Snacks, Fast Food",
        "address": "NH-19, Near GLA University, Mathura",
        "image_url": "https://images.unsplash.com/photo-1511920170033-f8396924c348?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 10,
        "prep_time": "15 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "GLA University Mathura",
        "name": "Costa Coffee (Devyani Food Street)",
        "cuisines": "Coffee, Shakes, Bakery",
        "address": "Devyani Food Street, Ajhai Kalan, Mathura",
        "image_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=800&q=80",
        "rating": 4.6,
        "delivery_fee": 20,
        "prep_time": "18 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "GLA University Mathura",
        "name": "Yuva Cafe And Mess",
        "cuisines": "Tiffin, North Indian, Snacks",
        "address": "Behind GLA University, Chaumuhan, Mathura",
        "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=800&q=80",
        "rating": 4.2,
        "delivery_fee": 0,
        "prep_time": "20 min",
        "offer": "Student thali combo",
        "is_open": True,
    },
    {
        "college_name": "GLA University Mathura",
        "name": "Lov Latte Cafe",
        "cuisines": "Cafe, Coffee, Burgers",
        "address": "Near GLA University, Chaumuhan, Mathura",
        "image_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 10,
        "prep_time": "22 min",
        "offer": "",
        "is_open": False,
    },
    {
        "college_name": "GLA University Mathura",
        "name": "The Chai World",
        "cuisines": "Chai, Maggi, Snacks",
        "address": "Near GLA Main Gate, Chaumuhan, Mathura",
        "image_url": "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 0,
        "prep_time": "10 min",
        "offer": "Bun Maska ₹15 with 2 chai",
        "is_open": True,
    },

    # ---- Galgotias College of Engineering and Technology (Greater Noida) ----
    {
        "college_name": "Galgotias College of Engineering and Technology",
        "name": "The Indrawaram Cafe",
        "cuisines": "South Indian, Dosa, Filter Coffee",
        "address": "Knowledge Park II, Greater Noida",
        "image_url": "https://images.unsplash.com/photo-1630383249896-424e482df921?auto=format&fit=crop&w=800&q=80",
        "rating": 4.6,
        "delivery_fee": 15,
        "prep_time": "20 min",
        "offer": "15% off South Indian combo",
        "is_open": True,
    },
    {
        "college_name": "Galgotias College of Engineering and Technology",
        "name": "Chaayos Cafe",
        "cuisines": "Chai, Snacks, Sandwiches",
        "address": "Expo Plaza, Knowledge Park II, Greater Noida",
        "image_url": "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 10,
        "prep_time": "15 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "Galgotias College of Engineering and Technology",
        "name": "D'Wood Cafe",
        "cuisines": "Cafe, Pizza, Chinese, Shakes",
        "address": "Jagat Farm, Near GM Mall, Greater Noida",
        "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 15,
        "prep_time": "25 min",
        "offer": "Group combo offer",
        "is_open": True,
    },
    {
        "college_name": "Galgotias College of Engineering and Technology",
        "name": "Modi Bakers",
        "cuisines": "Bakery, Cake, Patties, Snacks",
        "address": "Jagat Farm Market, Gamma 1, Greater Noida",
        "image_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 10,
        "prep_time": "15 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "Galgotias College of Engineering and Technology",
        "name": "Taste of Delli",
        "cuisines": "North Indian, Rolls, Fast Food",
        "address": "Alpha Commercial Belt, Greater Noida",
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 10,
        "prep_time": "22 min",
        "offer": "10% off above ₹199",
        "is_open": True,
    },
    {
        "college_name": "Galgotias College of Engineering and Technology",
        "name": "Kaffe 20.21",
        "cuisines": "Coffee, Shakes, Burgers",
        "address": "Knowledge Park II, Greater Noida",
        "image_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=800&q=80",
        "rating": 4.2,
        "delivery_fee": 0,
        "prep_time": "18 min",
        "offer": "",
        "is_open": False,
    },

    # ---- JSS Academy of Technical Education (Sector 62, Noida) ----
    {
        "college_name": "JSS Academy of Technical Education",
        "name": "The Black Coffee Cafe",
        "cuisines": "Coffee, Burgers, Continental",
        "address": "i-Thum Tower, Sector 62, Noida",
        "image_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=800&q=80",
        "rating": 4.6,
        "delivery_fee": 15,
        "prep_time": "20 min",
        "offer": "Open late night",
        "is_open": True,
    },
    {
        "college_name": "JSS Academy of Technical Education",
        "name": "The Yellow Bowl",
        "cuisines": "Rolls, Momos, Noodles, Fast Food",
        "address": "Near Bank of Maharashtra, B Block, Sector 62, Noida",
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 0,
        "prep_time": "15 min",
        "offer": "Student bestseller",
        "is_open": True,
    },
    {
        "college_name": "JSS Academy of Technical Education",
        "name": "Barista (Stellar IT Park)",
        "cuisines": "Coffee, Bakery, Snacks",
        "address": "Stellar IT Park, Sector 62, Noida",
        "image_url": "https://images.unsplash.com/photo-1511920170033-f8396924c348?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 15,
        "prep_time": "15 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "JSS Academy of Technical Education",
        "name": "Pind Balluchi",
        "cuisines": "North Indian, Biryani, Mughlai",
        "address": "Sector 62/63 Border, Noida",
        "image_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 20,
        "prep_time": "30 min",
        "offer": "15% off first order",
        "is_open": True,
    },
    {
        "college_name": "JSS Academy of Technical Education",
        "name": "Durgesh Chaat & Rolls",
        "cuisines": "Chaat, Snacks, Rolls",
        "address": "C-Block Market, Near Tot Mall, Sector 62, Noida",
        "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=800&q=80",
        "rating": 4.2,
        "delivery_fee": 0,
        "prep_time": "12 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "JSS Academy of Technical Education",
        "name": "Bakes 'N' Cakes",
        "cuisines": "Cake, Bakery, Desserts",
        "address": "Sector 62 Market, Noida",
        "image_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 10,
        "prep_time": "20 min",
        "offer": "",
        "is_open": False,
    },

    # ---- Maharaja Agrasen Institute of Technology (Rohini, Delhi) ----
    {
        "college_name": "Maharaja Agrasen Institute of Technology",
        "name": "Pro Bite",
        "cuisines": "Momos, Continental, Shakes, Fast Food",
        "address": "Pocket 5, Sector 22, Rohini, Delhi",
        "image_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 0,
        "prep_time": "15 min",
        "offer": "Popular near MAIT gate",
        "is_open": True,
    },
    {
        "college_name": "Maharaja Agrasen Institute of Technology",
        "name": "Gabbar Cafe",
        "cuisines": "Cafe, Pizza, Fast Food, Coffee",
        "address": "Jain Nagar, Sector 22, Rohini, Delhi",
        "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 10,
        "prep_time": "20 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "Maharaja Agrasen Institute of Technology",
        "name": "ACR Cafe",
        "cuisines": "Cafe, Burgers, Shakes, Snacks",
        "address": "Sector 22 Outskirts, Rohini, Delhi",
        "image_url": "https://images.unsplash.com/photo-1511920170033-f8396924c348?auto=format&fit=crop&w=800&q=80",
        "rating": 4.2,
        "delivery_fee": 10,
        "prep_time": "18 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "Maharaja Agrasen Institute of Technology",
        "name": "Cafe Fortress",
        "cuisines": "Coffee, Chinese, Fast Food",
        "address": "Near Sector 22, Rohini, Delhi",
        "image_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=800&q=80",
        "rating": 4.1,
        "delivery_fee": 10,
        "prep_time": "22 min",
        "offer": "",
        "is_open": False,
    },
    {
        "college_name": "Maharaja Agrasen Institute of Technology",
        "name": "Uncle's Sip & Bite",
        "cuisines": "Shakes, Sandwiches, Rolls, Fast Food",
        "address": "Prashant Vihar, Sector 14, Rohini, Delhi",
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.6,
        "delivery_fee": 15,
        "prep_time": "25 min",
        "offer": "10% off shakes",
        "is_open": True,
    },
    {
        "college_name": "Maharaja Agrasen Institute of Technology",
        "name": "The Chocolate Villa",
        "cuisines": "Cake, Desserts, Cafe",
        "address": "DC Chowk, Sector 9, Rohini, Delhi",
        "image_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 20,
        "prep_time": "25 min",
        "offer": "",
        "is_open": True,
    },

    # ---- KIET Group of Institutions (Ghaziabad) ----
    {
        "college_name": "KIET Group of Institutions",
        "name": "Pakwan Restaurant",
        "cuisines": "North Indian, Mughlai, Biryani",
        "address": "Opposite KIET Campus, Shivam Vihar Colony, Asalat Nagar",
        "image_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 10,
        "prep_time": "22 min",
        "offer": "10% off family meals",
        "is_open": True,
    },
    {
        "college_name": "KIET Group of Institutions",
        "name": "Broski Cafe and Restaurant",
        "cuisines": "Cafe, Pizza, Fast Food, Coffee",
        "address": "Near KIET Main Gate, NH-58, Ghaziabad",
        "image_url": "https://images.unsplash.com/photo-1511920170033-f8396924c348?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 0,
        "prep_time": "18 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "KIET Group of Institutions",
        "name": "Veer Ji Malai Chaap Wale",
        "cuisines": "Chaap, Rolls, North Indian",
        "address": "Railway Road, New Defence Colony, Muradnagar",
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.6,
        "delivery_fee": 10,
        "prep_time": "20 min",
        "offer": "Bestseller chaap rolls",
        "is_open": True,
    },
    {
        "college_name": "KIET Group of Institutions",
        "name": "Rom's Pizza",
        "cuisines": "Pizza, Burgers, Fast Food",
        "address": "Muradnagar, NH-58, Ghaziabad",
        "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 10,
        "prep_time": "20 min",
        "offer": "Buy 1 Get 1 on medium",
        "is_open": True,
    },
    {
        "college_name": "KIET Group of Institutions",
        "name": "KIET Amul Parlor & Cafe",
        "cuisines": "Snacks, Chai, Shakes, South Indian",
        "address": "KIET Campus Gate, Asalat Nagar, Ghaziabad",
        "image_url": "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.2,
        "delivery_fee": 0,
        "prep_time": "10 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "KIET Group of Institutions",
        "name": "Zoca Diner",
        "cuisines": "Continental, Burgers, Cafe",
        "address": "RDC, Raj Nagar, Ghaziabad",
        "image_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 20,
        "prep_time": "28 min",
        "offer": "",
        "is_open": False,
    },

    # ---- MIET Meerut ----
    {
        "college_name": "MIET Meerut",
        "name": "Meera's Bistro 2.0",
        "cuisines": "Cafe, Pizza, Chaat, Shakes",
        "address": "NH-58 Bypass, Near MIET, Meerut",
        "image_url": "https://images.unsplash.com/photo-1511920170033-f8396924c348?auto=format&fit=crop&w=800&q=80",
        "rating": 4.6,
        "delivery_fee": 15,
        "prep_time": "22 min",
        "offer": "Student hangout favorite",
        "is_open": True,
    },
    {
        "college_name": "MIET Meerut",
        "name": "Mom's Cafe",
        "cuisines": "Momos, Chinese, Fast Food, Snacks",
        "address": "Near MIET Campus, NH-58, Meerut",
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=800&q=80",
        "rating": 4.4,
        "delivery_fee": 0,
        "prep_time": "15 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "MIET Meerut",
        "name": "Hukum The Family Restaurant",
        "cuisines": "North Indian, Thali, Tiffin",
        "address": "Baghpat Bypass Intersection, NH-58, Meerut",
        "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=800&q=80",
        "rating": 4.5,
        "delivery_fee": 10,
        "prep_time": "25 min",
        "offer": "10% off lunch thali",
        "is_open": True,
    },
    {
        "college_name": "MIET Meerut",
        "name": "The Kalam Restaurant",
        "cuisines": "North Indian, Biryani, Mughlai",
        "address": "Bhola Crossroads, Baghpat Road, Meerut",
        "image_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 10,
        "prep_time": "25 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "MIET Meerut",
        "name": "Brew & Bites Cafe",
        "cuisines": "Coffee, Burgers, Fast Food",
        "address": "Bypass Baghpat Road, Meerut",
        "image_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=800&q=80",
        "rating": 4.2,
        "delivery_fee": 10,
        "prep_time": "18 min",
        "offer": "",
        "is_open": True,
    },
    {
        "college_name": "MIET Meerut",
        "name": "Lord Kulcha",
        "cuisines": "Kulcha, North Indian, Tiffin",
        "address": "Vedvyaspuri, NH-58, Meerut",
        "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=800&q=80",
        "rating": 4.3,
        "delivery_fee": 0,
        "prep_time": "20 min",
        "offer": "",
        "is_open": False,
    },
]


def seed_colleges():
    existing_names = {row[0] for row in db.session.query(College.name).all()}
    added = 0
    for data in SAMPLE_COLLEGES:
        if data["name"] not in existing_names:
            db.session.add(College(**data))
            added += 1
    if added:
        db.session.commit()


def seed_shops():
    colleges_by_name = {c.name: c.id for c in College.query.all()}
    existing = {(s.college_id, s.name) for s in db.session.query(Shop.college_id, Shop.name).all()}
    added = 0
    for data in SAMPLE_SHOPS:
        college_id = colleges_by_name.get(data["college_name"])
        if not college_id:
            continue
        key = (college_id, data["name"])
        if key not in existing:
            shop_data = {k: v for k, v in data.items() if k != "college_name"}
            db.session.add(Shop(college_id=college_id, **shop_data))
            existing.add(key)
            added += 1
    if added:
        db.session.commit()


MENU_TEMPLATES = {
    "pizza": [
        {
            "name": "Margherita Cheese Burst",
            "description": "Classic mozzarella, tangy tomato sauce, and fresh basil on a hand-tossed crust.",
            "price": 179,
            "is_veg": True,
            "tag": "BESTSELLER",
            "category": "Bestsellers",
            "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Farmhouse Loaded Pizza",
            "description": "Capsicum, sweet corn, onions, olives, and extra cheese baked golden.",
            "price": 229,
            "is_veg": True,
            "tag": "DAILY SPECIAL",
            "category": "Specials",
            "image_url": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Garlic Bread & Dip Combo",
            "description": "Toasted garlic breadsticks stuffed with herbs and served with cheesy dip.",
            "price": 119,
            "is_veg": True,
            "tag": "",
            "category": "Combos",
            "image_url": "https://images.unsplash.com/photo-1619535860434-ba1d8fa12536?auto=format&fit=crop&w=400&q=80",
        },
    ],
    "rolls": [
        {
            "name": "Double Paneer Tikka Roll",
            "description": "Smoky grilled paneer cubes wrapped in soft flaky paratha with mint chutney.",
            "price": 120,
            "is_veg": True,
            "tag": "BESTSELLER",
            "category": "Bestsellers",
            "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Crispy Veg Momos (8 pcs)",
            "description": "Crunchy golden momos served with spicy red chutney and creamy mayo.",
            "price": 90,
            "is_veg": True,
            "tag": "DAILY SPECIAL",
            "category": "Specials",
            "image_url": "https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Chicken Egg Kathi Roll",
            "description": "Spiced chicken tikka tossed with onions, lemon, and egg-coated paratha.",
            "price": 140,
            "is_veg": False,
            "tag": "",
            "category": "Combos",
            "image_url": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?auto=format&fit=crop&w=400&q=80",
        },
    ],
    "cafe": [
        {
            "name": "Adrak Elaichi Kulhad Chai (2 cups)",
            "description": "Freshly brewed spiced campus chai served piping hot with crispy rusks.",
            "price": 60,
            "is_veg": True,
            "tag": "BESTSELLER",
            "category": "Bestsellers",
            "image_url": "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Cold Coffee with Ice Cream",
            "description": "Thick chocolate-dusted cold coffee blended creamy with a vanilla scoop.",
            "price": 110,
            "is_veg": True,
            "tag": "DAILY SPECIAL",
            "category": "Specials",
            "image_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Dutch Truffle Pastry",
            "description": "Rich layered dark chocolate sponge with silky ganache frosting.",
            "price": 85,
            "is_veg": True,
            "tag": "",
            "category": "Combos",
            "image_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=400&q=80",
        },
    ],
    "south_indian": [
        {
            "name": "Masala Dosa with Sambar",
            "description": "Crispy golden crepe stuffed with spiced potato masala, coconut & tomato chutney.",
            "price": 110,
            "is_veg": True,
            "tag": "BESTSELLER",
            "category": "Bestsellers",
            "image_url": "https://images.unsplash.com/photo-1630383249896-424e482df921?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Idli Sambar Plate (3 pcs)",
            "description": "Soft steamed rice cakes dipped in aromatic drumstick sambar.",
            "price": 80,
            "is_veg": True,
            "tag": "DAILY SPECIAL",
            "category": "Specials",
            "image_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Filter Coffee & Vada Combo",
            "description": "Authentic frothy South Indian filter coffee paired with crispy medu vada.",
            "price": 65,
            "is_veg": True,
            "tag": "",
            "category": "Combos",
            "image_url": "https://images.unsplash.com/photo-1511920170033-f8396924c348?auto=format&fit=crop&w=400&q=80",
        },
    ],
    "burger": [
        {
            "name": "Crispy Aloo Tikki Burger",
            "description": "Spiced potato patty, crisp lettuce, onion rings, and tangy house sauce.",
            "price": 79,
            "is_veg": True,
            "tag": "BESTSELLER",
            "category": "Bestsellers",
            "image_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Peri Peri Cheese Fries",
            "description": "Golden crispy fries tossed in peri peri spice and warm cheddar drizzle.",
            "price": 99,
            "is_veg": True,
            "tag": "DAILY SPECIAL",
            "category": "Specials",
            "image_url": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Classic Burger & Shake Combo",
            "description": "Double veggie burger paired with chilled Oreo chocolate shake.",
            "price": 179,
            "is_veg": True,
            "tag": "",
            "category": "Combos",
            "image_url": "https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=400&q=80",
        },
    ],
    "biryani": [
        {
            "name": "Hyderabadi Veg Dum Biryani",
            "description": "Fragrant basmati rice slow-cooked with saffron, veggies, and mint raita.",
            "price": 159,
            "is_veg": True,
            "tag": "BESTSELLER",
            "category": "Bestsellers",
            "image_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Chicken Dum Biryani (Full)",
            "description": "Tender marinated chicken layered with spiced long-grain basmati rice.",
            "price": 199,
            "is_veg": False,
            "tag": "DAILY SPECIAL",
            "category": "Specials",
            "image_url": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Dal Makhani & Naan Combo",
            "description": "Slow-simmered creamy black dal served with 2 buttery garlic naans.",
            "price": 169,
            "is_veg": True,
            "tag": "",
            "category": "Combos",
            "image_url": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=400&q=80",
        },
    ],
    "north_indian": [
        {
            "name": "Homestyle Student Thali",
            "description": "4 soft phulkas, seasonal sabzi, dal tadka, jeera rice, salad & pickle.",
            "price": 110,
            "is_veg": True,
            "tag": "DAILY SPECIAL",
            "category": "Specials",
            "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Paneer Butter Masala Bowl",
            "description": "Creamy tomato-cashew gravy with soft cottage cheese and jeera rice.",
            "price": 130,
            "is_veg": True,
            "tag": "BESTSELLER",
            "category": "Bestsellers",
            "image_url": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=400&q=80",
        },
        {
            "name": "Rajma Chawal Comfort Box",
            "description": "Slow-simmered Kashmiri rajma served with steamed basmati rice.",
            "price": 105,
            "is_veg": True,
            "tag": "",
            "category": "Combos",
            "image_url": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=400&q=80",
        },
    ],
}


def _pick_menu_template(cuisines):
    c = (cuisines or "").lower()
    if "pizza" in c:
        return MENU_TEMPLATES["pizza"]
    if "roll" in c or "momo" in c or "chaap" in c:
        return MENU_TEMPLATES["rolls"]
    if "south indian" in c or "dosa" in c:
        return MENU_TEMPLATES["south_indian"]
    if "biryani" in c or "mughlai" in c:
        return MENU_TEMPLATES["biryani"]
    if "burger" in c:
        return MENU_TEMPLATES["burger"]
    if "chai" in c or "coffee" in c or "bakery" in c or "cake" in c:
        return MENU_TEMPLATES["cafe"]
    return MENU_TEMPLATES["north_indian"]


def seed_menu_items():
    shops = Shop.query.all()
    existing = {
        (m.shop_id, m.name)
        for m in db.session.query(MenuItem.shop_id, MenuItem.name).all()
    }
    added = 0
    for shop in shops:
        items = _pick_menu_template(shop.cuisines)
        # Small deterministic price offset per shop so menus feel distinct
        offset = ((shop.id % 4) - 1) * 5
        for item in items:
            key = (shop.id, item["name"])
            if key not in existing:
                db.session.add(
                    MenuItem(
                        shop_id=shop.id,
                        name=item["name"],
                        description=item["description"],
                        price=max(40, item["price"] + offset),
                        is_veg=item["is_veg"],
                        tag=item["tag"],
                        category=item["category"],
                        image_url=item["image_url"],
                        available=True,
                    )
                )
                existing.add(key)
                added += 1
    if added:
        db.session.commit()
