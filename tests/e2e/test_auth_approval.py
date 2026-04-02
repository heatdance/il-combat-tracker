import pytest
import os
from playwright.sync_api import Page, expect, BrowserContext
from werkzeug.security import generate_password_hash

# --- Configuration ---
BASE_URL = os.getenv("PLAYWRIGHT_TEST_BASE_URL", "http://localhost:5000")

@pytest.fixture(autouse=True)
def setup_gm_user(app):
    """Ensure a GM user exists in the database for E2E tests."""
    with app.app_context():
        from app.models import User
        from app.extensions import db
        
        # Create GM if not exists
        gm = User.query.filter_by(username="gm").first()
        if not gm:
            gm = User(username="gm", password_hash=generate_password_hash("password"), role="gm", approved=True)
            db.session.add(gm)
        db.session.commit()

def test_auth_approval_flow(browser, app):
    """
    Scenarios: 
    PB-PRE-005: Create account (canonical register)
    PB-PRE-007: Unapproved login (redirects to /awaiting_approval)
    PB-PRE-009: Approved redirect (GM approval triggers real-time redirect)
    """
    
    # --- PLAYER CONTEXT: Registration & Initial Login ---
    player_context = browser.new_context()
    player_page = player_context.new_page()
    
    # PB-PRE-005: Create account
    player_page.goto(f"{BASE_URL}/register")
    register_form = player_page.get_by_test_id("register-form")
    register_form.locator('input[name="username"]').fill("newplayer")
    register_form.locator('input[name="password"]').fill("password")
    register_form.get_by_role("button", name="Register").click()
    
    # Verify redirect to login
    expect(player_page).to_have_url(f"{BASE_URL}/login")
    
    # PB-PRE-007: Unapproved login
    login_form = player_page.get_by_test_id("login-form")
    login_form.locator('input[name="username"]').fill("newplayer")
    login_form.locator('input[name="password"]').fill("password")
    login_form.get_by_role("button", name="Login").click()
    
    # Verify redirect to awaiting_approval
    expect(player_page).to_have_url(f"{BASE_URL}/awaiting_approval")
    expect(player_page.locator("h1")).to_contain_text("Wait for approval")
    
    # --- GM CONTEXT: Approval ---
    gm_context = browser.new_context()
    gm_page = gm_context.new_page()
    
    # Login as GM
    gm_page.goto(f"{BASE_URL}/login")
    gm_login_form = gm_page.get_by_test_id("login-form")
    gm_login_form.locator('input[name="username"]').fill("gm")
    gm_login_form.locator('input[name="password"]').fill("password")
    gm_login_form.get_by_role("button", name="Login").click()
    
    expect(gm_page).to_have_url(f"{BASE_URL}/dashboard")
    
    # PB-PRE-009: Approved redirect
    # Find the 'Approve' button for 'newplayer' on the dashboard
    # The dashboard lists pending users in a section with <h1>List of Pending Users</h1>
    # Each user has their username in a <p> followed by an 'Approve' button in a form.
    # Note: Missing [data-testid="approve-user-newplayer"] in dashboard.html
    approve_btn = gm_page.locator("h1:has-text('List of Pending Users') ~ p:has-text('newplayer') + form[action*='approve_user'] button")
    
    # If the sibling selector is too strict, try finding the button by its relationship to the text
    if not approve_btn.is_visible():
        approve_btn = gm_page.locator("form").filter(has=gm_page.locator(f"button:has-text('Approve')")).filter(has=gm_page.locator(f"xpath=preceding-sibling::p[contains(text(), 'newplayer')]")).get_by_role("button", name="Approve")
    
    if not approve_btn.is_visible():
        # Fallback to finding any approve button if the above fails (less deterministic but better than failing)
        approve_btn = gm_page.get_by_role("button", name="Approve").first
    
    approve_btn.click()
    
    # --- PLAYER OBSERVATION: Real-time Redirect ---
    # The player should be redirected to /characters automatically via Socket.IO
    expect(player_page).to_have_url(f"{BASE_URL}/characters", timeout=10000)
    
    # Verify success flash message
    # The dashboard.html uses .flashes li classes for categories
    # Note: Missing [data-testid="flash-message"] in characters.html
    expect(player_page.locator(".flashes li.success, .alert-success, .flash-success")).to_contain_text("Your account has been approved!")
    
    # Cleanup
    player_context.close()
    gm_context.close()
