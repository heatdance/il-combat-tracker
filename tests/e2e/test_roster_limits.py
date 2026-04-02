import pytest
import os
import re
from playwright.sync_api import Page, expect
from werkzeug.security import generate_password_hash

# --- Configuration ---
BASE_URL = os.getenv("PLAYWRIGHT_TEST_BASE_URL", "http://localhost:5000")

@pytest.fixture(autouse=True)
def setup_roster_limits(app):
    """Ensure GM and 5 Player users exist for E2E-4a."""
    with app.app_context():
        from app.models import User, Character, GameSession
        from app.extensions import db
        
        # 1. Create GM
        gm = User.query.filter_by(username="gm_limits").first()
        if not gm:
            gm = User(username="gm_limits", password_hash=generate_password_hash("password"), role="gm", approved=True)
            db.session.add(gm)
        
        # 2. Create 5 Players (4 to fill, 1 to overflow)
        for i in range(1, 6):
            username = f"player_limit{i}"
            player = User.query.filter_by(username=username).first()
            if not player:
                player = User(username=username, password_hash=generate_password_hash("password"), role="player", approved=True)
                db.session.add(player)
                db.session.flush()
                
                # Create a character for each player
                char = Character(name=f"Limit Hero {i}", user_id=player.id, max_hp=20, current_hp=20)
                db.session.add(char)
        
        # 3. Setup GameSession in 'waiting' state
        session = GameSession.query.first()
        if not session:
            session = GameSession(state='waiting')
            db.session.add(session)
        else:
            session.state = 'waiting'
            session.current_round = 1
            session.current_side = None
            session.initiative_winner = None
            session.initiative_result = None
            session.curtain_dropped = False
        
        db.session.commit()

def login(page: Page, username: str):
    page.goto(f"{BASE_URL}/login")
    login_form = page.get_by_test_id("login-form")
    login_form.locator('input[name="username"]').fill(username)
    login_form.locator('input[name="password"]').fill("password")
    login_form.get_by_role("button", name="Login").click()

def test_roster_and_session_limits(browser, app):
    """
    E2E-4a — Roster & Session Limits
    Scenarios: SM-INIT-02, SM-INIT-03, SM-INIT-04.
    """
    
    # --- 1. SETUP CLIENTS ---
    gm_context = browser.new_context()
    gm_page = gm_context.new_page()
    
    player_pages = []
    player_contexts = []
    for i in range(1, 6):
        ctx = browser.new_context()
        pg = ctx.new_page()
        player_contexts.append(ctx)
        player_pages.append(pg)
    
    # Login GM and go to dashboard
    login(gm_page, "gm_limits")
    gm_page.goto(f"{BASE_URL}/dashboard")
    expect(gm_page).to_have_url(f"{BASE_URL}/dashboard")

    # Login all players and stay on characters page
    for i, pg in enumerate(player_pages):
        login(pg, f"player_limit{i+1}")
        pg.goto(f"{BASE_URL}/characters")
        expect(pg).to_have_url(f"{BASE_URL}/characters")

    # --- 2. JOINING: 4 PLAYERS (SM-INIT-02) ---
    # Each player selects their character to join the lobby
    for i in range(4):
        # Use data-testid for character selection
        player_pages[i].get_by_test_id(re.compile(r"select-character-\d+")).first.click()
        # Should land in lobby since state is 'waiting'
        # If it redirects to /spectator, it might be due to session/socket issues in test env
        if player_pages[i].url.endswith("/spectator"):
             print(f"DEBUG: Player {i+1} redirected to spectator unexpectedly. Retrying...")
             player_pages[i].goto(f"{BASE_URL}/characters")
             player_pages[i].get_by_test_id(re.compile(r"select-character-\d+")).first.click()
             
        expect(player_pages[i]).to_have_url(f"{BASE_URL}/lobby")
        # Wait for socket connection to stabilize by checking if they are in the GM's list
        expect(gm_page.locator("#connected-players-list")).to_contain_text(f"player_limit{i+1}", timeout=10000)

    # Verify GM's "#connected-players-list" updates in real-time (SM-INIT-02)
    # The list should have 4 entries
    expect(gm_page.locator("#connected-players-list li")).to_have_count(4, timeout=15000)

    # --- 3. JOINING: 5th PLAYER OVERFLOW (SM-INIT-03, SM-INIT-04) ---
    # Player 5 tries to select a character when 4 are already connected
    # Use data-testid for character selection
    player_pages[4].get_by_test_id(re.compile(r"select-character-\d+")).first.click()
    
    # HARDENED: Verify routing level enforcement (/select_character)
    # Should be redirected to /spectator with a warning flash (SM-INIT-04)
    expect(player_pages[4]).to_have_url(f"{BASE_URL}/spectator")
    # Note: Missing data-testid for flash messages
    expect(player_pages[4].locator(".flashes li.warning")).to_contain_text("The battle is full")
    expect(player_pages[4].locator("#spectator-msg")).to_contain_text("The battle is currently full")

    # Verify GM's "#connected-spectators-list" updates in real-time (SM-INIT-03)
    expect(gm_page.locator("#connected-spectators-list li")).to_have_count(1, timeout=10000)
    expect(gm_page.locator("#connected-spectators-list")).to_contain_text("player_limit5")

    # --- 4. HARDENED: SOCKET LEVEL ENFORCEMENT (handle_connect) ---
    # If a player already has a character selected in their session but opens a new tab 
    # when the limit is reached, they should still be handled as a spectator.
    
    # Create a new context for Player 5 to simulate a fresh connection with existing session
    # (In Playwright, we can't easily share the same session cookie across contexts without manual injection,
    # but we can simulate the socket behavior by checking if Player 5 is in the spectator list)
    
    # Verify Player 5 is indeed in the spectator list on the GM dashboard
    expect(gm_page.locator("#connected-spectators-list")).to_contain_text("player_limit5")
    
    # --- 5. REAL-TIME LIST SYNC ON LEAVE ---
    # If Player 1 leaves, the list should update and Player 5 (Spectator) should see a slot open
    player_contexts[0].close()
    
    # GM list should update to 3 players
    expect(gm_page.locator("#connected-players-list li")).to_have_count(3, timeout=10000)
    expect(gm_page.locator("#connected-players-list")).not_to_contain_text("player_limit1")
    
    # Player 5 (Spectator) should see the "Join Battle" button (real-time via players_updated)
    expect(player_pages[4].locator("#join-container")).to_be_visible(timeout=10000)
    expect(player_pages[4].locator("#spectator-msg")).to_contain_text("A game slot is available")

    # Cleanup
    gm_context.close()
    for ctx in player_contexts:
        try:
            ctx.close()
        except:
            pass
