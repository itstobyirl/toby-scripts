from playwright.sync_api import sync_playwright
import time

def test_dfr():
    findings = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()
        
        # Test 1: Homepage load
        print("Testing homepage...")
        start = time.time()
        try:
            page.goto("https://dynasty-football-reference.com", timeout=30000)
            load_time = time.time() - start
            title = page.title()
            print(f"  OK Homepage loaded in {load_time:.2f}s")
            print(f"  Title: {title}")
            if load_time > 3:
                findings.append(f"SLOW: Homepage load {load_time:.2f}s")
        except Exception as e:
            findings.append(f"ERROR: Homepage failed - {str(e)}")
            print(f"  FAIL: {e}")
        
        # Take screenshot
        page.screenshot(path="/root/dfr_homepage.png")
        print("  Screenshot saved: /root/dfr_homepage.png")
        
        # Get all links and text
        print("\nAnalyzing page content...")
        links = page.query_selector_all("a")
        link_texts = []
        for link in links:
            href = link.get_attribute("href") or ""
            text = link.inner_text().strip()
            if text and len(text) < 50:
                link_texts.append((text, href))
        
        print(f"  Found {len(link_texts)} links with text")
        for text, href in link_texts[:15]:
            href_display = href[:50] if href else "(no href)"
            print(f"    - {text}: {href_display}")
        
        # Look for Chronicle in links
        chronicle_links = [(t, h) for t, h in link_texts if "chronicle" in t.lower() or "chronicle" in h.lower()]
        if chronicle_links:
            print(f"\n  Chronicle links found: {chronicle_links}")
            # Navigate to first chronicle link
            for text, href in chronicle_links:
                if href:
                    print(f"\nNavigating to Chronicle: {href}")
                    full_url = href if href.startswith("http") else f"https://dynasty-football-reference.com{href}"
                    page.goto(full_url, timeout=30000)
                    page.screenshot(path="/root/dfr_chronicle.png")
                    print("  Screenshot saved: /root/dfr_chronicle.png")
                    break
        
        # Test login
        print("\nLooking for login...")
        login_links = [(t, h) for t, h in link_texts if "log in" in t.lower() or "sign in" in t.lower() or "login" in h.lower()]
        if login_links:
            print(f"  Login links: {login_links}")
        else:
            print("  No login link found in text")
        
        # Look for pricing/billing
        print("\nLooking for pricing/billing...")
        pricing_links = [(t, h) for t, h in link_texts if any(x in t.lower() for x in ["price", "pricing", "upgrade", "pro", "premium", "billing"])]
        if pricing_links:
            print(f"  Pricing links: {pricing_links}")
            for text, href in pricing_links[:1]:
                if href:
                    print(f"\nNavigating to pricing: {href}")
                    full_url = href if href.startswith("http") else f"https://dynasty-football-reference.com{href}"
                    page.goto(full_url, timeout=30000)
                    page.screenshot(path="/root/dfr_pricing.png")
                    print("  Screenshot saved: /root/dfr_pricing.png")
        
        browser.close()
    
    print("\n=== SUMMARY ===")
    if findings:
        for f in findings:
            print(f"* {f}")
    else:
        print("No major issues detected")
    
    return findings

if __name__ == "__main__":
    test_dfr()
