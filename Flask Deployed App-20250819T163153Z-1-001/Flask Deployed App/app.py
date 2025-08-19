import os
import requests
from flask import Flask, redirect, render_template, request, jsonify
from PIL import Image
import torchvision.transforms.functional as TF
import CNN
import numpy as np
import torch
import pandas as pd
import nltk
from nltk.chat.util import Chat, reflections

# Load CSV Files
disease_info = pd.read_csv('disease_info.csv', encoding='cp1252')
supplement_info = pd.read_csv('supplement_info.csv', encoding='cp1252')

# Manual Images for Specific Indices
manual_images = {
    2: 'static/uploads/2apple.jpg', 10: 'static/uploads/10corn.jpg',
    13: 'static/uploads/13grape.jpg', 17: 'static/uploads/17early.jpg',
    30: 'static/uploads/30late.jpg', 31: 'static/uploads/33septoria.jpg',
    33: 'static/uploads/34spider.jpg', 34: 'static/uploads/default.jpg',
    5: 'static/uploads/f1.jpg', 11: 'static/uploads/f2.jpg',
    18: 'static/uploads/f3.jpg', 20: 'static/uploads/f1.jpg',
    25: 'static/uploads/f2.jpg', 38: 'static/uploads/f3.jpg'
}

# Load Trained Model
model = CNN.CNN(39)
model.load_state_dict(torch.load("plant_disease_model_1_latest.pt"))
model.eval()

# Disease Severity Detection
def get_disease_severity(probability):
    if probability > 0.75:
        return "Severe"
    elif probability > 0.50:
        return "Moderate"
    else:
        return "Mild"

# Prediction Function
def prediction(image_path):
    image = Image.open(image_path)
    image = image.resize((224, 224))
    input_data = TF.to_tensor(image).view((-1, 3, 224, 224))

    output = model(input_data)
    probabilities = torch.nn.functional.softmax(output, dim=1).detach().numpy()
    index = np.argmax(probabilities)
    severity = get_disease_severity(probabilities[0][index])  

    return index, severity

# Get Weather Data (For Plant Care Suggestions)
def get_weather(city):
    API_KEY = "194bbf29901056594568e1063f9ae0c4"  # Use your valid API Key
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)
    if response.status_code == 200:
        weather_data = response.json()
        temp = weather_data['main']['temp']
        humidity = weather_data['main']['humidity']

        # Generate plant care suggestions
        if temp > 30:
            care_tip = "High temperature detected! Water plants more frequently."
        elif temp < 15:
            care_tip = "Cold weather! Consider moving plants indoors or using mulch."
        elif humidity < 30:
            care_tip = "Low humidity! Mist the plants or keep soil moist."
        else:
            care_tip = "Weather conditions are optimal. Regular care is sufficient."

        return temp, humidity, care_tip
    else:
        return None, None, "Weather data unavailable."

# Flask App
app = Flask(__name__)

# NLP-Based Chatbot Responses
pairs = [
    (r"hi|hello", ["Hello! How can I assist you today?"]),
    (r"how do i prevent plant diseases?|how can i protect my plants from disease?", ["Ensure proper watering, airflow, and use organic pesticides."]),
    (r"what causes yellow leaves?|why are my plant leaves turning yellow?", ["Yellow leaves can be caused by overwatering, nutrient deficiency, or lack of sunlight."]),
    (r"what is the best soil for indoor plants?|what soil should I use for my indoor plants?", ["A well-draining potting mix with peat, perlite, and compost is ideal."]),
    (r"how do i improve plant health?|how can I make my plant healthier?", ["To improve plant health, ensure they are getting enough sunlight, water, and proper nutrients. Check the soil regularly and avoid overwatering."]),
    (r"how do i water my plants?|how often should i water my plants?", ["Water your plants when the soil feels dry. Different plants have different water needs, so make sure to research the requirements of each type."]),
    (r"(early\sblight|what\sis\searly\sblight)", ["Early blight is a fungal disease causing dark spots on leaves and stems, often with concentric rings. It typically affects tomatoes, potatoes, and other plants."]),
    (r"(late\sblight|what\sis\slate\sblight)", ["Late blight is a serious fungal disease that causes large, dark, water-soaked spots on leaves and stems, usually accompanied by a white mold on the underside of leaves."]),
    (r"how can I prevent blight on my plants?", ["To prevent blight, avoid overhead watering, remove infected leaves, and use disease-resistant plant varieties. Regularly inspect plants for early signs of infection."]),
    (r"what causes leaf spots?|how do I treat leaf spots on my plants?", ["Leaf spots can be caused by fungal or bacterial infections. To treat them, remove affected leaves and apply a fungicide or antibacterial solution."]),
    (r"what is rust on plants?|how do I treat rust on my plants?", ["Rust is a fungal disease that causes reddish-brown spots on leaves. Treat it by removing affected leaves, ensuring good air circulation, and applying a fungicide."]),
    (r"what is powdery mildew?|how do I treat powdery mildew?", ["Powdery mildew appears as white, powdery spots on leaves and stems. It can be treated by removing infected plant parts and applying a fungicide."]),
    (r"how do I identify aphids on my plants?|what are aphids?", ["Aphids are small, green or black insects that cluster on the underside of leaves and stems, sucking sap and causing deformities in plants."]),
    (r"how can I prevent aphids on my plants?", ["To prevent aphids, regularly inspect your plants, remove infected parts, and introduce natural predators like ladybugs. You can also use insecticidal soap."]),
    (r"what causes wilting in plants?|why are my plants wilting?", ["Wilting can be caused by underwatering, overwatering, or root rot. Check the soil moisture and ensure proper drainage."]),
    (r"what is fusarium wilt?|how do I identify fusarium wilt?", ["Fusarium wilt causes yellowing and wilting of leaves, particularly in tomatoes and other plants. It is a fungal disease that affects the vascular system of plants."]),
    (r"how can I prevent fusarium wilt?", ["To prevent fusarium wilt, use resistant plant varieties, practice crop rotation, and avoid overhead watering."]),
    (r"what is bacterial leaf spot?|how do I identify bacterial leaf spot?", ["Bacterial leaf spot causes water-soaked lesions on leaves, which may eventually turn brown and dry. It is often caused by contaminated water or poor air circulation."]),
    (r"how do I treat bacterial leaf spot?", ["Treat bacterial leaf spot by removing infected leaves, ensuring proper plant spacing for airflow, and using copper-based bactericides."]),
    (r"how can I protect my tomato plants from disease?", ["To protect tomatoes from disease, ensure good air circulation, water at the base, and avoid overhead watering. Remove diseased leaves promptly."]),
    (r"how can I prevent powdery mildew on cucumbers?", ["To prevent powdery mildew on cucumbers, ensure good air circulation, avoid overcrowding, and apply fungicide when necessary."]),
    (r"what are the signs of a plant having root rot?|how do I know if my plant has root rot?", ["Signs of root rot include wilting, yellowing leaves, and a foul smell from the soil. If the roots are brown or black, the plant likely has root rot."]),
    (r"how do I treat root rot?", ["To treat root rot, remove the affected roots, allow the plant to dry out for a day, and replant in well-draining soil. Avoid overwatering."]),
    (r"(.*)", ["I'm still learning! Can you rephrase or ask about plant care?"])
]


chatbot = Chat(pairs, reflections)

# Routes
@app.route('/')
def home_page():
    return render_template('home.html')
@app.route('/market', methods=['GET', 'POST'])
def market():
    return render_template('market.html', supplement_image=list(supplement_info['supplement image']),
                           supplement_name=list(supplement_info['supplement name']),
                           disease=list(disease_info['disease_name']),
                           buy=list(supplement_info['buy link']))

@app.route('/contact')
def contact():
    return render_template('contact-us.html')

@app.route('/index')
def ai_engine_page():
    return render_template('index.html')

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        city = request.form.get('city')  
        if not city:
            return "City not provided. Please enter a city name.", 400

        image = request.files['image']
        filename = image.filename
        file_path = os.path.join('static/uploads', filename)
        image.save(file_path)

        pred, severity = prediction(file_path)
        title = disease_info['disease_name'][pred]
        description = disease_info['description'][pred]
        prevent = disease_info['Possible Steps'][pred]
        image_url = disease_info['image_url'][pred]
        supplement_name = supplement_info['supplement name'][pred]
        supplement_image_url = supplement_info['supplement image'][pred]
        supplement_buy_link = supplement_info['buy link'][pred]

        supplement_image_url = manual_images.get(pred, supplement_image_url)
        temp, humidity, care_tip = get_weather(city)

        return render_template('submit.html', title=title, desc=description, prevent=prevent, 
                               image_url=image_url, pred=pred, sname=supplement_name, 
                               simage=supplement_image_url, buy_link=supplement_buy_link,
                               severity=severity, city=city, temp=temp, humidity=humidity, 
                               care_tip=care_tip)
    return "Invalid request", 400

@app.route('/chatbot', methods=['POST'])
def chatbot_response():
    if request.is_json:
        data = request.get_json()
        user_message = data.get("message", "").strip().lower()
        bot_response = chatbot.respond(user_message)
        return jsonify({"response": bot_response})
    return jsonify({"error": "Unsupported Media Type. Make sure to send JSON data."}), 415

if __name__ == '__main__':
    app.run(debug=True)
