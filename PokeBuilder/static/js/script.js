$(document).ready(function () {
    // ===== EVENT LISTENERS =====

    // Whenever dropdown is selected
    $('.type-select').on('change', function () {
        sendData();
    });

    // Save/Update Button handler
    $('#save-btn').on('click', function () {
        var pokemonTeam = getPokemonData();
        var $msg = $('#save-message'); // Element for status text

        // Check if team is empty
        var allEmpty = pokemonTeam.every(function (t) { return t.length === 0; });
        if (allEmpty) {
            $msg.text("Please select at least one type before saving.").removeClass('text-success').addClass('text-danger');
            return;
        }

        // Determine URL, Method, and Text based on editing mode
        // editingTeamId is global & defined in functions.js
        var url;
        var method;
        var loadingText;

        if (editingTeamId) {
            url = '/update/' + editingTeamId;
            method = 'PUT';
            loadingText = "Updating";
        } else {
            url = '/submit';
            method = 'POST';
            loadingText = "Saving";
        }

        // Set loading
        $msg.text(loadingText).removeClass('text-success text-danger').css('color', 'black');

        $.ajax({
            url: url,
            type: method,
            contentType: 'application/json',
            data: JSON.stringify({ types: pokemonTeam }),
            success: function (response) {
                $msg.text(response.message).removeClass('text-danger').addClass('text-success');

                // If editing, exit edit mode on success
                if (editingTeamId) {
                    resetBuilder();
                }
            },
            error: function (err) {
                console.error("Error saving:", err);
                $msg.text("Failed to save team.").removeClass('text-success').addClass('text-danger');
            }
        });
    });

    // Cancel Edit Button handler
    $('#cancel-edit-btn').on('click', function () {
        resetBuilder();
        var $msg = $('#save-message');
        $msg.text("Edit cancelled.").removeClass('text-success').addClass('text-danger');
    });

    // Delete Button handler
    $(document).on('click', '.delete-btn', function () {
        var teamId = $(this).data('id');
        // Confirm before deleting
        if (!confirm("Are you sure you want to delete this team?")) {
            return;
        }
        $.ajax({
            url: '/delete/' + teamId,
            type: 'DELETE',
            success: function (response) {
                // Reload list to reflect changes
                loadTeam();
            },
            error: function (err) {
                console.error("Error deleting:", err);
                alert("Failed to delete team.");
            }
        });
    });

    // Edit Button handler
    $(document).on('click', '.edit-btn', function () {
        var teamId = $(this).data('id');
        var teamData = $(this).data('types'); // Retrieve stored type data

        // Switch views
        $('#history-view').hide();
        $('#builder-view').fadeIn();

        // Load data into dropdowns
        populateBuilder(teamData);

        // Update UI state
        editingTeamId = teamId;
        $('#save-btn').text("Update Team").removeClass('btn-success').addClass('btn-warning');
        $('#cancel-edit-btn').show();
        $('#save-message').text("Editing team...").css('color', 'black');

        // Refresh matrix
        sendData();
    });

    // View Saved Data/History button
    $('#view-history-btn').on('click', function () {
        // If editing, cancel it when leaving
        if (editingTeamId) {
            resetBuilder();
        }

        $('#builder-view').hide();
        $('#history-view').fadeIn();
        loadTeam();
    });

    // Back Button
    $('#back-btn').on('click', function () {
        $('#history-view').hide();
        $('#builder-view').fadeIn();
    });
});