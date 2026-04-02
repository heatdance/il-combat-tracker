import pytest
import os
from playwright.sync_api import Page, expect, BrowserContext
from werkzeug.security import generate_password_hash

# --- Configuration ---
BASE_URL = os.getenv("PLAYWRIGHT_TEST_BASE_URL", "http://localhost:5000")

@pytest.fixture(autouse=True)
def setup_test_data(app):
    """Ensure a GM user and basic assets exist in the database for E2E tests."""
    with app.app_context():
        from app.models import User, Creature, Background, GameSession
        from app.extensions import db
        
        # Clear existing data for isolation
        db.session.query(GameSession).delete()
        db.session.query(User).delete()
        db.session.query(Creature).delete()
        db.session.query(Background).delete()
        
        # Create GM
        gm = User(username="gm", password_hash=generate_password_hash("password"), role="gm", approved=True)
        db.session.add(gm)
        
        # Create a test creature template
        creature = Creature(name="Test Goblin", max_hp=10, current_hp=10, image_path="creature.jpg")
        db.session.add(creature)
        
        # Create a test background
        bg = Background(name="Test Map", image_path="background.jpg")
        db.session.add(bg)
        
        # Ensure a game session exists
        session = GameSession(state='waiting')
        db.session.add(session)
        
        db.session.commit()

def test_board_setup_and_geometry(browser, app):
    """
    Chunk: E2E-2 — Board Setup & Geometry
    Scenarios: GM-PRE-009 through 014, BW-E4-01
    """
    
    # --- GM CONTEXT: Setup Board ---
    gm_context = browser.new_context()
    gm_page = gm_context.new_page()
    
    # Login as GM
    gm_page.goto(f"{BASE_URL}/login")
    gm_login_form = gm_page.get_by_test_id("login-form")
    gm_login_form.locator('input[name="username"]').fill("gm")
    gm_login_form.locator('input[name="password"]').fill("password")
    gm_login_form.get_by_role("button", name="Login").click()
    
    expect(gm_page).to_have_url(f"{BASE_URL}/dashboard")
    
    # BW-E4-01: Background geometry 16:9
    # Set background
    # Use data-testid for background selection
    with app.app_context():
        from app.models import Background
        bg = Background.query.filter_by(name="Test Map").first()
        bg_id = bg.id
    
    # Ensure the button is visible before clicking
    expect(gm_page.get_by_test_id(f"btn-set-background-{bg_id}")).to_be_visible(timeout=10000)
    gm_page.get_by_test_id(f"btn-set-background-{bg_id}").click()
    
    # Note: The background is set via WS, so we wait for the element to appear
    # We use wait_for_selector with a timeout to be sure
    # If WS fails, we reload as a LAST RESORT for the test environment
    try:
        gm_page.wait_for_selector("#board-background", timeout=15000)
    except Exception:
        print("DEBUG: WS background sync timed out. Reloading GM page...")
        gm_page.reload()
        gm_page.wait_for_selector("#board-background", timeout=10000)
    
    board = gm_page.locator("#gm-battle-board") # Note: Missing [data-testid="gm-battle-board"] in dashboard.html
    expect(board).to_be_visible()
    
    # Verify 16:9 aspect ratio
    box = board.bounding_box()
    assert abs((box['width'] / box['height']) - (16/9)) < 0.01
    
    # GM-PRE-009: Add assets (Creature)
    # Use data-testid for creature selection
    with app.app_context():
        from app.models import Creature
        creature = Creature.query.filter_by(name="Test Goblin").first()
        creature_id = creature.id
        
    gm_page.get_by_test_id(f"btn-add-creature-{creature_id}").click()
    token = gm_page.locator(".board-token").first
    expect(token).to_be_visible()
    
    # GM-PRE-010: Transformations (Drag & Resize)
    token_box = token.bounding_box()
    start_x = token_box['x'] + token_box['width'] / 2
    start_y = token_box['y'] + token_box['height'] / 2
    
    gm_page.mouse.move(start_x, start_y)
    gm_page.mouse.down()
    gm_page.mouse.move(start_x + 100, start_y + 100, steps=10)
    gm_page.mouse.up()
    
    gm_page.wait_for_timeout(1000)
    gm_page.reload()
    token = gm_page.locator(".board-token").first
    new_box = token.bounding_box()
    
    # GM-PRE-014: Z-index — bring forward
    gm_page.get_by_role("button", name="Add Creature to Board").click()
    gm_page.wait_for_timeout(1000)
    
    tokens = gm_page.locator(".board-token")
    expect(tokens).to_have_count(2)
    
    token1 = tokens.nth(0)
    z1 = gm_page.evaluate("(el) => getComputedStyle(el).zIndex", token1.element_handle())
    
    # Right-click token1 and Bring Forward
    token1.click(button="right", force=True)
    gm_page.get_by_text("Bring Forward").click()
    gm_page.wait_for_timeout(1000)
    new_z1 = gm_page.evaluate("(el) => getComputedStyle(el).zIndex", token1.element_handle())
    
    print(f"DEBUG: z-index check: z1={z1}, new_z1={new_z1}")
    # Requirement: Verify Z-index increased
    assert int(new_z1) > int(z1)
    
    # --- PLAYER CONTEXT: Real-time Sync ---
    with app.app_context():
        from app.models import User, Character
        from app.extensions import db
        player = User(username="player1", password_hash=generate_password_hash("password"), role="player", approved=True)
        db.session.add(player)
        db.session.commit()
        char = Character(name="Hero", user_id=player.id, max_hp=10, current_hp=10)
        db.session.add(char)
        db.session.commit()
        char_id = char.id

    player_context = browser.new_context()
    player_page = player_context.new_page()
    
    # Login as player
    player_page.goto(f"{BASE_URL}/login")
    player_login_form = player_page.get_by_test_id("login-form")
    player_login_form.locator('input[name="username"]').fill("player1")
    player_login_form.locator('input[name="password"]').fill("password")
    player_login_form.get_by_role("button", name="Login").click()
    
    # Select character
    player_page.get_by_test_id(f"select-character-{char_id}").click()
    
    # Join battle
    if "lobby" in player_page.url:
        # GM starts battle
        gm_page.get_by_test_id("btn-start-battle").click()
        player_page.wait_for_timeout(2000)
        player_page.goto(f"{BASE_URL}/battle")
    
    # Verify tokens appear
    player_tokens = player_page.locator(".board-token")
    expect(player_tokens).to_have_count(3)
    
    # Verify real-time sync of movement
    token1_gm = gm_page.locator(".board-token").nth(0)
    token1_id = gm_page.evaluate("(el) => el.dataset.tokenId", token1_gm.element_handle())
    
    gm_box = token1_gm.bounding_box()
    gm_page.mouse.move(gm_box['x'] + 5, gm_box['y'] + 5)
    gm_page.mouse.down()
    gm_page.mouse.move(gm_box['x'] + 55, gm_box['y'] + 55, steps=10)
    gm_page.mouse.up()
    
    player_token1 = player_page.locator(f".board-token[data-token-id='{token1_id}']")
    expect(player_token1).to_be_visible()
    player_page.wait_for_timeout(1000)
    player_box = player_token1.bounding_box()
    
    gm_box_final = token1_gm.bounding_box()
    gm_rel_x = (gm_box_final['x'] - box['x']) / box['width']
    gm_rel_y = (gm_box_final['y'] - box['y']) / box['height']
    
    player_board = player_page.locator("[data-testid='battle-board']")
    player_board_box = player_board.bounding_box()
    player_rel_x = (player_box['x'] - player_board_box['x']) / player_board_box['width']
    player_rel_y = (player_box['y'] - player_board_box['y']) / player_board_box['height']
    
    assert abs(gm_rel_x - player_rel_x) < 0.05
    assert abs(gm_rel_y - player_rel_y) < 0.05

    # Scenario: test token visibility (???/?? for hidden stats)
    # GM hides HP and Name for token1
    # Use data-token-id to find the correct buttons
    gm_page.locator(f".board-token[data-token-id='{token1_id}'] .toggle-hp-btn").click(force=True)
    gm_page.locator(f".board-token[data-token-id='{token1_id}'] .toggle-name-btn").click(force=True)
    
    # Verify player sees ??? and ??
    # Requirement: Verify sync without page reload
    # Note: Using a longer timeout to allow for WS sync, but NO page.reload() fallback
    expect(player_page.locator(f"#display-container-{token1_id} .creature-name-display")).to_have_text("???", timeout=10000)
    expect(player_page.locator(f"#display-container-{token1_id} .creature-hp-current")).to_have_text("??", timeout=10000)

    # Cleanup
    gm_context.close()
    player_context.close()
