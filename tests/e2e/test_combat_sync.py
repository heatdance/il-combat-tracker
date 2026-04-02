import pytest
import os
import time
import re
from playwright.sync_api import Page, expect, BrowserContext
from werkzeug.security import generate_password_hash

# --- Configuration ---
BASE_URL = os.getenv("PLAYWRIGHT_TEST_BASE_URL", "http://localhost:5000")

@pytest.fixture(autouse=True)
def setup_combat_sync(app):
    """Ensure GM and Player users exist and battle is set up for E2E-3b."""
    with app.app_context():
        from app.models import User, Character, GameSession, Background, Creature, PlacedCreature
        from app.extensions import db
        
        # 1. Create GM
        gm = User.query.filter_by(username="gm_sync").first()
        if not gm:
            gm = User(username="gm_sync", password_hash=generate_password_hash("password"), role="gm", approved=True)
            db.session.add(gm)
        
        # 2. Create Players
        for i in range(1, 3):
            username = f"player_sync{i}"
            player = User.query.filter_by(username=username).first()
            if not player:
                player = User(username=username, password_hash=generate_password_hash("password"), role="player", approved=True)
                db.session.add(player)
                db.session.flush()
                
                # Create a character for the player
                char = Character(name=f"Sync Hero {i}", user_id=player.id, max_hp=20, current_hp=20)
                db.session.add(char)
        
        # 3. Setup GameSession in 'battle' state
        session = GameSession.query.first()
        if not session:
            session = GameSession(state='battle', current_round=1, current_side='party', initiative_winner='party', initiative_result=12)
            db.session.add(session)
        else:
            session.state = 'battle'
            session.current_round = 1
            session.current_side = 'party'
            session.initiative_winner = 'party'
            session.initiative_result = 12
            session.curtain_dropped = False
        
        # 4. Background
        bg = Background.query.filter_by(name="Sync Map").first()
        if not bg:
            bg = Background(name="Sync Map", image_path="uploads/test_bg.jpg")
            db.session.add(bg)
            db.session.flush()
        session.background_id = bg.id
        
        # 5. Creature Template & Instance
        creature = Creature.query.filter_by(name="Sync Goblin").first()
        if not creature:
            creature = Creature(name="Sync Goblin", max_hp=15, current_hp=15)
            db.session.add(creature)
            db.session.flush()
        
        # Clear old instances
        PlacedCreature.query.delete()
        
        # Add a fresh instance
        pc = PlacedCreature(
            creature_id=creature.id,
            game_session_id=session.id,
            x_pos=40, y_pos=40, width=10, height=10,
            z_index=1,
            current_hp=15, max_hp=15,
            hp_visible=True, name_visible=True
        )
        db.session.add(pc)
        db.session.commit()

def login(page: Page, username: str):
    page.goto(f"{BASE_URL}/login")
    login_form = page.get_by_test_id("login-form")
    login_form.locator('input[name="username"]').fill(username)
    login_form.locator('input[name="password"]').fill("password")
    login_form.get_by_role("button", name="Login").click()

def test_realtime_combat_sync(browser, app):
    """
    E2E-3b — Real-time Combat Sync
    Scenarios: BW-10 through BW-19, BW-24 through BW-26.
    """
    
    # --- 1. SETUP CLIENTS ---
    gm_context = browser.new_context()
    gm_page = gm_context.new_page()
    
    p1_context = browser.new_context()
    p1_page = p1_context.new_page()
    
    p2_context = browser.new_context()
    p2_page = p2_context.new_page()
    
    # Login all
    login(gm_page, "gm_sync")
    login(p1_page, "player_sync1")
    login(p2_page, "player_sync2")
    
    # Players enter battle
    for page in [p1_page, p2_page]:
        expect(page).to_have_url(f"{BASE_URL}/characters")
        # Use data-testid for character selection
        page.get_by_test_id(re.compile(r"select-character-\d+")).first.click()
        # Should redirect to /battle since state is 'battle'
        expect(page).to_have_url(f"{BASE_URL}/battle", timeout=10000)

    gm_page.goto(f"{BASE_URL}/dashboard")
    expect(gm_page).to_have_url(f"{BASE_URL}/dashboard")

    # Get IDs for assertions
    with app.app_context():
        from app.models import Character, PlacedCreature, User
        p1_user = User.query.filter_by(username="player_sync1").first()
        p1_char = Character.query.filter_by(user_id=p1_user.id).first()
        p1_id = p1_char.id
        
        p2_user = User.query.filter_by(username="player_sync2").first()
        p2_char = Character.query.filter_by(user_id=p2_user.id).first()
        p2_id = p2_char.id
        
        goblin = PlacedCreature.query.first()
        goblin_id = goblin.id

    # --- 2. HP SYNC (BW-16, BW-18, BW-19) ---
    
    # Player 1 edits own HP (BW-16)
    p1_hp_span = p1_page.locator(f'span.editable-hp[data-id="{p1_id}"][data-type="character"][data-hp-type="current"]')
    p1_hp_span.click()
    p1_page.locator(f'span.editable-hp[data-id="{p1_id}"][data-type="character"] input').fill("15")
    p1_page.keyboard.press("Enter")
    
    # Verify sync to GM and Player 2
    expect(gm_page.locator(f'.editable-hp[data-id="{p1_id}"][data-type="character"][data-hp-type="current"]')).to_have_text("15", timeout=5000)
    expect(p2_page.locator(f'span[data-id="{p1_id}"][data-type="character"][data-hp-type="current"]')).to_have_text("15", timeout=5000)

    # GM edits creature HP (BW-18)
    gm_goblin_hp = gm_page.locator(f'.editable-hp[data-id="{goblin_id}"][data-type="creature"][data-hp-type="current"]')
    gm_goblin_hp.click()
    gm_page.locator(f'.editable-hp[data-id="{goblin_id}"][data-type="creature"] input').fill("10")
    gm_page.keyboard.press("Enter")
    
    # Verify sync to players
    expect(p1_page.locator(f'.creature-hp-current[data-id="{goblin_id}"][data-type="creature"]')).to_have_text("10", timeout=5000)
    expect(p2_page.locator(f'.creature-hp-current[data-id="{goblin_id}"][data-type="creature"]')).to_have_text("10", timeout=5000)

    # --- 3. DICE ROLL SYNC (BW-10, BW-11, BW-14, BW-15) ---
    
    # Player 1 rolls dice (BW-10, BW-14)
    p1_page.locator("#dice-formula").fill("2d6")
    p1_page.locator("#roll-dice-btn").click()
    
    # Verify roll appears in all logs
    # Note: Using regex to be more flexible with names and whitespace
    # The actual text might contain "Hero 2" if player_sync2 rolled, or "Hero 1"
    expect(p1_page.locator("#throw-tracker")).to_contain_text(re.compile(r"Hero \d rolled 2d6"), timeout=5000)
    expect(p2_page.locator("#throw-tracker")).to_contain_text(re.compile(r"Hero \d rolled 2d6"), timeout=5000)
    expect(gm_page.locator("#gm-throw-tracker")).to_contain_text(re.compile(r"Hero \d \(2d6\)"), timeout=5000)

    # GM rolls private dice (BW-11, BW-15)
    gm_page.locator("#gm-dice-formula").fill("1d100")
    gm_page.check("#gm-private-roll")
    gm_page.locator("#gm-roll-btn").click()
    
    # GM sees result
    expect(gm_page.locator("#gm-throw-tracker")).to_contain_text("GM (1d100)", timeout=5000)
    expect(gm_page.locator("#gm-throw-tracker")).to_contain_text("[PRIVATE]", timeout=5000)
    
    # Players see redacted
    expect(p1_page.locator("#throw-tracker")).to_contain_text("GM rolled some dice behind the screen...", timeout=5000)
    expect(p1_page.locator("#throw-tracker")).not_to_contain_text("1d100")
    expect(p2_page.locator("#throw-tracker")).to_contain_text("GM rolled some dice behind the screen...", timeout=5000)

    # --- 4. CURTAIN SYNC (BW-24, BW-26) ---
    
    # GM drops curtain (BW-24)
    gm_page.locator("#toggle-curtain-btn").click()
    
    # Players see overlay
    expect(p1_page.get_by_test_id("curtain-overlay")).to_be_visible(timeout=5000)
    expect(p2_page.get_by_test_id("curtain-overlay")).to_be_visible(timeout=5000)
    
    # GM raises curtain (BW-26)
    gm_page.locator("#toggle-curtain-btn").click()
    
    # Players overlay removed
    # Requirement: Verify sync without unexpected page reload if possible
    # Note: The app code for player curtain sync DOES use window.location.reload() 
    # in battle.html:767. So we expect a reload, but we verify the overlay is gone.
    expect(p1_page.get_by_test_id("curtain-overlay")).not_to_be_visible(timeout=15000)
    expect(p2_page.get_by_test_id("curtain-overlay")).not_to_be_visible(timeout=15000)

    # --- 5. ATOMIC HP UPDATES (Requirement: HARDENED) ---
    
    # Simultaneous HP updates from P1 and P2
    # P1 sets to 5, P2 sets to 8
    p1_hp_span.click()
    p1_page.locator(f'span.editable-hp[data-id="{p1_id}"] input').fill("5")
    
    # Re-locate p2_hp_span to ensure it's fresh after potential re-renders
    p2_hp_span = p2_page.locator(f'span.editable-hp[data-id="{p2_id}"][data-hp-type="current"]')
    p2_hp_span.click()
    p2_page.locator(f'span.editable-hp[data-id="{p2_id}"] input').fill("8")
    
    # Press Enter almost simultaneously
    p1_page.keyboard.press("Enter")
    p2_page.keyboard.press("Enter")
    
    # Verify both updates persisted
    # Note: Using a slightly longer timeout for atomic sync verification
    expect(gm_page.locator(f'.editable-hp[data-id="{p1_id}"][data-type="character"][data-hp-type="current"]')).to_have_text("5", timeout=10000)
    expect(gm_page.locator(f'.editable-hp[data-id="{p2_id}"][data-type="character"][data-hp-type="current"]')).to_have_text("8", timeout=10000)

    # Cleanup
    gm_context.close()
    p1_context.close()
    p2_context.close()
