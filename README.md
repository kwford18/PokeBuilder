# PokéBuilder
### Analyzes your Pokémon team's type composition for weaknesses and recommendations!
### Built for the final project of UO's CS 322 course

## PROJECT SUMMARY
PokéBuilder is a web app for analyzing your Pokémon team's type matchup and finding critical weaknesses. The user inputs the types of their team members, and PokéBuilder creates a matrix showing each Pokémon's weaknesses and resistances, with the correlating damage multipler.  
  
PokéBuilder offers two additional pieces of information for the user:
- Critical Weaknesses: What types are most effective against your team.
- Recommendations: Which types to add to your team for better coverage.
  
This information is calculated asynchronously on the Flask backend.

## FEATURES
- *Dynamic Team Builder:* Select primary and secondary types for up to 6 Pokémon using interactive dropdowns.
- *Real-Time Type Analysis with AJAX:* Instantly calculates the team's defensive profile, highlighting critical weaknesses (e.g., 4x damage) and resistances.
- *Smart Recommendations:* Algorithmically suggests specific Pokémon types to add to your team to cover identified weaknesses.
- *Save & Manage Teams:* Save with the __Save Team to DB__ button to save your team composition to MongoDB, along with the weaknesses and recommendations. (CRUD functionality)
- *Team History & Editing:* View a list of all saved teams, delete old ones, or load them back into the builder for further editing (CRUD functionality).
- *REST API Endpoints:* Supports several REST API endpoints for querying MongoDB data (see below)


## TECH STACK
- Frontend: HTML5, Bootstrap 5.3.0, jQuery 3.6.0
- Backend: Flask (v3.0.0)
- Database: MongoDB (v4.4)
- Containerization: Docker (Docker Compose)
- Language: Python 3.9

## HOW TO RUN LOCALLY
1. Ensure you have Docker installed (including Docker Desktop if necessary)
2. Clone this repository
3. Navigate to the project root directory
4. Navigate to the `PokeBuilder` directory: `cd PokeBuilder`
5. Create a credentials file using the provided skeleton (skeleton-credentials.ini)
6. Run the following:
``` bash
docker compose up --build
```
7. Open your browser to http://localhost:5000

**Please Note** PokéBuilder uses port 5000 by default. To change this, pokebuilder_flask.py and docker-compose.yml must be changed.

## HOW TO RUN TESTS
Manual Testing:
- Open the web interface.
- Select types for up to 6 Pokémon.
- Verify the "Coverage Matrix" updates automatically.
- Click "Save Team" and verify the green success message.
- Click "View Saved Teams" to verify the data persisted to MongoDB.
- Test the "Edit" and "Delete" buttons in the history view.
- Use `curl` to test the REST endpoints and verify the data matches
  
Unit Tests:
- Install requirements: `pip install -r requirements.txt`
- Navigate to the **PokeBuilder** directory: `cd PokeBuilder`
- Run the noesetests with the following command:
``` bash
nosetests
```
- Verify all tests passed

## REST API Endpoints
PokéBuilder has several REST API endpoints:
- /listAll -> Lists the team composition, weaknesses, and recommendations
- /listWeakness -> Only lists the weaknesses for a given Pokémon team (including dual-types)
- listResistance -> Only lists the resistances for a given Pokémon team (including dual-types)
- listImmune -> Only lists immunities for a given Pokémon team (including dual-types)

## PROJECT QUESTIONS
### What is cool about your project? (Be concrete: what makes it unique or interesting?)
This project is readily applicable to lots of people, myself included. The Pokémon type chart can be confusing and PokéBuilder presents the weaknesses your team may have in a clear fashion.
While there are similar tools out there, this is unique because it gives the user recommendations based on their team's biggest weaknesses.  
  
It is also interesting because it combines a few different functionalities:
- Creating a type chart to analyze weaknesses
- Giving recommendations
- Saving teams for competitive list building
- Providing REST API endpoints for potential integration with other tools

All of these combine with a simple UI to make it easy and powerful to use.
It also uses AJAX via jQuery, so this all happens without reloading the page!

### What AI tool(s) did you use, and for what specific tasks (e.g., prompt generation, code completion, text generation, model inference)? Include exact prompts or model endpoints you used (if not secret).
I used Google Gemini 3.0. It was used in the following ways:
- Refining ideas for the project
- Scaffolding a basic Flask app
- Frontend assitance with Boostrap and jQuery
- Debugging assistance, primarily with Docker

*See the section below titled "AI Prompts & Usage" for a more detailed summary.*

### What did you learn by applying the code / building the project?
Arguably the most important skill I *reinforced* was practicing Table Driven Design. While this isn't a new skill I learned during this project, I did utilize it when creating the type matchup data structure, as well as the logic for the interaction between types. Doing this allows PokéBuilder to be more easily improved, maintained, tested, and debugged (since adding/modifying types is trivial in their current structure).

Another important skill I gained was creating and managing different routes. PokéBuilder has not only GET and POST routes, but also PUT and DELETE, offering full CRUD capabilities.
This was my first time using PUT, and it was very educational trying to integrate it with MongoDB.

### What were the main technical challenges? How did you solve them?
The most obvious challenge was figuring out how to represent all 18 Pokémon types (excluding Stellar, as it is not relevant to standard play). Each type has unique interactions with each other (and often itself). At first I was going to utilize the unofficial [PokéAPI](https://pokeapi.co/), but I quickly realized this was not the correct approach for this project.  
Instead, I enlisted the help of a fellow Pokémon fan: my brother. He helped me model the type interactions as simple integer math, at which point I tested a few different implementations to translate the mathematical logic into programming. I settled on nested dictionaries for their easy lookup capabilities and clear structure.

Another challenge I ran across was a data consistency problem. When I attempted to add the "Edit" feature to the frontend, the application crashed. I found out this was because the database was still loading old team schemas. To solve this, I cleared the old entries from the database, as they held no important information.