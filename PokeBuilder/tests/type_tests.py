from type_matchup import calculate_interaction

def test_neutral_damage():
    """Test standard neutral interaction (1.0x)"""
    # Normal attacks Normal -> Neutral
    assert calculate_interaction("normal", ["normal"]) == 1.0

def test_single_weakness():
    """Test single type weakness (2.0x)"""
    # Water attacks Fire -> Super Effective
    assert calculate_interaction("water", ["fire"]) == 2.0

def test_single_resistance():
    """Test single type resistance (0.5x)"""
    # Fire attacks Water -> Not very effective
    assert calculate_interaction("fire", ["water"]) == 0.5

def test_immunity():
    """Test single type immunity (0.0x)"""
    # Ground attacks Flying -> Immune
    assert calculate_interaction("ground", ["flying"]) == 0.0

def test_dual_type_double_weakness():
    """Test dual type double weakness (4.0x)"""
    # Water attacks Fire/Ground
    # Water vs Fire = Weakness (+1)
    # Water vs Ground = Weakness (+1)
    # Score = 2 -> 4.0x
    assert calculate_interaction("water", ["fire", "ground"]) == 4.0

def test_dual_type_double_resistance():
    """Test dual type double resistance (0.25x)"""
    # Grass attacks Fire/Flying
    # Grass vs Fire = Resistance (-1)
    # Grass vs Flying = Resistance (-1)
    # Score = -2 -> 0.25x
    assert calculate_interaction("grass", ["fire", "flying"]) == 0.25

def test_dual_type_neutral_cancellation():
    """Test dual type where weakness and resistance cancel out (1.0x)"""
    # Flying attacks Fighting/Rock
    # Flying vs Fighting = Weakness (+1)
    # Flying vs Rock = Resistance (-1)
    # Score = 0 -> 1.0x
    assert calculate_interaction("flying", ["fighting", "rock"]) == 1.0

def test_immunity_priority():
    """Test that immunity overrides a weakness in dual types (0.0x)"""
    # Ground attacks Electric/Fire
    # Ground vs Fire = Weakness (+1)
    # Ground vs Electric = Immunity (None)
    # Immunity should return 0.0 immediately
    assert calculate_interaction("electric", ["ground", "water"]) == 0.0

def test_duplicate_types_ignored():
    """Test that listing the same type twice doesn't double count"""
    # Water attacks Fire/Fire should be treated as just Fire (2.0x, not 4.0x)
    assert calculate_interaction("water", ["fire", "fire"]) == 2.0

def test_empty_defender():
    """Test behavior with no defender types"""
    # Should default to neutral
    assert calculate_interaction("normal", []) == 1.0

def test_invalid_type():
    """Test handling of types not in the dictionary"""
    # "unknown" type has no weaknesses/resistances defined, should return neutral
    assert calculate_interaction("fire", ["unknown"]) == 1.0