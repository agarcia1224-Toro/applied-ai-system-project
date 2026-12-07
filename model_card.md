# Model Card: AI-Assisted Game Selections

## System scope

Game Selections is a Streamlit collection of Number Guessing Game, Snake, Mine Sweeper, Space Invaders, and Pac-Man. AI helped draft and revise the software during development, but the running app does not call an AI model. Game outcomes are produced by ordinary Python and JavaScript rules, so this project does not have model accuracy or confidence scores to report.

## Limitations and biases

- The automated suite covers deterministic Python helpers, not the browser-based canvas games, animation, keyboard handling, fullscreen behavior, or the complete Streamlit experience.
- Pac-Man's ghosts use simplified pursuit behavior. The game resembles the arcade layout, but it is not a full arcade emulation.
- Difficulty settings were chosen during development, not calibrated with a broad group of players. They may be too easy or hard for some people.
- Several visual cues rely on color, especially Mine Sweeper number colors and Pac-Man's frightened ghosts. Players with color-vision differences may have trouble distinguishing them; shapes, labels, and text cues should remain available too.
- The Number Guessing Game includes Developer Debug Info that displays the secret. This is useful for a debugging exercise but would undermine a public competitive game.

## Potential misuse and prevention

This is a low-risk recreational project and does not use a model to make decisions about people. A plausible misuse is presenting it as an AI-powered game even though the game outputs are rule-based. The README states this distinction. Another is using the debug view to reveal the secret during play; disable that panel before using the game in a competition or public deployment.

## Reliability testing and surprises

The current automated suite reports **18 passed** with `python -m pytest -q`. It checks difficulty ranges, parsing valid and invalid guesses, higher/lower/win outcomes, score updates, Mine Sweeper mine placement and neighbor counts, first-click safety, and flood reveal behavior around flags. The exact run is recorded in `test_results.txt`.

The tests do not establish that all five games work in every browser or that their animations and controls are correct. Manual play is still needed for those checks. A surprising issue was that an older test file compared `check_guess` directly to a string even though the function returns an `(outcome, message)` tuple. The previous test-results note therefore did not describe the current test contract. Updating the tests to check the actual tuple and adding focused rule tests produced a meaningful current result.

## Human-AI collaboration

I accepted the AI's suggestion to move the deterministic game rules into `logic_utils.py`. That made the rules testable without importing the Streamlit interface and led to checks for both number guessing and Mine Sweeper.

I did not keep the original guess parser behavior as written. It converted decimal input with `int(float(raw))`, which silently changed a guess like `14.5` into `14`. I revised the parser to reject fractional and non-finite values so the game gives a clear error instead of changing a player's input.