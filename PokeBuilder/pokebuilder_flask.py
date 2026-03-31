from flask import Flask, render_template, request, jsonify, session, url_for
from pymongo import MongoClient
import os
import config
from collections import defaultdict
from bson import ObjectId
from type_matchup import calculate_interaction, ALL_TYPES_LIST, ALL_TYPES_DATA, RESISTANCE, IMMUNITY

app = Flask(__name__)

# MongoDB Setup
CONFIG = config.configuration()
app.secret_key = CONFIG.SECRET_KEY

try:
    # Try Docker environment variable first
    mongo_host = os.environ.get("DB_PORT_27017_TCP_ADDR", "localhost")
    client = MongoClient(mongo_host, 27017)
except:
    # Fallback to localhost for testing
    client = MongoClient("localhost", 27017)

db = client.pokebuilder
teams_collection = db.teams


def analyze_team_data(raw_inputs):
    """
    Helper function for calculating the type matrix and recommendations.
    Used for both live analysis and saving to the database.
    """
    # Type Effectiveness Matrix calculation
    type_matrix = []
    team_weakness_counts = defaultdict(int)     # How many are weak to a type
    team_resistance_counts = defaultdict(int)   # How many are resistant to a type
    
    for pokemon_types in raw_inputs:
        # Handle empty inputs
        if not pokemon_types:
            type_matrix.append(None)
            continue
        
        # Filter for valid types
        valid_types = [t for t in pokemon_types if t in ALL_TYPES_DATA]
        
        if not valid_types:
            type_matrix.append(None)
            continue

        # Calculate multipliers for this Pokémon
        type_multipliers = {}
        for attacker in ALL_TYPES_LIST:
            multiplier = calculate_interaction(attacker, valid_types)
            type_multipliers[attacker] = multiplier

            # Update team weakness/resistance counts
            if multiplier > 1.0: team_weakness_counts[attacker] += 1
            if multiplier < 1.0: team_resistance_counts[attacker] += 1

        type_matrix.append({
            "label": "/".join([t.capitalize() for t in valid_types]),
            "types": valid_types,
            "multipliers": type_multipliers
        })

    # Recommendations Logic
    critical_weaknesses = [] # Types where weaknesses outnumber resistances
    for t in ALL_TYPES_LIST:
        if team_weakness_counts[t] > team_resistance_counts[t]:
             critical_weaknesses.append(t)
    
    recommendations = []
    if critical_weaknesses:
        target_threat = critical_weaknesses[0]
        
        for candidate in ALL_TYPES_LIST:
            # Check type matchup with candidate against the target threat
            interactions = ALL_TYPES_DATA.get(candidate, {})
            val = interactions.get(target_threat, 0)
            
            if val == RESISTANCE or val == IMMUNITY:
                recommendations.append(candidate.capitalize())
        
        # Limit to top 5 recommendations
        recommendations = recommendations[:5]

    if not recommendations and not critical_weaknesses:
        recommendations = ["No major weaknesses."]

    return {
        "matrix": type_matrix,
        "critical_weaknesses": critical_weaknesses,
        "recommendations": recommendations,
        "all_types": [t.capitalize() for t in ALL_TYPES_LIST]
    }


@app.route("/")
def index():
    # Pass list for dropdowns
    return render_template("index.html", all_types=ALL_TYPES_LIST)

@app.errorhandler(404)
def page_not_found(error):
    app.logger.debug("Page not found")
    session['linkback'] = url_for("index")
    return render_template('404.html'), 404

# ============
# CRUD Routes
# ============

@app.route("/submit", methods=["POST"])
def submit_team():
    """Saves the current team configuration to MongoDB."""
    data = request.json
    if not data or "types" not in data:
        return jsonify({"message": "No data provided"}), 400
    
    # Calculate the full spread (Matrix) before saving
    analysis = analyze_team_data(data["types"])
    
    # Add fields to the data object
    data["critical_weaknesses"] = analysis["critical_weaknesses"]
    data["recommendations"] = analysis["recommendations"]
    
    data["analysis"] = analysis

    # Insert into MongoDB
    teams_collection.insert_one(data)
    
    return jsonify({"message": "Team, weaknesses, and recommendations saved successfully!"}), 200


@app.route("/display", methods=["GET"])
def display_team():
    """Fetches previously saved teams."""
    # Fetch all pokemon (aka full team) from MongoDB
    pokemon_teams = list(teams_collection.find().sort("_id", -1))
    
    # Convert ObjectIds to strings for JSON
    for team in pokemon_teams:
        team["_id"] = str(team["_id"])

    return jsonify(pokemon_teams), 200


@app.route("/update/<team_id>", methods=["PUT"])
def update_team(team_id):
    """Updates an existing team in MongoDB."""
    data = request.json
    if not data or "types" not in data:
        return jsonify({"message": "No data provided"}), 400
    
    # Calculate the new analysis based on updated types
    analysis = analyze_team_data(data["types"])
    data["analysis"] = analysis

    try:
        result = teams_collection.update_one(
            {"_id": ObjectId(team_id)},
            {"$set": data} # Update mongoDB document with new data
        )
        
        if result.matched_count == 0:
            return jsonify({"error": "Team not found"}), 404
            
        return jsonify({"message": "Team updated successfully!"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/delete/<team_id>", methods=["DELETE"])
def delete_team(team_id):
    """Deletes a specific team from MongoDB by ID."""
    try:
        result = teams_collection.delete_one({"_id": ObjectId(team_id)})
        if result.deleted_count == 1:
            return jsonify({"message": "Team deleted successfully"}), 200
        else:
            return jsonify({"error": "Team not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ============
# AJAX Route
# ============

@app.route("/_type_chart", methods=["POST"])
def type_chart():
    """Uses the type matchup logic to generate a type effectiveness matrix
    and recommendations based on a team of Pokémon types.
    
    AJAX route from frontend.
    """
    data = request.json
    raw_inputs = data.get("types", [])
    
    response_data = analyze_team_data(raw_inputs)

    return jsonify(response_data)


# ================
# REST API Routes
# ================

@app.route("/listAll", methods=["GET"])
def list_all():
    """
    Returns a list of all teams with:
    - Team types
    - Critical Weaknesses
    - Recommended types
    """
    teams = list(teams_collection.find())
    response = []
    
    for t in teams:
        team_summary = {
            "team_types": t.get("types", []),
            "critical_weaknesses": t.get("critical_weaknesses", []),
            "recommendations": t.get("recommendations", [])
        }
        response.append(team_summary)
        
    return jsonify(response), 200


@app.route("/listWeakness", methods=["GET"])
def list_weakness():
    """List all teams containing ONLY weakness information (> 1x damage)."""
    teams = list(teams_collection.find())
    response = []
    
    for t in teams:
        if "analysis" in t and "matrix" in t["analysis"]:
            team_members = []
            for member in t["analysis"]["matrix"]:
                if not member: 
                    continue
                
                # Filter multipliers > 1.0
                weaknesses = {key: value for key, value in member["multipliers"].items() if value > 1.0}
                
                team_members.append({
                    "label": member["label"],
                    "weaknesses": weaknesses
                })
            
            response.append({"team_weaknesses": team_members})
        
    return jsonify(response), 200


@app.route("/listResistance", methods=["GET"])
def list_resistance():
    """List all teams containing ONLY resistance information (< 1x damage)."""
    teams = list(teams_collection.find())
    response = []
    
    for t in teams:
        if "analysis" in t and "matrix" in t["analysis"]:
            team_members = []
            for member in t["analysis"]["matrix"]:
                if not member: 
                    continue
                
                # Filter multipliers < 1.0 AND > 0 (Immunity is separate)
                resistances = {key: value for key, value in member["multipliers"].items() if 0.0 < value < 1.0}
                
                team_members.append({
                    "label": member["label"],
                    "resistances": resistances
                })
            
            response.append({"team_resistances": team_members})
        
    return jsonify(response), 200


@app.route("/listImmune", methods=["GET"])
def list_immune():
    """List all teams containing ONLY immunity information (0x damage)."""
    teams = list(teams_collection.find())
    response = []
    
    for t in teams:
        if "analysis" in t and "matrix" in t["analysis"]:
            team_members = []
            for member in t["analysis"]["matrix"]:
                if not member: 
                    continue
                
                # Filter multipliers == 0.0
                immunities = [key for key, value in member["multipliers"].items() if value == 0.0]
                
                team_members.append({
                    "label": member["label"],
                    "immunities": immunities
                })
            
            response.append({"team_immunities": team_members})
        
    return jsonify(response), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)