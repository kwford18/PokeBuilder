# === CONSTANTS ===
# Info from https://bulbapedia.bulbagarden.net/wiki/Type#Type_chart
RESISTANCE = -1 # red
WEAKNESS = 1    # green
IMMUNITY = None # black

# GLOBAL TYPE DATA
ALL_TYPES_DATA = {
    "normal": {"fighting": WEAKNESS, "ghost": IMMUNITY}, 
    "fighting": {"flying": WEAKNESS, "rock": RESISTANCE, "bug": RESISTANCE},
    "flying": {"fighting": RESISTANCE, "ground": IMMUNITY, "rock": WEAKNESS, "bug": RESISTANCE, "grass": RESISTANCE, "electric": WEAKNESS, "ice": WEAKNESS},
    "poison": {"fighting": RESISTANCE, "poison": RESISTANCE, "ground": WEAKNESS, "bug": RESISTANCE, "grass": RESISTANCE, "psychic": WEAKNESS, "fairy": RESISTANCE},
    "ground": {"poison": RESISTANCE, "rock": RESISTANCE, "water": WEAKNESS, "grass": WEAKNESS, "electric": IMMUNITY, "ice": WEAKNESS},
    "rock": {"normal": RESISTANCE, "fighting": WEAKNESS, "flying": RESISTANCE, "poison": RESISTANCE, "ground": WEAKNESS, "steel": WEAKNESS, "rock": RESISTANCE, "water": WEAKNESS, "grass": WEAKNESS},
    "bug": {"fighting": RESISTANCE, "flying": WEAKNESS, "ground": RESISTANCE, "rock": WEAKNESS, "fire": WEAKNESS, "grass": RESISTANCE},
    "ghost": {"normal": IMMUNITY, "fighting": IMMUNITY, "poison": RESISTANCE, "bug": RESISTANCE, "ghost": WEAKNESS, "dark": WEAKNESS},
    "steel": {"normal": RESISTANCE, "fighting": WEAKNESS, "flying": RESISTANCE, "poison": IMMUNITY, "ground": WEAKNESS, "rock": RESISTANCE, "bug": RESISTANCE, "steel": RESISTANCE, "fire": WEAKNESS, "grass": RESISTANCE, "psychic": RESISTANCE, "ice": RESISTANCE, "dragon": RESISTANCE, "fairy": RESISTANCE},
    "fire": {"ground": WEAKNESS, "rock": WEAKNESS, "bug": RESISTANCE, "steel": RESISTANCE, "fire": RESISTANCE, "water": WEAKNESS, "grass": RESISTANCE, "ice": RESISTANCE, "fairy": RESISTANCE},
    "water": {"steel": RESISTANCE, "fire": RESISTANCE, "water": RESISTANCE, "grass": WEAKNESS, "electric": WEAKNESS, "ice": RESISTANCE},
    "grass": {"flying": WEAKNESS, "poison": WEAKNESS, "ground": RESISTANCE, "bug": WEAKNESS, "fire": WEAKNESS, "water": RESISTANCE, "grass": RESISTANCE, "electric": RESISTANCE, "ice": WEAKNESS},
    "electric": {"flying": RESISTANCE, "ground": WEAKNESS, "steel": RESISTANCE, "electric": RESISTANCE},
    "psychic": {"fighting": RESISTANCE, "bug": WEAKNESS, "ghost": WEAKNESS, "psychic": RESISTANCE, "dark": WEAKNESS},
    "ice": {"fighting": WEAKNESS, "rock": WEAKNESS, "steel": WEAKNESS, "fire": WEAKNESS, "ice": RESISTANCE},
    "dragon": {"fire": RESISTANCE, "water": RESISTANCE, "grass": RESISTANCE, "electric": RESISTANCE, "ice": WEAKNESS, "dragon": WEAKNESS, "fairy": WEAKNESS},
    "dark": {"fighting": WEAKNESS, "bug": WEAKNESS, "ghost": RESISTANCE, "psychic": IMMUNITY, "dark": RESISTANCE, "fairy": WEAKNESS},
    "fairy": {"fighting": RESISTANCE, "poison": WEAKNESS, "bug": RESISTANCE, "steel": WEAKNESS, "dragon": IMMUNITY, "dark": RESISTANCE},
}

# List of the keys for dropdowns and iteration
ALL_TYPES_LIST = list(ALL_TYPES_DATA.keys())

def calculate_interaction(attacker, defender_types):
    """
    Calculates the final multiplier for an attacker against a list of defender types.
    Returns: float (0.0, 0.25, 0.5, 1.0, 2.0, 4.0)
    """
    
    score = 0
    
    for defender in set(defender_types): # Convert to set to avoid double counting
        # Get dict of weaknesses for this defending type
        matchup = ALL_TYPES_DATA.get(defender, {})
        
        # Check if the attacker is listed in the defender's interactions
        if attacker in matchup:
            val = matchup[attacker]
            
            # Check immunity
            if val is IMMUNITY:
                return 0.0
            
            # Add 1 (Weak) or -1 (Resist)
            score += val
            
    # Convert Integer Score to Final Multiplier
    # score 0 is Neutral (1.0x)
    if score >= 2: return 4.0      # Double Weak
    elif score == 1: return 2.0    # Weak
    elif score == 0: return 1.0    # Neutral
    elif score == -1: return 0.5   # Resist
    else: return 0.25              # Double Resist (score <= -2)