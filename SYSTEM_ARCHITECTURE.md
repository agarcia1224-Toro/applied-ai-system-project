# System Architecture

This project is an AI-assisted collection of browser games. The AI helped create the code; it does not make game decisions while the app is running.

```mermaid
flowchart LR
    Human[Human player and reviewer]
    Browser[Browser input: guesses, settings, keys, and buttons]
    App[Streamlit app.py and game-tab router]

    Human -->|selects a game and provides input| Browser
    Browser --> App

    App --> GuessUI[Number Guessing Game UI]
    GuessUI <--> GuessState[(Streamlit session state)]
    GuessUI --> Parse[parse_guess in logic_utils.py]
    Parse --> Logic[check_guess and update_score in logic_utils.py]
    Logic --> GuessOutput[Hints, score, and win or loss]
    GuessOutput --> Human

    App --> MineUI[Mine Sweeper UI]
    MineUI <--> MineState[(Board, flags, and revealed cells in session state)]
    MineUI --> MineLogic[Mine placement, adjacency, and reveal helpers in logic_utils.py]
    MineLogic --> MineOutput[Updated grid and game result]
    MineOutput --> Human

    App --> CanvasUI[Snake, Space Invaders, and Pac-Man]
    CanvasUI -->|HTML and JavaScript via components.html| CanvasLoop[Canvas game loop]
    Browser -->|keyboard or on-screen controls| CanvasLoop
    CanvasLoop --> CanvasOutput[Canvas, score, lives, and game status]
    CanvasOutput --> Human

    subgraph Verification[Checking the AI-assisted work]
        AI[AI coding assistant at development time]
        Source[App and game logic]
        Pytest[pytest: tests/test_game_logic.py]
        Assertions[Assertions for shared game rules]
        Review[Human plays games and reviews behavior]
        AI -->|drafts or changes| Source
        Source --> Pytest
        Pytest --> Assertions
        Assertions -->|18 passing checks| Review
        Source -->|running app| Review
        Review -->|feedback and fixes| Source
    end
```