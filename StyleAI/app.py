import os
import json
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from PIL import Image
import numpy as np

app = Flask(__name__)
app.secret_key = "supersecretkey123"

UPLOAD_FOLDER = "static/uploads"
REVIEWS_FILE = "reviews.json"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Temporary user storage
users = {}


# =================== HELPER FUNCTIONS ===================

def load_reviews():
    if os.path.exists(REVIEWS_FILE):
        with open(REVIEWS_FILE, "r") as f:
            return json.load(f)
    return []


def save_review(review):
    reviews = load_reviews()
    reviews.append(review)
    with open(REVIEWS_FILE, "w") as f:
        json.dump(reviews, f)


# =================== AUTH ROUTES ===================

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        if username in users:
            return render_template("register.html", error="User already exists!")
        users[username] = password
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username in users and check_password_hash(users[username], password):
            session["user"] = username
            return redirect(url_for("home"))
        return render_template("login.html", error="Invalid username or password!")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# =================== MAIN ROUTES ===================

@app.route("/")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("home.html", user=session["user"])


@app.route("/about")
def about():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("about.html")


@app.route("/instant")
def instant():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("instant.html")


# =================== SKIN TONE ANALYSIS ===================

def detect_skin_tone(image_path):
    img = Image.open(image_path).convert("RGB")
    img = img.resize((100, 100))
    img_array = np.array(img)
    avg_color = img_array.mean(axis=0).mean(axis=0)
    r, g, b = avg_color

    brightness = (r + g + b) / 3
    if brightness > 200:
        tone = "Fair"
    elif brightness > 170:
        tone = "Light"
    elif brightness > 140:
        tone = "Medium"
    elif brightness > 110:
        tone = "Olive"
    elif brightness > 80:
        tone = "Tan"
    else:
        tone = "Deep"

    return tone, (int(r), int(g), int(b))


def generate_recommendations(skin_tone, gender="Female"):
    palettes = {
        "Fair":   ["Blush Pink", "Lavender", "Baby Blue", "Mint Green"],
        "Light":  ["Peach", "Soft Yellow", "Light Coral", "Sky Blue"],
        "Medium": ["Terracotta", "Mustard", "Olive Green", "Rust"],
        "Olive":  ["Emerald", "Burgundy", "Gold", "Forest Green"],
        "Tan":    ["Coral", "Teal", "Warm White", "Deep Purple"],
        "Deep":   ["Royal Blue", "Bright White", "Hot Pink", "Vibrant Orange"],
    }

    colors = palettes.get(skin_tone, ["Navy", "White", "Grey", "Beige"])

    if gender == "Male":
        return {
            "Casual":  f"{colors[0]} polo shirt with dark jeans",
            "Formal":  f"{colors[1]} dress shirt with charcoal trousers",
            "Party":   f"{colors[2]} blazer with slim-fit chinos",
            "Ethnic":  f"{colors[3]} kurta with white pyjama"
        }
    else:
        return {
            "Casual":  f"{colors[0]} top with high-waist jeans",
            "Formal":  f"{colors[1]} blazer with pencil skirt",
            "Party":   f"{colors[2]} wrap dress with heels",
            "Ethnic":  f"{colors[3]} saree or salwar kameez"
        }


def get_shopping_items(skin_tone, gender):
    palettes = {
        "Fair":   ["Blush Pink Dress", "Lavender Top", "Baby Blue Skirt"],
        "Light":  ["Peach Kurti", "Soft Yellow Shirt", "Coral Blazer"],
        "Medium": ["Terracotta Kurti", "Mustard Shirt", "Olive Jacket"],
        "Olive":  ["Emerald Dress", "Burgundy Blazer", "Gold Kurti"],
        "Tan":    ["Coral Sundress", "Teal Top", "Warm White Shirt"],
        "Deep":   ["Royal Blue Gown", "Bright White Suit", "Hot Pink Kurti"],
    }

    items = palettes.get(skin_tone, ["Navy Shirt", "White Top", "Grey Kurti"])
    shopping_links = {item: f"https://www.amazon.in/s?k={item.replace(' ', '+')}" for item in items}
    return shopping_links


@app.route("/analyze", methods=["GET", "POST"])
def analyze():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        file = request.files.get("image")
        gender = request.form.get("gender", "Female")

        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            skin_tone, rgb = detect_skin_tone(filepath)
            recommendations = generate_recommendations(skin_tone, gender)
            shopping = get_shopping_items(skin_tone, gender)

            return render_template(
                "analyze.html",
                skin_tone=skin_tone,
                rgb=rgb,
                gender=gender,
                recommendations=recommendations,
                shopping=shopping,
                image_path="/" + filepath
            )

    return render_template("analyze.html")


# =================== PROFESSIONAL STYLING ===================

@app.route("/professional")
def professional():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("professional.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").lower()

    responses = {
        "office": "For office wear, stick to neutral tones like navy, grey, and beige. Well-fitted blazers and trousers work best.",
        "formal": "Formal attire includes suits, blazers with dress shirts, and elegant sarees or formal kurtas for women.",
        "casual": "Casual styling: jeans with a polo shirt or a flowy top. Choose breathable fabrics like cotton.",
        "color": "For professional settings, opt for muted tones — navy, white, cream. Avoid neon colors during business hours.",
        "fabric": "Best fabrics: Cotton for everyday, Linen for summer, Wool for winters, Silk for events.",
        "brand": "Top professional brands: Allen Solly, Van Heusen, Peter England, Manyavar (ethnic), W for Women.",
        "hairstyle": "Neat buns, low ponytails, or short structured cuts work best professionally. Avoid overly casual styles.",
        "shoes": "Wear polished formal shoes or loafers for office. Avoid sneakers in formal environments.",
        "accessories": "Keep it minimal — a classic watch, simple earrings, or a leather belt. Less is more professionally.",
        "event": "For events, go for festive ethnic wear or a smart casual look — blazer with jeans or a cocktail dress.",
    }

    reply = "I can help with office wear, colors, fabrics, brands, hairstyle, shoes, and accessories!"
    for key, value in responses.items():
        if key in message:
            reply = value
            break

    return jsonify({"reply": reply})


# =================== SHOPPING ===================

@app.route("/shopping")
def shopping():
    if "user" not in session:
        return redirect(url_for("login"))

    items = [
        {"name": "Royal Blue Shirt", "link": "https://www.amazon.in/s?k=royal+blue+shirt"},
        {"name": "Deep Purple Formal", "link": "https://www.amazon.in/s?k=deep+purple+formal+wear"},
        {"name": "Emerald Green Shirt", "link": "https://www.amazon.in/s?k=emerald+green+shirt"},
        {"name": "Black Chelsea Boots", "link": "https://www.amazon.in/s?k=black+chelsea+boots"},
        {"name": "Burgundy Loafers", "link": "https://www.amazon.in/s?k=burgundy+loafers"},
        {"name": "Mustard Blazer", "link": "https://www.amazon.in/s?k=mustard+blazer"},
        {"name": "Olive Chinos", "link": "https://www.amazon.in/s?k=olive+chinos"},
        {"name": "White Linen Shirt", "link": "https://www.amazon.in/s?k=white+linen+shirt"},
    ]
    return render_template("shopping.html", items=items)


# =================== REVIEW & FEEDBACK ===================

@app.route("/review", methods=["GET", "POST"])
def review():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        review_data = {
            "username": session["user"],
            "rating": request.form.get("rating", "5"),
            "category": request.form.get("category", "General"),
            "comment": request.form.get("comment", ""),
        }
        save_review(review_data)
        return render_template("review.html", reviews=load_reviews(), success=True)

    return render_template("review.html", reviews=load_reviews(), success=False)


# =================== RUN ===================

if __name__ == "__main__":
    app.run(debug=True)