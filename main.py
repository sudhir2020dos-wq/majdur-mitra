# -*- coding: utf-8 -*-
import os
import urllib.parse
from flask import Flask, request, jsonify, render_template_string
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# --- सुरक्षा और डेटाबेस सेटिंग्स ---
app.config['SECRET_KEY'] = 'MadanpurMazdoorMitraSecureKey2026!#'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mazdoor_mitra_database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- आपके द्वारा दिए गए सुरक्षित नंबर ---
ADMIN_WHATSAPP = "917070872451"   # व्हाट्सएप मैसेज इस नंबर पर आएंगे
PAYMENT_UPI_ID = "9801249547@upi" # ₹20 का पेमेंट इस UPI आईडी पर आएगा

# मदनपुर प्रखंड की पंचायतें
PANCHAYATS = ["Madanpur", "War", "Pirwan", "Upperi", "Chandragarh", "Khiri", "Berhani", "Ghatrain"]

# मजदूरों के सभी प्रकार (जो आपने बताए)
LABOUR_TYPES = [
    "मिस्त्री (Mistri)",
    "धान रोपने वाला मजदूर",
    "धान काटने वाला मजदूर",
    "कुट्टी काटने वाला मजदूर",
    "सफाई करने वाला मजदूर",
    "पेंटिंग करने वाला मजदूर",
    "विविध मजदूर (Miscellaneous)"
]

# --- डेटाबेस टेबल स्ट्रक्चर (मजदूर कानून के नियमों के साथ) ---
class Mazdoor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), unique=True, nullable=False) # यह जनता से छुपा रहेगा
    panchayat = db.Column(db.String(50), nullable=False)
    labour_type = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False) # 18+ उम्र वेरिफिकेशन

# --- फ्रंटएंड डिजाइन (HTML, CSS और JavaScript) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>मजदूर मित्र पोर्टल - मदनपुर प्रखंड</title>
    <style>
        body { font-family: 'Segoe UI', Arial, sans-serif; background-color: #f4f7f6; padding: 20px; color: #333; }
        .main-container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
        h1, h2 { text-align: center; color: #1a365d; }
        .sub-heading { text-align: center; color: #2b6cb0; font-weight: bold; margin-bottom: 25px; }
        .section-box { background: #f9fbfd; padding: 20px; border-radius: 8px; margin-bottom: 25px; border-left: 5px solid #2b6cb0; }
        label { font-weight: bold; display: block; margin: 10px 0 5px; }
        input, select, button { width: 100%; padding: 12px; margin-bottom: 15px; border: 1px solid #cbd5e0; border-radius: 6px; font-size: 16px; }
        button { background-color: #2b6cb0; color: white; border: none; font-weight: bold; cursor: pointer; transition: 0.2s; }
        button:hover { background-color: #1a365d; }
        .btn-pay { background-color: #e53e3e; }
        .btn-pay:hover { background-color: #c53030; }
        .btn-whatsapp { background-color: #25D366; display: none; text-align: center; text-decoration: none; color: white; padding: 12px; border-radius: 6px; font-weight: bold; margin-top: 10px; }
        .btn-whatsapp:hover { background-color: #1ebd59; }
        #map { height: 300px; width: 100%; border-radius: 8px; margin-top: 15px; background: #e2e8f0; }
        .law-text { font-size: 13px; color: #4a5568; background: #edf2f7; padding: 12px; border-radius: 6px; }
    </style>
</head>
<body>

<div class="main-container">
    <h1>👷 मजदूर मित्र पोर्टल</h1>
    <p class="sub-heading">मदनपुर प्रखंड, औरंगाबाद (बिहार) | सुरक्षित डिजिटल गोपनीयता प्रणाली</p>

    <div class="section-box">
        <h2>📋 मजदूर पंजीकरण (Registration)</h2>
        <form id="labourForm">
            <label>मजदूर का पूरा नाम:</label>
            <input type="text" id="mName" placeholder="नाम दर्ज करें" required>

            <label>मोबाइल नंबर (सुरक्षित/डेटाबेस में गुप्त रहेगा):</label>
            <input type="tel" id="mPhone" placeholder="10 अंकों का मोबाइल नंबर" required>

            <label>अपनी पंचायत चुनें:</label>
            <select id="mPanchayat" required>
                <option value="">-- पंचायत चुनें --</option>
                {% for panchayat in panchayats %}
                <option value="{{ panchayat }}">{{ panchayat }}</option>
                {% endfor %}
            </select>

            <label>मजदूर का प्रकार (Work Type):</label>
            <select id="mType" required>
                <option value="">-- कार्य का प्रकार चुनें --</option>
                {% for type in labour_types %}
                <option value="{{ type }}">{{ type }}</option>
                {% endfor %}
            </select>

            <label>उम्र (Age):</label>
            <input type="number" id="mAge" placeholder="न्यूनतम 18 वर्ष आवश्यक" required>

            <div class="law-text">
                <input type="checkbox" id="mConsent" style="width: auto; margin-right: 8px;" required>
                मैं प्रमाणित करता हूँ कि मेरी उम्र 18 वर्ष से अधिक है (कारखाना अधिनियम 1948) एवं मैं मजदूर मुआवजा कानून 1923 के सभी नियमों को स्वीकार करता हूँ।
            </div>
            <br>
            <button type="submit">मजदूर मित्र पोर्टल पर नाम सुरक्षित जोड़ें</button>
        </form>
    </div>

    <div class="section-box" style="border-left-color: #e53e3e;">
        <h2>⚡ मजदूर बुकिंग सिस्टम (फीस: ₹20)</h2>
        <p style="font-size:13px; color:#c53030; margin-bottom:10px;">⚠️ सुरक्षा नियम: बुकिंग के बाद आपका नंबर और मजदूर का नंबर आपस में छुपा रहेगा। सारी बातचीत सीधे एडमिन के माध्यम से पैच की जाएगी।</p>
        
        <form id="bookingForm" onsubmit="event.preventDefault(); startBookingProcess();">
            <label>नियोक्ता/मालिक का नाम:</label>
            <input type="text" id="empName" placeholder="अपना नाम लिखें" required>

            <label>मजदूर कोड ID नंबर:</label>
            <input type="number" id="labourId" placeholder="मजदूर की ID दर्ज करें" required>

            <button type="submit" class="btn-pay">💵 ₹20 का भुगतान लिंक जनरेट करें</button>
        </form>
        
        <a id="payClickLink" href="#" target="_blank" style="display:none; text-align:center; background:#007bff; color:white; padding:12px; border-radius:6px; font-weight:bold; text-decoration:none; margin-bottom:12px; margin-top:10px;">👉 भुगतान करने के लिए यहाँ क्लिक करें (GPay/PhonePe)</a>
        <a id="waClickLink" class="btn-whatsapp" href="#" target="_blank">💬 व्हाट्सएप पर एडमिन को सूचित करें</a>
    </div>

    <div class="section-box" style="border-left-color: #4a5568;">
        <h2>📍 मदनपुर प्रखंड मजदूर लाइव लोकेशन मैप</h2>
        <div id="map"></div>
    </div>
</div>

<script src="https://maps.googleapis.com/maps/api/js?key=YOUR_API_KEY&callback=initMap" async defer></script>
<script>
    let map;
    function initMap() {
        const madanpurCoords = { lat: 24.6611, lng: 84.6111 };
        map = new google.maps.Map(document.getElementById("map"), {
            zoom: 12,
            center: madanpurCoords,
        });

        new google.maps.Marker({
            position: { lat: 24.6650, lng: 84.6150 },
            map: map,
            title: "मजदूर मित्र पोर्टल - सुरक्षित क्षेत्र",
        });
    }

    // मजदूर पंजीकरण को असली बैकएंड से जोड़ना
    document.getElementById('labourForm').addEventListener('submit', function(e) {
        e.preventDefault();
        
        const data = {
            name: document.getElementById('mName').value,
            phone: document.getElementById('mPhone').value,
            panchayat: document.getElementById('mPanchayat').value,
            labour_type: document.getElementById('mType').value,
            age: document.getElementById('mAge').value
        };

        fetch('/api/register_mazdoor', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        })
        .then(res => res.json())
        .then(response => {
            if(response.success) {
                alert('बधाई हो! मजदूर मित्र पोर्टल पर पंजीकरण सुरक्षित रूप से पूरा हो गया है।');
                document.getElementById('labourForm').reset();
            } else {
                alert('त्रुटि: ' + response.error);
            }
        });
    });

    // बुकिंग प्रोसेस और लिंक्स एक्टिवेट करना
    function startBookingProcess() {
        const empName = document.getElementById('empName').value;
        const labourId = document.getElementById('labourId').value;

        fetch('/api/book_mazdoor', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ employer_name: empName, mazdoor_id: labourId })
        })
        .then(res => res.json())
        .then(data => {
            if(data.success) {
                document.getElementById('payClickLink').href = data.upi_url;
                document.getElementById('payClickLink').style.display = 'block';
                
                document.getElementById('waClickLink').href = data.whatsapp_url;
                document.getElementById('waClickLink').style.display = 'block';
                
                alert('आपका ₹20 का सुरक्षित भुगतान लिंक और व्हाट्सएप बटन नीचे सक्रिय हो गए हैं!');
            }
        });
    }
</script>
</body>
</html>
"""

# --- बैकएंड सर्वर रूट्स (API Routes) ---

@app.route('/')
def home():
    return render_template_string(
        HTML_TEMPLATE, 
        panchayats=PANCHAYATS, 
        labour_types=LABOUR_TYPES
    )

@app.route('/api/register_mazdoor', methods=['POST'])
def register_mazdoor():
    data = request.get_json()
    try:
        age = int(data.get('age', 0))
        if age < 18:
            return jsonify({"success": False, "error": "उम्र 18 वर्ष से कम नहीं होनी चाहिए।"}), 400
            
        new_mazdoor = Mazdoor(
            name=data.get('name'), phone=data.get('phone'), 
            panchayat=data.get('panchayat'), labour_type=data.get('labour_type'), 
            age=age, legal_consent=True
        )
        db.session.add(new_mazdoor)
        db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": "यह मोबाइल नंबर पहले से रजिस्टर्ड है।"}), 400

@app.route('/api/book_mazdoor', methods=['POST'])
def book_mazdoor():
    data = request.get_json()
    employer_name = data.get('employer_name')
    mazdoor_id = data.get('mazdoor_id')

    # रैंडम बुकिंग टोकन सुरक्षा के लिए
    booking_token = f"MP-{os.urandom(3).hex().upper()}"

    # ₹20 का डायनेमिक सुरक्षित UPI लिंक (9801249547 के लिए)
    payee_name = urllib.parse.quote("Mazdoor Mitra Portal")
    upi_url = f"upi://pay?pa={PAYMENT_UPI_ID}&pn={payee_name}&am=20.00&cu=INR&tn={booking_token}"

    # व्हाट्सएप रूटिंग लिंक (7070872451 के लिए)
    whatsapp_msg = (
        f"प्रणाम एडमिन,\n"
        f"मैंने मजदूर मित्र पोर्टल पर मजदूर ID: {mazdoor_id} के लिए ₹20 का भुगतान कर दिया है।\n"
        f"नियोक्ता का नाम: {employer_name}\n"
        f"बुकिंग कोड टोकन: {booking_token}\n"
        f"कृपया आगे की बातचीत शुरू करवाएं।"
    )
    secure_whatsapp_url = f"https://wa.me/{ADMIN_WHATSAPP}?text={urllib.parse.quote(whatsapp_msg)}"

    return jsonify({
        "success": True,
        "upi_url": upi_url,
        "whatsapp_url": secure_whatsapp_url
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # डेटाबेस फाइल ऑटोमेटिक बैकएंड में बन जाएगी
    app.run(debug=False, port=5000)
