"""
URL Existence Scanner - Flask Application
Checks if a URL exists and is reachable
"""

from flask import Flask, render_template, request, jsonify
import requests
import socket
import ssl
import time
from urllib.parse import urlparse, urlunparse
from datetime import datetime
import re

app = Flask(__name__)

# Set timeout for requests
TIMEOUT = 10

def normalize_url(url):
    """
    Normalize URL by adding https:// if protocol is missing
    """
    url = url.strip()
    
    # Remove any leading/trailing slashes or whitespace
    url = url.strip('/')
    
    # If no protocol specified, add https://
    if not re.match(r'^https?://', url, re.IGNORECASE):
        url = 'https://' + url
       
    
    # Ensure the URL is properly formatted
    # This handles cases like "https://example.com/" vs "https://example.com"
    parsed = urlparse(url)
    
    # Reconstruct URL to ensure it's valid
    if parsed.scheme and parsed.netloc:
        return url
    elif parsed.scheme and not parsed.netloc and parsed.path:
        # Case where URL might be parsed incorrectly
        # e.g., "https://example.com" might be parsed as scheme only
        return url
    else:
        # Try to fix by re-adding protocol
        return 'https://' + url.replace('https://', '').replace('http://', '')
    
    return url

def check_dns_resolution(domain):
    """
    Check if domain resolves via DNS lookup
    Returns: (resolved: bool, ip_address: str or None)
    """
    try:
        ip_address = socket.gethostbyname(domain)
        return True, ip_address
    except socket.gaierror:
        return False, None
    except Exception as e:
        return False, str(e)

def check_url_reachability(url):
    """
    Check if URL is reachable and get detailed analysis
    Returns dictionary with status, code, final_url, headers, timing, and more
    """
    # Initialize with default values
    result = {
        'reachable': False,
        'status_code': None,
        'final_url': url,
        'error': None,
        'redirect_count': 0,
        'response_time': None,
        'content_type': 'Unknown',
        'server': 'Unknown',
        'content_length': 'Unknown',
        'ssl_valid': False,
        'protocol': 'Unknown',
        'redirect_chain': []
    }
    
    try:
        # Measure response time and make request
        start_time = time.time()
        response = requests.get(url, timeout=TIMEOUT, allow_redirects=True, stream=True)
        elapsed_time = (time.time() - start_time) * 1000
        
        # Store response time
        result['response_time'] = round(elapsed_time, 2)
        
        # Store basic response info
        result['status_code'] = response.status_code
        result['final_url'] = response.url
        result['redirect_count'] = len(response.history)
        
        # Extract header information
        result['content_type'] = response.headers.get('Content-Type', 'Unknown')
        result['server'] = response.headers.get('Server', 'Unknown')
        result['content_length'] = response.headers.get('Content-Length', 'Unknown')
        
        # Determine if URL is reachable (2xx and 3xx status codes)
        is_reachable = (200 <= response.status_code < 400)
        result['reachable'] = is_reachable
        
        # Determine protocol
        is_https = response.url.startswith('https://')
        result['protocol'] = 'HTTPS' if is_https else 'HTTP'
        
        # SSL is valid ONLY if using HTTPS AND connection succeeded
        result['ssl_valid'] = is_https and is_reachable
        
        # Set error message for non-2xx/3xx responses
        if not is_reachable:
            result['error'] = f"HTTP {response.status_code} - {response.reason}"
        
        # Build redirect chain if redirects occurred
        if response.history:
            for i, resp in enumerate(response.history, 1):
                result['redirect_chain'].append({
                    'step': i, 
                    'url': resp.url,
                    'status': resp.status_code
                })
            
    except requests.exceptions.SSLError as e:
        result['error'] = "SSL Certificate Error - Invalid or untrusted certificate"
        result['ssl_valid'] = False
        result['protocol'] = 'HTTPS (SSL Failed)'
        
    except requests.exceptions.Timeout:
        result['error'] = "Connection Timeout - Server took too long to respond"
        result['ssl_valid'] = False
        
    except requests.exceptions.ConnectionError as e:
        result['error'] = "Connection Failed - Unable to reach server"
        result['ssl_valid'] = False
        
    except requests.exceptions.TooManyRedirects:
        result['error'] = "Too Many Redirects - Possible redirect loop"
        result['ssl_valid'] = False
        
    except requests.exceptions.InvalidURL:
        result['error'] = "Invalid URL Format"
        result['ssl_valid'] = False
        
    except Exception as e:
        result['error'] = f"Unexpected Error: {str(e)}"
        result['ssl_valid'] = False
    
    return result

def scan_url(url):
    """
    Main function to scan URL and return complete detailed analysis
    """
    # Record scan start time
    scan_start = datetime.now()
    
    # Normalize the URL
    normalized_url = normalize_url(url)
    
    # Parse URL to get domain and path
    parsed = urlparse(normalized_url)
    
    # Extract domain properly
    if parsed.netloc:
        domain = parsed.netloc
    else:
        # Fallback: if no netloc, try to parse from path
        domain = parsed.path.split('/')[0] if parsed.path else ''
    
    # Remove port if present in domain
    if ':' in domain:
        domain = domain.split(':')[0]
    
    # Get path, default to '/'
    path = parsed.path if parsed.path else '/'
    
    # Initialize result dictionary with enhanced fields
    scan_result = {
        'original_url': url,
        'checked_url': normalized_url,
        'domain': domain,
        'path': path,
        'dns_resolved': False,
        'ip_address': None,
        'reachable': False,
        'status_code': None,
        'final_url': None,
        'redirect_count': 0,
        'response_time': None,
        'content_type': None,
        'server': None,
        'content_length': None,
        'ssl_valid': None,
        'protocol': None,
        'redirect_chain': [],
        'error': None,
        'scan_timestamp': scan_start.strftime('%d %m %Y %H:%M:%S'),
        'security_score': 0
    }
    
    # Validate domain is not empty
    if not domain or domain == '':
        scan_result['error'] = "Invalid URL: Could not extract domain name"
        return scan_result
    
    # Step 1: Check DNS resolution
    dns_resolved, ip_address = check_dns_resolution(domain)
    scan_result['dns_resolved'] = dns_resolved
    scan_result['ip_address'] = ip_address if dns_resolved else None
    
    if not dns_resolved:
        scan_result['error'] = f"Domain '{domain}' does not resolve (DNS lookup failed)"
        return scan_result
    
    # Step 2: Check URL reachability and get detailed info
    reachability = check_url_reachability(normalized_url)
    scan_result.update(reachability)
    
    # Calculate security score (0-100)
    security_score = 0
    
    # Component 1: DNS Resolution (20 points)
    if scan_result['dns_resolved'] == True:
        security_score += 20
    
    # Component 2: URL Reachable (30 points)
    if scan_result['reachable'] == True:
        security_score += 30
    
    # Component 3: SSL/HTTPS Valid (30 points)
    # Only count if ssl_valid is explicitly True
    if scan_result['ssl_valid'] == True:
        security_score += 30
    
    # Component 4: Perfect HTTP 200 Response (20 points)
    if scan_result['status_code'] == 200:
        security_score += 20
    
    scan_result['security_score'] = security_score
    
    # Debug output
    print(f"\n{'='*60}")
    print(f"Scan Results for: {url}")
    print(f"{'='*60}")
    print(f"Domain: {scan_result['domain']}")
    print(f"DNS Resolved: {scan_result['dns_resolved']}")
    print(f"Reachable: {scan_result['reachable']}")
    print(f"SSL Valid: {scan_result['ssl_valid']}")
    print(f"Status Code: {scan_result['status_code']}")
    print(f"Security Score: {scan_result['security_score']}/100")
    if scan_result['error']:
        print(f"Error: {scan_result['error']}")
    print(f"{'='*60}\n")
    
    return scan_result

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    """
    API endpoint to scan URL
    Expects JSON: {"url": "example.com"}
    Returns JSON with scan results
    """
    data = request.get_json()
    url = data.get('url', '').strip()
    
    # Validate input
    if not url:
        return jsonify({'error': 'Please enter a URL'}), 400
    
    # Scan the URL
    result = scan_url(url)
    
    return jsonify(result)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🔍 URL Existence Scanner")
    print("="*60)
    print("Server starting on http://127.0.0.1:5000")
    print("Press CTRL+C to quit")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
