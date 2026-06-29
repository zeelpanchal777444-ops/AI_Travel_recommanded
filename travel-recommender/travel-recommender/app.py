from flask import Flask, render_template, request, jsonify
from recommender import get_recommendations

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json()
    vibes    = data.get("vibes", [])
    budget   = int(data.get("budget", 3))
    duration = int(data.get("duration", 2))

    if len(vibes) < 3:
        return jsonify({"error": "Please select at least 3 preferences."}), 400

    results = get_recommendations(vibes, budget, duration)
    return jsonify({"results": results})

if __name__ == "__main__":
    app.run(debug=True)
