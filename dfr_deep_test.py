from playwright.sync_api import sync_playwright
import time

BASE = "https://dynasty-football-reference.com"

def test_user_flows():
    findings = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()
        
        # Track console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        
        print("=" * 50)
        print("DFR DEEP USER FLOW TESTING")
        print("=" * 50)
        
        # TEST 1: Onboarding Flow
        print("\n[TEST 1] Onboarding Flow")
        print("-" * 30)
        page.goto(f"{BASE}/onboarding", timeout=30000)
        page.screenshot(path="/root/dfr_onboarding.png")
        print(f"  URL: {page.url}")
        
        # Check what's on the onboarding page
        buttons = page.query_selector_all("button")
        for btn in buttons:
            text = btn.inner_text().strip()
            if text:
                print(f"  Button: {text}")
        
        # Look for ESPN/Sleeper league connect options
        espn = page.query_selector("text=ESPN")
        sleeper = page.query_selector("text=Sleeper")
        print(f"  ESPN connect option: {'YES' if espn else 'NO'}")
        print(f"  Sleeper connect option: {'YES' if sleeper else 'NO'}")
        
        # TEST 2: Pricing Page
        print("\n[TEST 2] Pricing Page")
        print("-" * 30)
        page.goto(f"{BASE}/pricing", timeout=30000)
        page.screenshot(path="/root/dfr_pricing.png")
        print(f"  URL: {page.url}")
        
        # Look for pricing tiers
        text_content = page.inner_text("body")
        if "free" in text_content.lower():
            print("  Free tier mentioned: YES")
        if "$" in text_content:
            # Find price mentions
            import re
            prices = re.findall(r'\$[\d.]+', text_content)
            if prices:
                print(f"  Prices found: {set(prices)}")
        
        # Look for upgrade/subscribe buttons
        upgrade_btn = page.query_selector("button:has-text('Upgrade'), button:has-text('Subscribe'), button:has-text('Get Pro')")
        print(f"  Upgrade button visible: {'YES' if upgrade_btn else 'NO'}")
        if upgrade_btn:
            print(f"    Button text: {upgrade_btn.inner_text()}")
        
        # TEST 3: Sign In Flow
        print("\n[TEST 3] Sign In Flow")
        print("-" * 30)
        page.goto(f"{BASE}/onboarding/account?mode=signin", timeout=30000)
        page.screenshot(path="/root/dfr_signin.png")
        print(f"  URL: {page.url}")
        
        # Check for login form elements
        email_input = page.query_selector("input[type='email'], input[name='email']")
        password_input = page.query_selector("input[type='password']")
        print(f"  Email input: {'YES' if email_input else 'NO'}")
        print(f"  Password input: {'YES' if password_input else 'NO'}")
        
        # TEST 4: Test actual login
        print("\n[TEST 4] Login Test (alecbrennan2@gmail.com)")
        print("-" * 30)
        if email_input and password_input:
            email_input.fill("alecbrennan2@gmail.com")
            password_input.fill("123456")
            time.sleep(0.5)
            
            # Look for submit button
            submit = page.query_selector("button[type='submit'], button:has-text('Sign In'), button:has-text('Log In')")
            if submit:
                print(f"  Submitting login...")
                submit.click()
                time.sleep(3)  # Wait for auth
                page.screenshot(path="/root/dfr_after_login.png")
                print(f"  After login URL: {page.url}")
                
                # Check if we're logged in
                if "dashboard" in page.url or "league" in page.url:
                    print("  LOGIN SUCCESS - reached dashboard/league page")
                elif "error" in page.url.lower() or "signin" in page.url:
                    print("  LOGIN FAILED - still on signin page")
                    findings.append("LOGIN: Failed to log in with test account")
        
        # TEST 5: Navigate around authenticated areas
        print("\n[TEST 5] Authenticated Navigation")
        print("-" * 30)
        
        # Try to access settings
        page.goto(f"{BASE}/settings", timeout=30000)
        page.screenshot(path="/root/dfr_settings.png")
        print(f"  Settings URL: {page.url}")
        if "signin" in page.url or "login" in page.url:
            print("  REDIRECTED to login - session not persisted")
            findings.append("AUTH: Settings redirects to login")
        
        # TEST 6: Chronicle Flow (the 80% drop-off issue!)
        print("\n[TEST 6] Chronicle Flow (KEY ISSUE)")
        print("-" * 30)
        
        # First let's see if there's a chronicle page
        page.goto(BASE, timeout=30000)
        chronicle_link = page.query_selector("a[href*='chronicle']")
        if chronicle_link:
            href = chronicle_link.get_attribute("href")
            print(f"  Chronicle link found: {href}")
            page.goto(href if href.startswith("http") else f"{BASE}{href}", timeout=30000)
            page.screenshot(path="/root/dfr_chronicle_page.png")
        else:
            # Chronicle might be in dashboard after login
            print("  No direct chronicle link on homepage")
            print("  Trying /chronicle directly...")
            page.goto(f"{BASE}/chronicle", timeout=30000)
            page.screenshot(path="/root/dfr_chronicle_direct.png")
            print(f"  /chronicle URL result: {page.url}")
        
        # Look for chronicle generation UI
        generate_btn = page.query_selector("button:has-text('Generate'), button:has-text('Create'), button:has-text('Build')")
        if generate_btn:
            print(f"  Generate button found: {generate_btn.inner_text()}")
        else:
            print("  No obvious generate button found")
        
        # TEST 7: Mobile Responsiveness
        print("\n[TEST 7] Mobile Responsiveness")
        print("-" * 30)
        page.set_viewport_size({"width": 375, "height": 667})
        page.goto(BASE, timeout=30000)
        page.screenshot(path="/root/dfr_mobile.png")
        
        # Check for hamburger menu
        hamburger = page.query_selector("[aria-label*='menu'], .hamburger, button:has-text('Menu')")
        print(f"  Mobile menu: {'YES' if hamburger else 'NO'}")
        
        # Check text overflow
        page.evaluate("""
            () => {
                const elements = document.querySelectorAll('*');
                let overflow = 0;
                elements.forEach(el => {
                    if (el.scrollWidth > el.clientWidth) overflow++;
                });
                return overflow;
            }
        """)
        
        # SUMMARY
        print("\n" + "=" * 50)
        print("CONSOLE ERRORS DETECTED:")
        print("=" * 50)
        if console_errors:
            for err in console_errors[:10]:
                print(f"  {err[:100]}")
            if len(console_errors) > 10:
                print(f"  ... and {len(console_errors) - 10} more")
            findings.append(f"CONSOLE: {len(console_errors)} errors detected")
        else:
            print("  None")
        
        print("\n" + "=" * 50)
        print("FINDINGS:")
        print("=" * 50)
        if findings:
            for f in findings:
                print(f"  * {f}")
        else:
            print("  No critical issues found")
        
        browser.close()
        
        return findings

if __name__ == "__main__":
    test_user_flows()
