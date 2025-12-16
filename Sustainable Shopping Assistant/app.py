from flask import Flask, render_template

app = Flask(__name__)

# Home / Landing
@app.route("/")
def index():
    return render_template("index.html")

# Authentication
@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/register")
def register():
    return render_template("register.html")

# User Dashboard
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/profile")
def profile():
    return render_template("profile.html")

# Shopping Flow
@app.route("/catalog")
def catalog():
    return render_template("catalog.html")

@app.route("/cart")
def cart():
    return render_template("cart.html")

@app.route("/payment")
def payment():
    return render_template("payment.html")

@app.route("/order-confirmation")
def order_confirmation():
    return render_template("orderConfirmation.html")

# Additional Features
@app.route("/analytics")
def analytics():
    return render_template("analytics.html")

@app.route("/notifications")
def notifications():
    return render_template("notification.html")

@app.route("/feedback")
def feedback():
    return render_template("feedback.html")


if __name__ == "__main__":
    app.run(debug=True)
