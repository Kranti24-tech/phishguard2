"""
Test script to debug URL scanner
"""
import requests
import socket
import time
from urllib.parse import urlparse

def test_url(url):
    """Test a URL and show all details"""
    print(f"\n{'='*70}")
    print(f"Testing: {url}")
    print(f"{'='*70}")
    
    # Add https if needed
    if not url.startswith('http'):
        url = 'https://' + url
    
    parsed = urlparse(url)
    domain = parsed.netloc
    
    print(f"Parsed URL: {url}")
    print(f"Domain: {domain}")
    
    # Test DNS
    try:
        ip = socket.gethostbyname(domain)
        print(f"✅ DNS: Resolved to {ip}")
        dns_ok = True
    except:
        print(f"❌ DNS: Failed to resolve")
        dns_ok = False
        return
    
    # Test HTTP
    try:
        start = time.time()
        response = requests.get(url, timeout=10, allow_redirects=True)
        elapsed = (time.time() - start) * 1000
        
        print(f"✅ HTTP Status: {response.status_code}")
        print(f"⏱️  Response Time: {elapsed:.2f} ms")
        print(f"🔗 Final URL: {response.url}")
        print(f"🔒 Protocol: {'HTTPS' if response.url.startswith('https') else 'HTTP'}")
        print(f"📦 Server: {response.headers.get('Server', 'Unknown')}")
        
        reachable = 200 <= response.status_code < 400
        is_https = response.url.startswith('https://')
        
        print(f"\n--- Analysis ---")
        print(f"Reachable: {reachable}")
        print(f"SSL Valid: {is_https and reachable}")
        
        # Calculate score
        score = 0
        if dns_ok: score += 20
        if reachable: score += 30
        if is_https and reachable: score += 30
        if response.status_code == 200: score += 20
        
        print(f"Security Score: {score}/100")
        
    except Exception as e:
        print(f"❌ Error: {e}")

# Test multiple URLs
test_url("google.com")
test_url("example.com")
test_url("github.com")
test_url("fakeinvalid12345.com")
