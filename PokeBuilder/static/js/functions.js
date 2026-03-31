// ===== STATE VARIABLES =====
// Track editing mode (Global)
var editingTeamId = null;

// ===== HELPER FUNCTIONS (BUILDER STATE) =====

function resetBuilder() {
    editingTeamId = null;
    $('.type-select').val(""); // Clear inputs
    $('#save-btn').text("Save Team to DB").removeClass('btn-warning').addClass('btn-success');
    $('#cancel-edit-btn').hide();
    $('#results-area').hide();
    $('#save-message').text("");
}

function populateBuilder(typesData) {
    // Clear existing selections
    $('.type-select').val("");

    // typesData is array of type arrays (e.g [["fire"], ["water", "grass"]])
    $('.pokemon-row').each(function (index) {
        if (index < typesData.length) {
            var slots = typesData[index];
            if (slots && slots.length > 0) {
                $(this).find('.type-1').val(slots[0]);
            }
            if (slots && slots.length > 1) {
                $(this).find('.type-2').val(slots[1]);
            }
        }
    });
}

// ===== DATA HANDLING FUNCTIONS =====

// Extract team data from DOM
function getPokemonData() {
    var pokemonTeam = [];
    $('.pokemon-row').each(function () {
        var type1 = $(this).find('.type-1').val();
        var type2 = $(this).find('.type-2').val();
        var pokemonTypes = [];
        if (type1) { pokemonTypes.push(type1); }
        if (type2) { pokemonTypes.push(type2); }
        pokemonTeam.push(pokemonTypes);
    });
    return pokemonTeam;
}

// Gets data from all dropdown rows and sends to server for analysis
function sendData() {
    // Each row is a single pokemon, which can have 1-2 types
    var pokemonTeam = getPokemonData();

    // Check if all rows are empty
    var allEmpty = pokemonTeam.every(function (t) {
        return t.length === 0;
    });

    // If no types selected, hide resultss area
    if (allEmpty) {
        $('#results-area').hide();
        return;
    }

    // Send team data to Flask server
    $.ajax({
        url: '/_type_chart',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify({ types: pokemonTeam }),
        success: function (response) {
            renderResults(response);
        },
        error: function (err) {
            console.error("Error:", err);
        }
    });
}

// Load saved team from database and display in history table
function loadTeam() {
    var $tbody = $('#history-table tbody');
    $tbody.html('<tr><td colspan="5" class="text-center">Loading...</td></tr>');

    $.ajax({
        url: '/display',
        type: 'GET',
        success: function (data) {
            $tbody.empty();
            if (data.length === 0) {
                $tbody.html('<tr><td colspan="5" class="text-center">No saved teams found.</td></tr>');
                return;
            }

            // Render each saved team as a row
            data.forEach(function (team, index) {
                if (!team.types) {
                    return;
                }

                var $tr = $('<tr>');
                // Team number
                $tr.append($('<td>').text(index + 1));

                // Team composition
                var $tdComp = $('<td>');
                var typeBadges = team.types.map(function (slot) {
                    if (slot.length === 0) {
                        return '<span class="badge bg-light text-dark border me-1">Empty</span>';
                    }
                    var label = slot.map(function (t) {
                        return t.charAt(0).toUpperCase() + t.slice(1);
                    }).join('/');
                    return '<span class="badge bg-secondary me-1">' + label + '</span>';
                }).join(' ');

                $tdComp.html(typeBadges);
                $tr.append($tdComp);

                // Weaknesses
                var $tdWeak = $('<td>');
                // Handle old vs new structure with saved analysis
                var weaknesses = null;
                if (team.analysis && team.analysis.critical_weaknesses) {
                    weaknesses = team.analysis.critical_weaknesses;
                } else if (team.critical_weaknesses) {
                    weaknesses = team.critical_weaknesses;
                }

                if (weaknesses && weaknesses.length > 0) {
                    var weakBadges = weaknesses.map(function (w) {
                        return '<span class="badge bg-danger me-1">' + w.toUpperCase() + '</span>';
                    }).join(' ');
                    $tdWeak.html(weakBadges);
                } else {
                    $tdWeak.html('<span class="badge bg-success">None</span>');
                }

                $tr.append($tdWeak);

                // Recommendations
                var $tdRec = $('<td>');
                var recs = null;
                if (team.analysis && team.analysis.recommendations) {
                    recs = team.analysis.recommendations;
                } else if (team.recommendations) {
                    recs = team.recommendations;
                }

                if (recs && recs.length > 0) {
                    if (Array.isArray(recs)) {
                        var recBadges = recs.map(function (r) {
                            // Filter out plain text from badges
                            if (r.includes(" ")) {
                                return '<span class="text-muted">' + r + '</span>';
                            }
                            return '<span class="badge bg-primary me-1">' + r + '</span>';
                        }).join(' ');
                        $tdRec.html(recBadges);
                    } else {
                        $tdRec.text(recs);
                    }
                } else {
                    $tdRec.text("-");
                }
                $tr.append($tdRec);

                // Actions Column
                var $tdAction = $('<td>');

                // Edit Button
                var $btnEdit = $('<button>')
                    .addClass('btn btn-warning btn-sm edit-btn me-2')
                    .attr('data-id', team._id)
                    .attr('data-types', JSON.stringify(team.types)) // Store data for population
                    .text('Edit');

                // Delete Button
                var $btnDel = $('<button>')
                    .addClass('btn btn-danger btn-sm delete-btn')
                    .attr('data-id', team._id)
                    .text('Delete');

                $tdAction.append($btnEdit).append($btnDel);
                $tr.append($tdAction);

                $tbody.append($tr);
            });
        },
        error: function (err) {
            $tbody.html('<tr><td colspan="5" class="text-danger text-center">Error loading history.</td></tr>');
        }
    });
}

// ===== RENDERING FUNCTIONS =====

// Build HTML table from server response data
function renderResults(data) {
    var $table = $('#matrix-table');
    $table.empty(); // clear previous results

    // Official (except Fairy) type abbreviations
    var typeAbbreviations = {
        "normal": "NRM",
        "fighting": "FGT",
        "flying": "FLY",
        "poison": "PSN",
        "ground": "GRN",
        "rock": "RCK",
        "bug": "BUG",
        "ghost": "GHO",
        "steel": "STL",
        "fire": "FIR",
        "water": "WTR",
        "grass": "GRS",
        "electric": "ELE",
        "psychic": "PSY",
        "ice": "ICE",
        "dragon": "DRA",
        "dark": "DRK",
        "fairy": "FAI"
    };

    // Build Header Row
    var $thead = $('<thead>').addClass('table-light');
    var $headerRow = $('<tr>');
    $headerRow.append($('<th>').text('Team Member')); // top left corner

    // Iterate through all types to create column headers
    // Use abbreviations
    data.all_types.forEach(function (type) {
        // Convert to lowercase for keys
        var key = type.toLowerCase();
        var shortName = typeAbbreviations[key]
        $headerRow.append($('<th>').text(shortName).addClass('th-' + type));
    });
    $thead.append($headerRow);
    $table.append($thead);

    // Build Body Rows
    var $tbody = $('<tbody>');

    data.matrix.forEach(function (row) {
        if (!row) {
            return; // skip null rows
        }
        var $tr = $('<tr>');

        // First cell is the team member type(s) label
        $tr.append($('<td>').text(row.label).addClass('fw-bold bg-light'));

        // Damange multipliers for each type(s)
        data.all_types.forEach(function (typeCap) {
            var typeKey = typeCap.toLowerCase();
            var val = row.multipliers[typeKey];

            // Don't use 1x for cleaner UI, otherwise multipler + "x"
            var $td = $('<td>').text(val === 1 ? "" : val + "x");

            // Apply coloring based on multiplier value
            if (val >= 4) { $td.addClass('cell-super-weak'); }
            else if (val >= 2) { $td.addClass('cell-weak'); }
            else if (val === 0) { $td.addClass('cell-immune'); }
            else if (val <= 0.25) { $td.addClass('cell-super-resist'); }
            else if (val <= 0.5) { $td.addClass('cell-resist'); }
            else { $td.addClass('cell-neutral'); }

            $tr.append($td);
        });
        $tbody.append($tr);
    });
    $table.append($tbody);

    // Fill Analysis Text Areas
    var $weakDiv = $('#weakness-area');

    if (data.critical_weaknesses.length > 0) {
        // Create badges for each critical weakness
        var badges = data.critical_weaknesses.map(function (t) {
            return '<span class="badge bg-danger me-1">' + t.toUpperCase() + '</span>';
        }).join(' ');
        $weakDiv.html(badges); // Badges look better than plain text
    } else {
        $weakDiv.html('<span class="badge bg-success">None!</span>');
    }

    var $recDiv = $('#recommendation-area');
    if (data.recommendations.length > 0) {
        // Create badges for each recommendation
        var recs = data.recommendations.map(function (t) {
            return '<span class="badge bg-primary me-1">' + t + '</span>';
        }).join(' ');
        $recDiv.html(recs);
    } else {
        $recDiv.text("Team is balanced.");
    }

    $('#results-area').fadeIn();
}