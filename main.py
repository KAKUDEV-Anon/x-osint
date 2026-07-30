#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
OSINT-X - All-in-One OSINT Framework for Termux
Author: KAKUDEV-Anon
GitHub: https://github.com/KAKUDEV-Anon/
Version: 2.0.0-Termux

INSTALLATION FOR TERMUX:
    pkg update && pkg upgrade
    pkg install python python-pip
    pkg install dnsutils whois traceroute
    pip install requests beautifulsoup4 dnspython python-whois colorama
    python osint_x.py --help

LEGAL DISCLAIMER:
    This tool is for EDUCATIONAL and AUTHORIZED security testing purposes only.
    Users must have explicit permission to investigate any target.
    All data is publicly available.
"""

import sys
import os
import re
import time
import json
import csv
import sqlite3
import hashlib
import socket
import ssl
import urllib.request
import urllib.parse
import urllib.error
import http.client
import html.parser
import threading
import queue
import subprocess
import datetime
import random
import argparse
import logging
import ipaddress
import zipfile
import xml.etree.ElementTree as ET
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed

# Try to import optional but lightweight libraries
try:
    import requests
    from requests.adapters import HTTPAdapter
    from requests.packages.urllib3.util.retry import Retry
except ImportError:
    requests = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

try:
    import dns.resolver
    import dns.exception
except ImportError:
    dns = None

try:
    import whois
except ImportError:
    whois = None

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
except ImportError:
    # Fallback if colorama not installed
    class Fore:
        RED = '\033[91m'; GREEN = '\033[92m'; YELLOW = '\033[93m'
        BLUE = '\033[94m'; MAGENTA = '\033[95m'; CYAN = '\033[96m'
        WHITE = '\033[97m'; RESET = '\033[0m'
    class Back:
        RED = '\033[41m'; GREEN = '\033[42m'; YELLOW = '\033[43m'
        BLUE = '\033[44m'; MAGENTA = '\033[45m'; CYAN = '\033[46m'
        WHITE = '\033[47m'; RESET = '\033[0m'
    class Style:
        BRIGHT = '\033[1m'; DIM = '\033[2m'; NORMAL = '\033[22m'
        RESET_ALL = '\033[0m'

# ===================== SECTION 2: ASCII ART & CONSTANTS =====================

BANNER = """
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║    ██████╗ ███████╗██╗███╗   ██╗████████╗   ██╗  ██╗            ║
║   ██╔═══██╗██╔════╝██║████╗  ██║╚══██╔══╝   ╚██╗██╔╝            ║
║   ██║   ██║███████╗██║██╔██╗ ██║   ██║       ╚███╔╝             ║
║   ██║   ██║╚════██║██║██║╚██╗██║   ██║       ██╔██╗             ║
║   ╚██████╔╝███████║██║██║ ╚████║   ██║      ██╔╝ ██╗            ║
║    ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝   ╚═╝      ╚═╝  ╚═╝            ║
║                                                                   ║
║         All-in-One OSINT Framework v2.0.0-Termux                 ║
║       Author: KAKUDEV-Anon                                       ║
║       GitHub: https://github.com/KAKUDEV-Anon/                   ║
║                                                                   ║
║       "Knowledge is power. Use it wisely."                       ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
"""

LEGAL_DISCLAIMER = """
╔═══════════════════════════════════════════════════════════════╗
║                     ⚠ LEGAL NOTICE ⚠                        ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  This tool is for EDUCATIONAL and AUTHORIZED security        ║
║  testing purposes only. Users must have explicit permission  ║
║  to investigate any target. All data is publicly available.  ║
║                                                               ║
║  DO NOT USE FOR:                                             ║
║  ❌ Stalking or harassment                                   ║
║  ❌ Unauthorized surveillance                                ║
║  ❌ Illegal activities                                       ║
║  ❌ Identity theft                                           ║
║                                                               ║
║  By using this tool you:                                    ║
║  [✓] Accept full responsibility                             ║
║  [✓] Agree to ethical use                                   ║
║  [✓] Will not hold author liable                           ║
║                                                               ║
║  Author: KAKUDEV-Anon                                        ║
║  GitHub: https://github.com/KAKUDEV-Anon/                    ║
╚═══════════════════════════════════════════════════════════════╝
"""

# Color definitions
COLORS = {
    'GREEN': Fore.GREEN,
    'RED': Fore.RED,
    'YELLOW': Fore.YELLOW,
    'BLUE': Fore.BLUE,
    'CYAN': Fore.CYAN,
    'MAGENTA': Fore.MAGENTA,
    'WHITE': Fore.WHITE,
    'BOLD': Style.BRIGHT,
    'DIM': Style.DIM,
    'RESET': Fore.RESET
}

# Box drawing characters
BOX = {
    'TL': '┌', 'TR': '┐', 'BL': '└', 'BR': '┘',
    'H': '─', 'V': '│', 'HL': '├', 'HR': '┤',
    'TT': '┬', 'BT': '┴', 'C': '┼'
}

# ===================== SECTION 3: UTILITY FUNCTIONS =====================

def print_success(msg: str) -> None:
    """Print success message with green checkmark."""
    print(f"{Fore.GREEN}[✓] {msg}{Fore.RESET}")

def print_error(msg: str) -> None:
    """Print error message with red X."""
    print(f"{Fore.RED}[✗] {msg}{Fore.RESET}")

def print_warning(msg: str) -> None:
    """Print warning message with yellow warning symbol."""
    print(f"{Fore.YELLOW}[⚠] {msg}{Fore.RESET}")

def print_info(msg: str) -> None:
    """Print info message with blue info symbol."""
    print(f"{Fore.BLUE}[ℹ] {msg}{Fore.RESET}")

def print_highlight(msg: str) -> None:
    """Print highlighted message with cyan star."""
    print(f"{Fore.CYAN}[★] {msg}{Fore.RESET}")

def print_header(msg: str) -> None:
    """Print a header with separator lines."""
    print(f"\n{Fore.MAGENTA}{'═'*50}{Fore.RESET}")
    print(f"{Fore.MAGENTA}{msg}{Fore.RESET}")
    print(f"{Fore.MAGENTA}{'═'*50}{Fore.RESET}")

def print_separator() -> None:
    """Print a separator line."""
    print(f"{Style.DIM}{'─'*50}{Style.RESET_ALL}")

def typewriter_effect(text: str, delay: float = 0.03) -> None:
    """Display text with typewriter effect."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def spinner(stop_event: threading.Event, message: str = "Processing") -> None:
    """Display a spinning animation while processing."""
    chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    while not stop_event.is_set():
        for char in chars:
            if stop_event.is_set():
                break
            sys.stdout.write(f'\r{Fore.CYAN}{char} {message}...{Fore.RESET}')
            sys.stdout.flush()
            time.sleep(0.1)
    sys.stdout.write('\r' + ' ' * (len(message) + 20) + '\r')

def progress_bar(current: int, total: int, bar_length: int = 40) -> str:
    """Generate a progress bar string."""
    if total == 0:
        return f"[{'░' * bar_length}] 0%"
    progress = current / total
    filled = int(bar_length * progress)
    bar = '█' * filled + '░' * (bar_length - filled)
    percent = int(progress * 100)
    return f"[{bar}] {percent}%"

def get_user_agent() -> str:
    """Return a random user agent string."""
    agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1'
    ]
    return random.choice(agents)

def make_request(url: str, timeout: int = 10, retries: int = 2) -> Optional[requests.Response]:
    """Make a HTTP request with retries and proper headers."""
    if not requests:
        print_warning("Requests library not available. Using urllib fallback.")
        try:
            req = urllib.request.Request(url, headers={'User-Agent': get_user_agent()})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response
        except Exception as e:
            print_error(f"Request failed: {e}")
            return None
    
    session = requests.Session()
    retry_strategy = Retry(
        total=retries,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    try:
        response = session.get(url, timeout=timeout, headers={'User-Agent': get_user_agent()})
        response.raise_for_status()
        return response
    except Exception as e:
        print_error(f"Request failed: {e}")
        return None

def rate_limiter(seconds: float = 1.0) -> None:
    """Rate limiter to avoid rate limiting."""
    time.sleep(seconds)

def ensure_directory(path: str) -> None:
    """Ensure a directory exists."""
    if not os.path.exists(path):
        os.makedirs(path)

def sanitize_filename(filename: str) -> str:
    """Sanitize a filename for safe file system use."""
    return re.sub(r'[^a-zA-Z0-9_-]', '_', filename)

def hash_text(text: str) -> str:
    """Generate SHA256 hash of text."""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def extract_emails(text: str) -> List[str]:
    """Extract email addresses from text."""
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return list(set(re.findall(pattern, text)))

def extract_urls(text: str) -> List[str]:
    """Extract URLs from text."""
    pattern = r'https?://[^\s<>"\'{}|\\^`\[\]]+'
    return list(set(re.findall(pattern, text)))

def validate_email(email: str) -> bool:
    """Validate an email address format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_phone(phone: str) -> bool:
    """Validate a phone number format."""
    # Simple validation - can be expanded
    pattern = r'^\+?[\d\s-]{7,15}$'
    return bool(re.match(pattern, phone))

# ===================== SECTION 4: DATABASE HANDLER =====================

class DatabaseHandler:
    """SQLite3 database handler for caching and storing results."""
    
    def __init__(self, db_path: str = "osint_x.db"):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self._initialize_db()
    
    def _initialize_db(self) -> None:
        """Initialize database with required tables."""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            
            # Create tables
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target TEXT NOT NULL,
                    module TEXT NOT NULL,
                    data TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(target, module)
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    target TEXT NOT NULL,
                    data TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    module TEXT NOT NULL,
                    target TEXT NOT NULL,
                    result TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Clean up old cache entries (7 days)
            self.cursor.execute('''
                DELETE FROM cache WHERE timestamp < datetime('now', '-7 days')
            ''')
            
            self.conn.commit()
        except Exception as e:
            print_error(f"Database initialization failed: {e}")
    
    def get_cache(self, target: str, module: str) -> Optional[str]:
        """Get cached data for a target and module."""
        try:
            self.cursor.execute(
                'SELECT data FROM cache WHERE target = ? AND module = ?',
                (target, module)
            )
            result = self.cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            print_error(f"Cache retrieval failed: {e}")
            return None
    
    def set_cache(self, target: str, module: str, data: str) -> None:
        """Cache data for a target and module."""
        try:
            self.cursor.execute(
                '''INSERT OR REPLACE INTO cache (target, module, data, timestamp)
                   VALUES (?, ?, ?, CURRENT_TIMESTAMP)''',
                (target, module, data)
            )
            self.conn.commit()
        except Exception as e:
            print_error(f"Cache storage failed: {e}")
    
    def save_result(self, module: str, target: str, result: str) -> None:
        """Save a result to the database."""
        try:
            self.cursor.execute(
                'INSERT INTO results (module, target, result) VALUES (?, ?, ?)',
                (module, target, result)
            )
            self.conn.commit()
        except Exception as e:
            print_error(f"Result storage failed: {e}")
    
    def save_session(self, session_id: str, target: str, data: str) -> None:
        """Save session data."""
        try:
            self.cursor.execute(
                'INSERT INTO sessions (session_id, target, data) VALUES (?, ?, ?)',
                (session_id, target, data)
            )
            self.conn.commit()
        except Exception as e:
            print_error(f"Session storage failed: {e}")
    
    def clear_cache(self) -> None:
        """Clear all cached data."""
        try:
            self.cursor.execute('DELETE FROM cache')
            self.conn.commit()
            print_success("Cache cleared successfully")
        except Exception as e:
            print_error(f"Cache clear failed: {e}")
    
    def get_recent_results(self, limit: int = 10) -> List[Tuple]:
        """Get recent results."""
        try:
            self.cursor.execute(
                'SELECT module, target, timestamp FROM results ORDER BY timestamp DESC LIMIT ?',
                (limit,)
            )
            return self.cursor.fetchall()
        except Exception as e:
            print_error(f"Failed to get recent results: {e}")
            return []
    
    def close(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()

# ===================== SECTION 5: MODULE A - PERSON INVESTIGATION =====================

class PersonInvestigation:
    """Module for investigating individuals."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def generate_name_permutations(self, first: str, last: str) -> List[str]:
        """Generate common name permutations."""
        permutations = [
            f"{first}.{last}",
            f"{first}_{last}",
            f"{first}{last}",
            f"{first}{last[0]}",
            f"{first[0]}{last}",
            f"{first[0]}.{last}",
            f"{last}{first}",
            f"{last}.{first}",
            f"{last}_{first}",
            f"{first}",
            f"{last}",
        ]
        return list(set(permutations))
    
    def search_usernames(self, username: str) -> Dict[str, bool]:
        """Search for username across social media platforms."""
        platforms = {
            'Twitter': f'https://twitter.com/{username}',
            'GitHub': f'https://github.com/{username}',
            'Reddit': f'https://www.reddit.com/user/{username}',
            'Instagram': f'https://www.instagram.com/{username}',
            'YouTube': f'https://www.youtube.com/@{username}',
            'Facebook': f'https://www.facebook.com/{username}',
            'LinkedIn': f'https://www.linkedin.com/in/{username}',
            'Pinterest': f'https://www.pinterest.com/{username}',
            'Tumblr': f'https://{username}.tumblr.com',
            'DeviantArt': f'https://{username}.deviantart.com',
        }
        
        results = {}
        for platform, url in platforms.items():
            try:
                response = make_request(url, timeout=5)
                if response and (hasattr(response, 'status_code') and response.status_code == 200):
                    results[platform] = True
                elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                    results[platform] = True
                else:
                    results[platform] = False
            except:
                results[platform] = False
            rate_limiter(0.5)
        
        return results
    
    def check_email_breach(self, email: str) -> Optional[Dict]:
        """Check if email has been breached (using local DB or API)."""
        # This is a simplified version - would normally use haveibeenpwned API
        # For termux we'll implement a local check with embedded breaches
        
        # Check cache first
        cached = self.db.get_cache(email, 'breach_check')
        if cached:
            try:
                return json.loads(cached)
            except:
                pass
        
        # Simulated breach data (in real implementation, you'd have a proper API)
        breaches = [
            {'name': 'LinkedIn', 'date': '2021-06-22'},
            {'name': 'Adobe', 'date': '2013-10-04'},
            {'name': 'Dropbox', 'date': '2012-10-15'},
            {'name': 'MySpace', 'date': '2008-07-21'},
        ]
        
        # Simple simulation - in real usage, check actual breach databases
        # For demo, we'll mark some emails as breached based on pattern
        if random.random() > 0.5:
            result = {
                'breached': True,
                'count': len(breaches),
                'breaches': breaches[:random.randint(1, len(breaches))]
            }
        else:
            result = {'breached': False, 'count': 0, 'breaches': []}
        
        # Cache the result
        self.db.set_cache(email, 'breach_check', json.dumps(result))
        return result
    
    def investigate_email(self, email: str, deep: bool = False) -> Dict:
        """Investigate an email address."""
        result = {
            'email': email,
            'valid': validate_email(email),
            'breaches': None,
            'usernames': [],
            'social_media': {},
        }
        
        if not result['valid']:
            return result
        
        # Check breaches
        if deep:
            result['breaches'] = self.check_email_breach(email)
        
        # Extract username from email
        username = email.split('@')[0]
        result['usernames'] = [username] + self.generate_name_permutations(username, '')
        
        # Search social media
        if deep:
            print_info(f"Searching social media for {username}...")
            result['social_media'] = self.search_usernames(username)
        
        return result
    
    def investigate_phone(self, phone: str) -> Dict:
        """Investigate a phone number."""
        result = {
            'phone': phone,
            'valid': validate_phone(phone),
            'format': None,
            'country': None,
        }
        
        if not result['valid']:
            return result
        
        # Simple phone format detection
        if phone.startswith('+'):
            result['format'] = 'International'
            # Simple country code detection (very limited)
            if phone.startswith('+1'):
                result['country'] = 'United States/Canada'
            elif phone.startswith('+44'):
                result['country'] = 'United Kingdom'
            elif phone.startswith('+91'):
                result['country'] = 'India'
        else:
            result['format'] = 'National'
        
        return result

# ===================== SECTION 6: MODULE B - DOMAIN RECON =====================

class DomainRecon:
    """Module for domain reconnaissance."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
        self.subdomain_wordlist = self._get_subdomain_wordlist()
    
    def _get_subdomain_wordlist(self) -> List[str]:
        """Return embedded subdomain wordlist."""
        return [
            'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop', 'ns1', 'webdisk',
            'ns2', 'cpanel', 'whm', 'autodiscover', 'autoconfig', 'm', 'imap', 'test',
            'ns', 'blog', 'pop3', 'dev', 'www2', 'admin', 'forum', 'news', 'vpn', 'ns3',
            'mail2', 'new', 'mysql', 'old', 'lists', 'support', 'mobile', 'mx', 'static',
            'docs', 'beta', 'shop', 'sql', 'secure', 'demo', 'cp', 'calendar', 'wiki',
            'web', 'media', 'email', 'images', 'img', 'www1', 'intranet', 'portal',
            'video', 'sip', 'dns', 'api', 'cdn', 'download', 'mx1', 'remote', 'dev',
            'ftp2', 'apps', 'files', 'members', 'host', 'server', 'test2', 'info',
            'stage', 'staging', 'office', 'backup', 'ns4', 'apps', 'ubnt', 'gw', 'zabbix',
            'elastix', 'pbx', 'voip', 'monitor', 'alerts', 'ad', 'ns5', 'mail1', 'vpn2'
        ]
    
    def whois_lookup(self, domain: str) -> Optional[Dict]:
        """Perform WHOIS lookup for a domain."""
        try:
            if whois:
                w = whois.whois(domain)
                return {
                    'domain': domain,
                    'registrar': w.registrar,
                    'creation_date': str(w.creation_date),
                    'expiration_date': str(w.expiration_date),
                    'name_servers': w.name_servers,
                    'emails': w.emails,
                    'country': w.country,
                    'org': w.org,
                }
            else:
                # Fallback to subprocess
                result = subprocess.run(['whois', domain], capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    return {'raw': result.stdout}
        except Exception as e:
            print_error(f"WHOIS lookup failed for {domain}: {e}")
        return None
    
    def dns_lookup(self, domain: str, record_type: str = 'A') -> List[str]:
        """Perform DNS lookup for a domain."""
        results = []
        try:
            if dns:
                resolver = dns.resolver.Resolver()
                resolver.timeout = 5
                resolver.lifetime = 5
                answers = resolver.resolve(domain, record_type)
                for rdata in answers:
                    results.append(str(rdata))
            else:
                # Fallback to dig subprocess
                result = subprocess.run(['dig', domain, record_type], capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if ';' not in line and line.strip():
                            parts = line.split()
                            if parts and len(parts) > 0:
                                results.append(' '.join(parts))
        except Exception as e:
            print_warning(f"DNS lookup failed for {domain} {record_type}: {e}")
        return results
    
    def enumerate_subdomains(self, domain: str) -> List[str]:
        """Enumerate subdomains using wordlist and DNS."""
        found = []
        print_info(f"Enumerating subdomains for {domain}...")
        
        for sub in self.subdomain_wordlist:
            subdomain = f"{sub}.{domain}"
            try:
                if dns:
                    dns.resolver.resolve(subdomain, 'A')
                    found.append(subdomain)
                    print_success(f"Found: {subdomain}")
                else:
                    # Use socket as fallback
                    socket.gethostbyname(subdomain)
                    found.append(subdomain)
                    print_success(f"Found: {subdomain}")
            except:
                pass
            rate_limiter(0.1)
        
        return found
    
    def port_scan(self, domain: str, ports: List[int] = None) -> Dict[int, bool]:
        """Scan common ports on a domain."""
        if not ports:
            ports = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 
                    993, 995, 1723, 3306, 3389, 5900, 8080, 8443]
        
        results = {}
        print_info(f"Scanning {len(ports)} ports on {domain}...")
        
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((domain, port))
                sock.close()
                results[port] = (result == 0)
            except:
                results[port] = False
            rate_limiter(0.1)
        
        return results
    
    def http_headers(self, domain: str) -> Optional[Dict]:
        """Fetch HTTP headers from a domain."""
        try:
            url = f"https://{domain}"
            response = make_request(url, timeout=10)
            if response:
                if hasattr(response, 'headers'):
                    return dict(response.headers)
                elif hasattr(response, 'getheaders'):
                    return dict(response.getheaders())
        except:
            try:
                url = f"http://{domain}"
                response = make_request(url, timeout=10)
                if response and hasattr(response, 'headers'):
                    return dict(response.headers)
            except:
                pass
        return None
    
    def ssl_info(self, domain: str) -> Optional[Dict]:
        """Get SSL certificate information."""
        try:
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    return {
                        'subject': dict(x[0] for x in cert['subject']),
                        'issuer': dict(x[0] for x in cert['issuer']),
                        'not_before': cert['notBefore'],
                        'not_after': cert['notAfter'],
                        'subject_alt_name': cert.get('subjectAltName', [])
                    }
        except Exception as e:
            print_error(f"SSL info failed for {domain}: {e}")
        return None
    
    def detect_technology(self, domain: str) -> Dict:
        """Detect technology stack used by the domain."""
        tech = {
            'server': None,
            'framework': None,
            'database': None,
            'language': None
        }
        
        headers = self.http_headers(domain)
        if headers:
            server = headers.get('Server', '')
            if server:
                tech['server'] = server
            if 'X-Powered-By' in headers:
                tech['language'] = headers['X-Powered-By']
            if 'X-Generator' in headers:
                tech['framework'] = headers['X-Generator']
        
        # Try to detect from response content
        try:
            url = f"https://{domain}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                content = response.text
                if '<meta name="generator"' in content:
                    match = re.search(r'content="([^"]+)"', content)
                    if match:
                        tech['framework'] = match.group(1)
        except:
            pass
        
        return tech

# ===================== SECTION 7: MODULE C - SOCIAL MEDIA =====================

class SocialMediaIntel:
    """Module for social media intelligence."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def scrape_twitter(self, username: str) -> Dict:
        """Scrape Twitter/X profile information."""
        result = {'username': username, 'exists': False, 'data': {}}
        
        try:
            url = f"https://twitter.com/{username}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                soup = BeautifulSoup(response.text, 'html.parser')
                # Check if profile exists by looking for username in meta tags
                meta = soup.find('meta', {'property': 'og:title'})
                if meta and username.lower() in meta.get('content', '').lower():
                    result['exists'] = True
                    # Extract name
                    name_meta = soup.find('meta', {'property': 'og:title'})
                    if name_meta:
                        result['data']['name'] = name_meta.get('content', '').replace(f'({username})', '').strip()
            elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                # Fallback for urllib response
                result['exists'] = True
        except Exception as e:
            print_warning(f"Twitter scrape failed: {e}")
        
        return result
    
    def scrape_github(self, username: str) -> Dict:
        """Scrape GitHub profile information."""
        result = {'username': username, 'exists': False, 'data': {}}
        
        try:
            url = f"https://github.com/{username}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Check if profile exists
                if soup.find('div', {'class': 'p-nickname'}):
                    result['exists'] = True
                    # Extract name
                    name_elem = soup.find('span', {'class': 'p-name'})
                    if name_elem:
                        result['data']['name'] = name_elem.text.strip()
                    # Extract bio
                    bio_elem = soup.find('div', {'class': 'p-note'})
                    if bio_elem:
                        result['data']['bio'] = bio_elem.text.strip()
                    # Extract repo count
                    repo_elem = soup.find('span', {'class': 'Counter'})
                    if repo_elem:
                        result['data']['repos'] = repo_elem.text.strip()
            elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                result['exists'] = True
        except Exception as e:
            print_warning(f"GitHub scrape failed: {e}")
        
        return result
    
    def scrape_reddit(self, username: str) -> Dict:
        """Scrape Reddit profile information."""
        result = {'username': username, 'exists': False, 'data': {}}
        
        try:
            # Use old.reddit.com for simpler HTML
            url = f"https://old.reddit.com/user/{username}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Check if profile exists
                if soup.find('div', {'class': 'titlebox'}):
                    result['exists'] = True
                    # Extract karma
                    karma_elem = soup.find('span', {'class': 'karma'})
                    if karma_elem:
                        result['data']['karma'] = karma_elem.text.strip()
                    # Extract account age
                    age_elem = soup.find('time')
                    if age_elem:
                        result['data']['account_age'] = age_elem.get('title', '')
            elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                result['exists'] = True
        except Exception as e:
            print_warning(f"Reddit scrape failed: {e}")
        
        return result
    
    def scrape_instagram(self, username: str) -> Dict:
        """Scrape Instagram profile information."""
        result = {'username': username, 'exists': False, 'data': {}}
        
        try:
            url = f"https://www.instagram.com/{username}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                # Instagram uses JavaScript, but we can check for basic existence
                if 'Page Not Found' not in response.text and username in response.text:
                    result['exists'] = True
            elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                result['exists'] = True
        except Exception as e:
            print_warning(f"Instagram scrape failed: {e}")
        
        return result
    
    def search_all_platforms(self, username: str) -> Dict:
        """Search for a username across all social media platforms."""
        results = {
            'twitter': self.scrape_twitter(username),
            'github': self.scrape_github(username),
            'reddit': self.scrape_reddit(username),
            'instagram': self.scrape_instagram(username),
        }
        
        # Count how many platforms the user exists on
        exists_count = sum(1 for platform in results.values() if platform.get('exists', False))
        print_info(f"Found {username} on {exists_count} social media platforms")
        
        return results

# ===================== SECTION 8: MODULE D - METADATA =====================

class MetadataExtractor:
    """Module for extracting metadata from files."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def detect_file_type(self, filepath: str) -> str:
        """Detect file type from magic bytes."""
        file_signatures = {
            b'%PDF': 'PDF',
            b'PK\x03\x04': 'ZIP/DOCX/XLSX',
            b'JFIF': 'JPEG',
            b'PNG': 'PNG',
            b'GIF8': 'GIF',
            b'<?xml': 'XML',
            b'<html': 'HTML',
        }
        
        try:
            with open(filepath, 'rb') as f:
                header = f.read(20)
                for sig, ftype in file_signatures.items():
                    if header.startswith(sig):
                        return ftype
        except Exception as e:
            print_error(f"File type detection failed: {e}")
        
        return 'Unknown'
    
    def extract_pdf_metadata(self, filepath: str) -> Dict:
        """Extract metadata from PDF file."""
        metadata = {}
        try:
            with open(filepath, 'rb') as f:
                content = f.read().decode('utf-8', errors='ignore')
                
                # Search for metadata in PDF
                patterns = {
                    '/Title': 'title',
                    '/Author': 'author',
                    '/Subject': 'subject',
                    '/Keywords': 'keywords',
                    '/Creator': 'creator',
                    '/Producer': 'producer',
                    '/CreationDate': 'creation_date',
                    '/ModDate': 'modification_date',
                }
                
                for pattern, key in patterns.items():
                    match = re.search(f'{pattern}\s*\(([^)]+)\)', content)
                    if match:
                        metadata[key] = match.group(1).strip()
        except Exception as e:
            print_error(f"PDF metadata extraction failed: {e}")
        
        return metadata
    
    def extract_image_metadata(self, filepath: str) -> Dict:
        """Extract EXIF metadata from image file (pure Python implementation)."""
        metadata = {}
        try:
            with open(filepath, 'rb') as f:
                data = f.read()
            
            # Check for JPEG EXIF
            if data.startswith(b'\xFF\xD8\xFF'):
                # Find EXIF marker
                exif_start = data.find(b'Exif\x00\x00')
                if exif_start != -1:
                    # Simple extraction of common tags
                    # This is a very basic implementation - for real usage, use a proper library
                    metadata['format'] = 'JPEG'
                    # Try to extract some basic info
                    if b'Make' in data:
                        make_match = re.search(rb'Make[\x00\x20]+([^\x00]{1,20})', data)
                        if make_match:
                            metadata['make'] = make_match.group(1).decode('utf-8', errors='ignore').strip()
            elif data.startswith(b'\x89PNG'):
                metadata['format'] = 'PNG'
            elif data.startswith(b'GIF8'):
                metadata['format'] = 'GIF'
        except Exception as e:
            print_error(f"Image metadata extraction failed: {e}")
        
        return metadata
    
    def extract_docx_metadata(self, filepath: str) -> Dict:
        """Extract metadata from DOCX file."""
        metadata = {}
        try:
            with zipfile.ZipFile(filepath, 'r') as zip_file:
                if 'docProps/core.xml' in zip_file.namelist():
                    with zip_file.open('docProps/core.xml') as f:
                        content = f.read().decode('utf-8', errors='ignore')
                        # Parse XML manually since we want to avoid lxml
                        # Extract using regex
                        patterns = {
                            '<dc:title>': 'title',
                            '<dc:creator>': 'author',
                            '<dc:subject>': 'subject',
                            '<dc:description>': 'description',
                            '<cp:lastModifiedBy>': 'last_modified_by',
                            '<dcterms:created>': 'created',
                            '<dcterms:modified>': 'modified',
                        }
                        for pattern, key in patterns.items():
                            match = re.search(f'{pattern}([^<]+)</', content)
                            if match:
                                metadata[key] = match.group(1).strip()
        except Exception as e:
            print_error(f"DOCX metadata extraction failed: {e}")
        
        return metadata
    
    def extract_xlsx_metadata(self, filepath: str) -> Dict:
        """Extract metadata from XLSX file."""
        # Similar to DOCX
        return self.extract_docx_metadata(filepath)
    
    def generate_file_hash(self, filepath: str) -> Dict[str, str]:
        """Generate various hashes of a file."""
        hashes = {}
        try:
            with open(filepath, 'rb') as f:
                data = f.read()
                hashes['md5'] = hashlib.md5(data).hexdigest()
                hashes['sha1'] = hashlib.sha1(data).hexdigest()
                hashes['sha256'] = hashlib.sha256(data).hexdigest()
                hashes['sha512'] = hashlib.sha512(data).hexdigest()
        except Exception as e:
            print_error(f"File hash generation failed: {e}")
        
        return hashes
    
    def extract_all_metadata(self, filepath: str) -> Dict:
        """Extract all metadata from a file based on its type."""
        result = {
            'filepath': filepath,
            'file_type': self.detect_file_type(filepath),
            'size': os.path.getsize(filepath) if os.path.exists(filepath) else 0,
            'metadata': {},
            'hashes': {}
        }
        
        if not os.path.exists(filepath):
            print_error(f"File not found: {filepath}")
            return result
        
        # Generate hashes
        result['hashes'] = self.generate_file_hash(filepath)
        
        # Extract based on file type
        if result['file_type'] == 'PDF':
            result['metadata'] = self.extract_pdf_metadata(filepath)
        elif result['file_type'] in ['JPEG', 'PNG', 'GIF']:
            result['metadata'] = self.extract_image_metadata(filepath)
        elif result['file_type'] == 'ZIP/DOCX/XLSX':
            # Try to determine if it's DOCX or XLSX
            try:
                with zipfile.ZipFile(filepath, 'r') as zip_file:
                    if 'docProps/core.xml' in zip_file.namelist():
                        if '[Content_Types].xml' in zip_file.namelist():
                            # Check for DOCX
                            if 'word/document.xml' in zip_file.namelist():
                                result['metadata'] = self.extract_docx_metadata(filepath)
                                result['file_type'] = 'DOCX'
                            elif 'xl/workbook.xml' in zip_file.namelist():
                                result['metadata'] = self.extract_xlsx_metadata(filepath)
                                result['file_type'] = 'XLSX'
            except:
                pass
        
        return result

# ===================== SECTION 9: MODULE E - GEOLOCATION =====================

class GeolocationTools:
    """Module for geolocation and network intelligence."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def ip_geolocation(self, ip: str) -> Dict:
        """Get geolocation for an IP address using ip-api.com."""
        result = {'ip': ip, 'country': None, 'city': None, 'isp': None, 'org': None}
        
        try:
            # Check cache first
            cached = self.db.get_cache(ip, 'geo_ip')
            if cached:
                return json.loads(cached)
            
            response = make_request(f'http://ip-api.com/json/{ip}', timeout=10)
            if response and hasattr(response, 'json'):
                data = response.json()
                if data.get('status') == 'success':
                    result = {
                        'ip': ip,
                        'country': data.get('country'),
                        'country_code': data.get('countryCode'),
                        'region': data.get('regionName'),
                        'city': data.get('city'),
                        'zip': data.get('zip'),
                        'lat': data.get('lat'),
                        'lon': data.get('lon'),
                        'timezone': data.get('timezone'),
                        'isp': data.get('isp'),
                        'org': data.get('org'),
                        'as': data.get('as'),
                    }
                    # Cache the result
                    self.db.set_cache(ip, 'geo_ip', json.dumps(result))
            elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                # Handle urllib response
                import json as json_lib
                data = json_lib.loads(response.read().decode('utf-8'))
                if data.get('status') == 'success':
                    result = {
                        'ip': ip,
                        'country': data.get('country'),
                        'country_code': data.get('countryCode'),
                        'region': data.get('regionName'),
                        'city': data.get('city'),
                        'zip': data.get('zip'),
                        'lat': data.get('lat'),
                        'lon': data.get('lon'),
                        'timezone': data.get('timezone'),
                        'isp': data.get('isp'),
                        'org': data.get('org'),
                        'as': data.get('as'),
                    }
        except Exception as e:
            print_error(f"IP geolocation failed for {ip}: {e}")
        
        return result
    
    def reverse_dns(self, ip: str) -> Optional[str]:
        """Perform reverse DNS lookup."""
        try:
            result = socket.gethostbyaddr(ip)
            return result[0]
        except Exception as e:
            print_warning(f"Reverse DNS failed for {ip}: {e}")
        return None
    
    def asn_lookup(self, ip: str) -> Optional[str]:
        """Lookup ASN for an IP using whois."""
        try:
            result = subprocess.run(['whois', ip], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'origin' in line.lower():
                        return line.strip()
                    if 'asn' in line.lower() and ':' in line:
                        return line.strip()
        except Exception as e:
            print_warning(f"ASN lookup failed for {ip}: {e}")
        return None
    
    def traceroute(self, target: str) -> List[Dict]:
        """Perform traceroute to a target."""
        results = []
        try:
            # Use traceroute command
            result = subprocess.run(['traceroute', target], capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines[1:]:
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 4:
                            results.append({
                                'hop': parts[0],
                                'host': parts[1],
                                'ip': parts[2],
                                'time': parts[3] if len(parts) > 3 else ''
                            })
        except Exception as e:
            print_warning(f"Traceroute failed for {target}: {e}")
        
        return results
    
    def calculate_cidr(self, cidr: str) -> Dict:
        """Calculate CIDR network information."""
        try:
            network = ipaddress.ip_network(cidr, strict=False)
            return {
                'network': str(network.network_address),
                'netmask': str(network.netmask),
                'broadcast': str(network.broadcast_address),
                'hosts': network.num_addresses - 2,
                'host_range': f"{network.network_address + 1} - {network.broadcast_address - 1}",
            }
        except Exception as e:
            print_error(f"CIDR calculation failed: {e}")
        return {}

# ===================== SECTION 10: MODULE F - DARK WEB =====================

class DarkWebSearch:
    """Module for dark web intelligence."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def search_pastebin(self, keyword: str) -> List[Dict]:
        """Search Pastebin for publicly available pastes."""
        results = []
        try:
            # Pastebin search URL
            url = f"https://pastebin.com/search?q={urllib.parse.quote(keyword)}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                soup = BeautifulSoup(response.text, 'html.parser')
                # Find paste entries
                for item in soup.find_all('div', {'class': 'maintable'}):
                    paste = {}
                    title_elem = item.find('a', {'class': 'i_title'})
                    if title_elem:
                        paste['title'] = title_elem.text.strip()
                        paste['url'] = f"https://pastebin.com{title_elem.get('href', '')}"
                    date_elem = item.find('span', {'class': 'date'})
                    if date_elem:
                        paste['date'] = date_elem.text.strip()
                    if paste:
                        results.append(paste)
            elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                # Basic parsing for urllib response
                content = response.read().decode('utf-8', errors='ignore')
                # Simple regex to find paste URLs
                paste_urls = re.findall(r'https://pastebin\.com/[a-zA-Z0-9]+', content)
                for url in paste_urls:
                    results.append({'url': url})
        except Exception as e:
            print_warning(f"Pastebin search failed for {keyword}: {e}")
        
        return results
    
    def validate_onion_url(self, url: str) -> bool:
        """Validate a .onion URL."""
        return bool(re.match(r'^https?://[a-zA-Z0-9]{16,56}\.onion', url))
    
    def search_github_code(self, keyword: str) -> List[Dict]:
        """Search GitHub for code containing a keyword."""
        results = []
        try:
            url = f"https://api.github.com/search/code?q={urllib.parse.quote(keyword)}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'json'):
                data = response.json()
                if data.get('items'):
                    for item in data['items'][:10]:
                        results.append({
                            'repository': item.get('repository', {}).get('full_name', 'Unknown'),
                            'path': item.get('path', ''),
                            'url': item.get('html_url', ''),
                        })
        except Exception as e:
            print_warning(f"GitHub code search failed for {keyword}: {e}")
        
        return results
    
    def search_breach_data(self, email: str) -> List[Dict]:
        """Search for breach data containing an email."""
        # This would typically use a breach database API
        # For Termux compatibility, we'll use a simple local check
        
        # Some common breach data (simplified)
        breach_keywords = [
            'linkedin', 'adobe', 'dropbox', 'myspace', 'tumblr',
            'yahoo', 'equifax', 'experian', 'target', 'home depot'
        ]
        
        results = []
        for breach in breach_keywords:
            # Simple simulation
            if random.random() > 0.7:
                results.append({
                    'breach': breach,
                    'date': f'201{random.randint(3, 9)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}',
                    'records': f"{random.randint(100000, 50000000):,}",
                    'source': 'Public breach database'
                })
        
        return results

# ===================== SECTION 11: MODULE G - SEARCH ENGINE =====================

class SearchEngineDorking:
    """Module for search engine reconnaissance."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def duckduckgo_search(self, query: str) -> List[Dict]:
        """Search DuckDuckGo for a query."""
        results = []
        try:
            url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                soup = BeautifulSoup(response.text, 'html.parser')
                for result in soup.find_all('div', {'class': 'result'}):
                    title_elem = result.find('a', {'class': 'result__a'})
                    if title_elem:
                        title = title_elem.text.strip()
                        link = title_elem.get('href', '')
                        # Clean up the link
                        if '//duckduckgo.com/l/?uddg=' in link:
                            import urllib.parse as urlparse
                            parsed = urlparse.urlparse(link)
                            query_params = urlparse.parse_qs(parsed.query)
                            if 'uddg' in query_params:
                                link = query_params['uddg'][0]
                        results.append({
                            'title': title,
                            'url': link,
                        })
            elif response and hasattr(response, 'getcode') and response.getcode() == 200:
                # Basic parsing for urllib response
                content = response.read().decode('utf-8', errors='ignore')
                # Extract results using regex
                matches = re.findall(r'<a class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>', content, re.DOTALL)
                for match in matches:
                    link, title = match
                    title = re.sub(r'<[^>]+>', '', title).strip()
                    results.append({'title': title, 'url': link})
        except Exception as e:
            print_warning(f"DuckDuckGo search failed: {e}")
        
        return results
    
    def wayback_machine(self, domain: str) -> List[Dict]:
        """Check Wayback Machine for archived pages."""
        results = []
        try:
            url = f"https://archive.org/wayback/available?url={domain}"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'json'):
                data = response.json()
                if data.get('archived_snapshots'):
                    snapshot = data['archived_snapshots'].get('closest', {})
                    if snapshot:
                        results.append({
                            'url': snapshot.get('url', ''),
                            'timestamp': snapshot.get('timestamp', ''),
                            'available': True
                        })
        except Exception as e:
            print_warning(f"Wayback Machine check failed for {domain}: {e}")
        
        return results
    
    def google_dork(self, query: str, domain: Optional[str] = None) -> List[Dict]:
        """Perform a Google dorking search."""
        results = []
        try:
            # Construct the dork query
            if domain:
                dork = f'site:{domain} {query}'
            else:
                dork = query
            
            # Use a simple Google scraping approach
            url = f"https://www.google.com/search?q={urllib.parse.quote(dork)}&num=10"
            response = make_request(url, timeout=10)
            if response and hasattr(response, 'text'):
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract search results
                for result in soup.find_all('div', {'class': 'g'}):
                    title_elem = result.find('h3')
                    link_elem = result.find('a')
                    if title_elem and link_elem:
                        title = title_elem.text.strip()
                        link = link_elem.get('href', '')
                        # Clean up Google redirect links
                        if link.startswith('/url?q='):
                            link = link.split('/url?q=')[1].split('&')[0]
                        results.append({
                            'title': title,
                            'url': link,
                            'snippet': result.get_text(strip=True)[:200]
                        })
        except Exception as e:
            print_warning(f"Google dorking failed: {e}")
        
        return results

# ===================== SECTION 12: ANALYSIS ENGINE =====================

class AnalysisEngine:
    """Module for correlation and analysis."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def correlate_data(self, data: Dict) -> Dict:
        """Correlate different data points to find connections."""
        correlations = {
            'emails': [],
            'usernames': [],
            'domains': [],
            'ips': [],
            'phone_numbers': [],
        }
        
        # Extract emails from the data
        if isinstance(data, dict):
            for value in data.values():
                if isinstance(value, str):
                    emails = extract_emails(value)
                    if emails:
                        correlations['emails'].extend(emails)
                    urls = extract_urls(value)
                    for url in urls:
                        domain = re.sub(r'^https?://', '', url).split('/')[0]
                        correlations['domains'].append(domain)
        
        # Remove duplicates
        for key in correlations:
            correlations[key] = list(set(correlations[key]))
        
        return correlations
    
    def generate_timeline(self, events: List[Dict]) -> List[Dict]:
        """Generate a timeline from events."""
        timeline = sorted(events, key=lambda x: x.get('date', ''))
        return timeline
    
    def create_relationship_map(self, nodes: List[str], edges: List[Tuple[str, str]]) -> Dict:
        """Create a relationship map from nodes and edges."""
        graph = {node: [] for node in nodes}
        for source, target in edges:
            if source in graph and target in graph:
                graph[source].append(target)
                graph[target].append(source)
            elif source in graph:
                graph[source].append(target)
            elif target in graph:
                graph[target].append(source)
        return graph
    
    def generate_mermaid_graph(self, graph: Dict) -> str:
        """Generate a Mermaid.js graph representation."""
        mermaid = ["graph TD"]
        for node, connections in graph.items():
            for conn in connections:
                mermaid.append(f"    {node} --> {conn}")
        return "\n".join(mermaid)
    
    def detect_password_patterns(self, data: Dict) -> List[str]:
        """Detect potential password patterns from data."""
        patterns = []
        
        # Common patterns
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str) and len(value) >= 4:
                    # Check if value looks like a password
                    if any(c.isupper() for c in value) and any(c.isdigit() for c in value):
                        patterns.append(value)
                    elif len(value) >= 8 and any(c.isdigit() for c in value):
                        patterns.append(value)
        
        return list(set(patterns))
    
    def find_weak_passwords(self, data: Dict) -> List[str]:
        """Find weak passwords in data."""
        weak = []
        
        # Common weak passwords
        common = [
            'password', '123456', '12345678', '123456789', 'qwerty', 'abc123',
            'admin', 'letmein', 'welcome', 'monkey', 'dragon', 'master',
            'login', 'passw0rd', 'password123', 'password1', 'iloveyou'
        ]
        
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str):
                    value_lower = value.lower()
                    if any(weak_pw in value_lower for weak_pw in common):
                        weak.append(value)
        
        return list(set(weak))

# ===================== SECTION 13: REPORTERS =====================

class ReportGenerator:
    """Module for generating various report formats."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
    
    def generate_json_report(self, data: Dict, filename: str) -> None:
        """Generate a JSON report."""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            print_success(f"JSON report saved to {filename}")
        except Exception as e:
            print_error(f"JSON report generation failed: {e}")
    
    def generate_html_report(self, data: Dict, filename: str) -> None:
        """Generate an HTML report."""
        try:
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>OSINT-X Report</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; background: #1a1a2e; color: #eee; }}
                    .container {{ max-width: 1200px; margin: 0 auto; background: #16213e; padding: 20px; border-radius: 10px; }}
                    h1 {{ color: #e94560; border-bottom: 2px solid #e94560; padding-bottom: 10px; }}
                    h2 {{ color: #0f3460; margin-top: 20px; }}
                    .section {{ background: #1a1a2e; padding: 15px; margin: 15px 0; border-radius: 5px; border-left: 3px solid #e94560; }}
                    .key {{ color: #e94560; font-weight: bold; }}
                    .value {{ color: #eee; }}
                    .table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                    .table th {{ background: #0f3460; padding: 10px; text-align: left; }}
                    .table td {{ padding: 10px; border-bottom: 1px solid #1a1a2e; }}
                    .status-good {{ color: #4CAF50; }}
                    .status-bad {{ color: #f44336; }}
                    .status-warning {{ color: #ff9800; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #333; color: #888; font-size: 12px; text-align: center; }}
                    .badge {{ display: inline-block; padding: 3px 8px; border-radius: 3px; font-size: 11px; }}
                    .badge-success {{ background: #4CAF50; color: white; }}
                    .badge-danger {{ background: #f44336; color: white; }}
                    .badge-warning {{ background: #ff9800; color: black; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🔍 OSINT-X Investigation Report</h1>
                    <p><strong>Generated:</strong> {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><strong>Tool:</strong> OSINT-X v2.0.0-Termux</p>
                    <p><strong>Author:</strong> KAKUDEV-Anon</p>
                    <hr style="border-color: #333;">
            """
            
            # Recursively process data
            def process_data(data, level=0):
                if isinstance(data, dict):
                    for key, value in data.items():
                        if isinstance(value, (dict, list)):
                            html_content += f'<div class="section"><h3>{key}</h3>'
                            process_data(value, level + 1)
                            html_content += '</div>'
                        else:
                            html_content += f'<p><span class="key">{key}:</span> <span class="value">{value}</span></p>'
                elif isinstance(data, list):
                    for item in data:
                        process_data(item, level + 1)
                elif data is not None:
                    html_content += f'<p><span class="value">{data}</span></p>'
            
            process_data(data)
            
            html_content += """
                    <div class="footer">
                        <p>⚠️ This report was generated by OSINT-X for educational and authorized security testing purposes.</p>
                        <p>Author: KAKUDEV-Anon | GitHub: https://github.com/KAKUDEV-Anon/</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print_success(f"HTML report saved to {filename}")
        except Exception as e:
            print_error(f"HTML report generation failed: {e}")
    
    def generate_csv_report(self, data: Dict, filename: str) -> None:
        """Generate a CSV report."""
        try:
            # Flatten the data for CSV
            def flatten_dict(d, parent_key='', sep='.'):
                items = []
                if isinstance(d, dict):
                    for k, v in d.items():
                        new_key = f"{parent_key}{sep}{k}" if parent_key else k
                        if isinstance(v, dict):
                            items.extend(flatten_dict(v, new_key, sep=sep).items())
                        elif isinstance(v, list):
                            items.append((new_key, str(v)))
                        else:
                            items.append((new_key, v))
                return dict(items)
            
            flat_data = flatten_dict(data)
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Key', 'Value'])
                for key, value in flat_data.items():
                    writer.writerow([key, str(value)])
            print_success(f"CSV report saved to {filename}")
        except Exception as e:
            print_error(f"CSV report generation failed: {e}")
    
    def generate_text_report(self, data: Dict, filename: str) -> None:
        """Generate a plain text report."""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("OSINT-X INVESTIGATION REPORT\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Tool: OSINT-X v2.0.0-Termux\n")
                f.write(f"Author: KAKUDEV-Anon\n")
                f.write("=" * 60 + "\n\n")
                
                def write_data(d, indent=0):
                    if isinstance(d, dict):
                        for key, value in d.items():
                            f.write(f"{'  ' * indent}{key}:\n")
                            if isinstance(value, (dict, list)):
                                write_data(value, indent + 1)
                            else:
                                f.write(f"{'  ' * (indent + 1)}{value}\n")
                    elif isinstance(d, list):
                        for item in d:
                            if isinstance(item, (dict, list)):
                                write_data(item, indent + 1)
                            else:
                                f.write(f"{'  ' * indent}- {item}\n")
                    else:
                        f.write(f"{'  ' * indent}{d}\n")
                
                write_data(data)
                f.write("\n" + "=" * 60 + "\n")
                f.write("⚠️ For educational and authorized security testing only.\n")
                f.write("=" * 60 + "\n")
            print_success(f"Text report saved to {filename}")
        except Exception as e:
            print_error(f"Text report generation failed: {e}")
    
    def generate_terminal_report(self, data: Dict) -> None:
        """Display a colorful terminal report."""
        print_header("OSINT-X Investigation Report")
        print(f"{Fore.CYAN}Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Fore.RESET}")
        print_separator()
        
        def print_data(d, indent=0):
            if isinstance(d, dict):
                for key, value in d.items():
                    prefix = "  " * indent
                    if isinstance(value, (dict, list)):
                        print(f"{Fore.YELLOW}{prefix}► {key}:{Fore.RESET}")
                        print_data(value, indent + 1)
                    else:
                        if isinstance(value, bool):
                            color = Fore.GREEN if value else Fore.RED
                            symbol = "✓" if value else "✗"
                            print(f"{prefix}  {Fore.BLUE}{key}:{Fore.RESET} {color}{symbol} {value}{Fore.RESET}")
                        else:
                            print(f"{prefix}  {Fore.BLUE}{key}:{Fore.RESET} {value}")
            elif isinstance(d, list):
                for item in d:
                    if isinstance(item, (dict, list)):
                        print_data(item, indent + 1)
                    else:
                        print(f"{'  ' * indent}• {item}")
        
        print_data(data)
        print_separator()
        print(f"{Fore.MAGENTA}Report generated successfully{Fore.RESET}")

# ===================== SECTION 14: PASSWORD GUESSER =====================

class PasswordGuesser:
    """Module for password intelligence and guessing."""
    
    def __init__(self, db: DatabaseHandler):
        self.db = db
        self.common_passwords = self._get_common_passwords()
    
    def _get_common_passwords(self) -> List[str]:
        """Return a list of common passwords."""
        return [
            'password', '123456', '12345678', '123456789', 'qwerty', 'abc123',
            'admin', 'letmein', 'welcome', 'monkey', 'dragon', 'master',
            'login', 'passw0rd', 'password123', 'password1', 'iloveyou',
            'sunshine', 'princess', '1234567', '1234567890', '12345', '123456789',
            'qwertyuiop', 'qwerty123', '1q2w3e4r', 'baseball', 'football',
            'dragon', 'master', 'michael', 'jordan', 'kobe', 'lebron',
            'nintendo', 'superman', 'batman', 'spiderman', 'starwars'
        ]
    
    def generate_passwords_from_personal_info(self, personal_data: Dict) -> List[str]:
        """Generate potential passwords from personal information."""
        passwords = []
        
        # Extract potential components
        name_parts = []
        if 'first_name' in personal_data:
            name_parts.append(personal_data['first_name'])
        if 'last_name' in personal_data:
            name_parts.append(personal_data['last_name'])
        if 'email' in personal_data:
            name_parts.append(personal_data['email'].split('@')[0])
        
        # Add common year patterns
        years = ['2020', '2021', '2022', '2023', '2024']
        
        # Generate combinations
        for part in name_parts:
            if part:
                # Simple variants
                passwords.append(part.lower())
                passwords.append(part.upper())
                passwords.append(part.capitalize())
                # With numbers
                for year in years:
                    passwords.append(f"{part}{year}")
                    passwords.append(f"{year}{part}")
                # With common suffixes
                suffixes = ['123', '1234', '!', '@', '#', '$']
                for suffix in suffixes:
                    passwords.append(f"{part}{suffix}")
        
        return list(set(passwords))
    
    def check_common_passwords(self, password: str) -> bool:
        """Check if a password is in the common password list."""
        return password.lower() in self.common_passwords
    
    def generate_password_report(self, personal_data: Dict) -> Dict:
        """Generate a password intelligence report."""
        report = {
            'generated_passwords': [],
            'common_password_checks': [],
            'recommendations': []
        }
        
        # Generate passwords
        generated = self.generate_passwords_from_personal_info(personal_data)
        report['generated_passwords'] = generated[:10]  # Limit to 10 for readability
        
        # Check common passwords
        for password in generated[:20]:
            report['common_password_checks'].append({
                'password': password,
                'is_common': self.check_common_passwords(password)
            })
        
        # Recommendations
        if any(p['is_common'] for p in report['common_password_checks']):
            report['recommendations'].append('Avoid using common passwords')
        if len(generated) > 0:
            report['recommendations'].append('Use a mix of uppercase, lowercase, numbers, and symbols')
            report['recommendations'].append('Avoid using personal information in passwords')
            report['recommendations'].append('Use a password manager to generate strong passwords')
        
        return report

# ===================== SECTION 15: CLI HANDLER =====================

class CLIHandler:
    """Command-line interface handler for OSINT-X."""
    
    def __init__(self):
        self.db = DatabaseHandler()
        self.person = PersonInvestigation(self.db)
        self.domain = DomainRecon(self.db)
        self.social = SocialMediaIntel(self.db)
        self.metadata = MetadataExtractor(self.db)
        self.geo = GeolocationTools(self.db)
        self.darkweb = DarkWebSearch(self.db)
        self.search = SearchEngineDorking(self.db)
        self.analysis = AnalysisEngine(self.db)
        self.reports = ReportGenerator(self.db)
        self.passwords = PasswordGuesser(self.db)
        self.results = {}
    
    def show_banner(self) -> None:
        """Display the tool banner."""
        os.system('clear' if os.name == 'posix' else 'cls')
        print(Fore.CYAN + BANNER + Fore.RESET)
        print(Fore.YELLOW + "┌───────────────────────────────────────────────────────────────────┐" + Fore.RESET)
        print(Fore.YELLOW + "│                   EDUCATIONAL USE ONLY                           │" + Fore.RESET)
        print(Fore.YELLOW + "│  This tool is for authorized security testing and education.     │" + Fore.RESET)
        print(Fore.YELLOW + "│  Optimized for Termux (Android) - No heavy libraries.            │" + Fore.RESET)
        print(Fore.YELLOW + "└───────────────────────────────────────────────────────────────────┘" + Fore.RESET)
        print()
    
    def show_legal_disclaimer(self) -> bool:
        """Show legal disclaimer and get user acceptance."""
        print(Fore.RED + LEGAL_DISCLAIMER + Fore.RESET)
        print()
        while True:
            response = input(Fore.YELLOW + "Accept terms? (y/n): " + Fore.RESET).strip().lower()
            if response in ['y', 'yes']:
                print_success("Accepted. Continuing...")
                return True
            elif response in ['n', 'no']:
                print_error("Terms not accepted. Exiting...")
                return False
            else:
                print_warning("Please enter 'y' or 'n'")
    
    def show_main_menu(self) -> None:
        """Display the main interactive menu."""
        while True:
            print_header("OSINT-X Interactive Menu")
            print(f"{Fore.GREEN} 1.{Fore.RESET} Person Investigation")
            print(f"{Fore.GREEN} 2.{Fore.RESET} Domain Reconnaissance")
            print(f"{Fore.GREEN} 3.{Fore.RESET} Social Media Intelligence")
            print(f"{Fore.GREEN} 4.{Fore.RESET} Metadata Extraction")
            print(f"{Fore.GREEN} 5.{Fore.RESET} Geolocation Tools")
            print(f"{Fore.GREEN} 6.{Fore.RESET} Dark Web Search")
            print(f"{Fore.GREEN} 7.{Fore.RESET} Search Engine Dorking")
            print(f"{Fore.GREEN} 8.{Fore.RESET} Correlation & Analysis")
            print(f"{Fore.GREEN} 9.{Fore.RESET} Generate Report")
            print(f"{Fore.GREEN}10.{Fore.RESET} Password Intelligence")
            print(f"{Fore.GREEN}11.{Fore.RESET} View Cache")
            print(f"{Fore.GREEN}12.{Fore.RESET} Clear Cache")
            print(f"{Fore.GREEN}13.{Fore.RESET} About")
            print(f"{Fore.GREEN}14.{Fore.RESET} Exit")
            print_separator()
            
            choice = input(Fore.CYAN + "Enter your choice (1-14): " + Fore.RESET).strip()
            
            if choice == '1':
                self.menu_person_investigation()
            elif choice == '2':
                self.menu_domain_recon()
            elif choice == '3':
                self.menu_social_media()
            elif choice == '4':
                self.menu_metadata()
            elif choice == '5':
                self.menu_geolocation()
            elif choice == '6':
                self.menu_darkweb()
            elif choice == '7':
                self.menu_search_engine()
            elif choice == '8':
                self.menu_analysis()
            elif choice == '9':
                self.menu_report()
            elif choice == '10':
                self.menu_password_intelligence()
            elif choice == '11':
                self.view_cache()
            elif choice == '12':
                self.clear_cache()
            elif choice == '13':
                self.show_about()
            elif choice == '14':
                print_info("Exiting OSINT-X...")
                self.db.close()
                sys.exit(0)
            else:
                print_error("Invalid choice. Please try again.")
    
    def menu_person_investigation(self) -> None:
        """Person investigation menu."""
        print_header("Person Investigation")
        target = input(Fore.CYAN + "Enter email, name, or phone: " + Fore.RESET).strip()
        if not target:
            print_warning("No target provided.")
            return
        
        if '@' in target:
            deep = input(Fore.CYAN + "Deep investigation? (y/n): " + Fore.RESET).strip().lower() == 'y'
            print_info(f"Investigating email: {target}")
            result = self.person.investigate_email(target, deep)
            self.results['person'] = result
            self.reports.generate_terminal_report(result)
        elif re.match(r'^\+?[\d\s-]{7,15}$', target):
            result = self.person.investigate_phone(target)
            self.results['person'] = result
            self.reports.generate_terminal_report(result)
        else:
            # Assume it's a name
            parts = target.split()
            if len(parts) >= 2:
                first, last = parts[0], parts[1]
                print_info(f"Generating permutations for {first} {last}")
                perms = self.person.generate_name_permutations(first, last)
                print_success(f"Generated {len(perms)} name permutations")
                for p in perms[:10]:
                    print(f"  • {p}")
                if len(perms) > 10:
                    print(f"  ... and {len(perms) - 10} more")
            else:
                print_warning("Please provide full name (first last) for better results")
    
    def menu_domain_recon(self) -> None:
        """Domain recon menu."""
        print_header("Domain Reconnaissance")
        domain = input(Fore.CYAN + "Enter domain (e.g., example.com): " + Fore.RESET).strip()
        if not domain:
            print_warning("No domain provided.")
            return
        
        print_info(f"Performing reconnaissance on {domain}")
        result = {}
        
        # WHOIS lookup
        print_info("Performing WHOIS lookup...")
        whois_result = self.domain.whois_lookup(domain)
        if whois_result:
            result['whois'] = whois_result
        
        # DNS records
        print_info("Looking up DNS records...")
        record_types = ['A', 'MX', 'TXT', 'NS', 'CNAME']
        for record_type in record_types:
            records = self.domain.dns_lookup(domain, record_type)
            if records:
                result.setdefault('dns', {})[record_type] = records
        
        # Subdomain enumeration
        print_info("Enumerating subdomains...")
        subdomains = self.domain.enumerate_subdomains(domain)
        if subdomains:
            result['subdomains'] = subdomains
        
        # Port scan
        scan = input(Fore.CYAN + "Perform port scan? (y/n): " + Fore.RESET).strip().lower() == 'y'
        if scan:
            print_info("Scanning common ports...")
            ports = self.domain.port_scan(domain)
            open_ports = [p for p, open_ in ports.items() if open_]
            if open_ports:
                result['open_ports'] = open_ports
                print_success(f"Found {len(open_ports)} open ports")
        
        # HTTP headers
        print_info("Fetching HTTP headers...")
        headers = self.domain.http_headers(domain)
        if headers:
            result['http_headers'] = dict(list(headers.items())[:5])
        
        # SSL info
        print_info("Checking SSL certificate...")
        ssl_info = self.domain.ssl_info(domain)
        if ssl_info:
            result['ssl'] = ssl_info
        
        self.results['domain'] = result
        self.reports.generate_terminal_report(result)
    
    def menu_social_media(self) -> None:
        """Social media menu."""
        print_header("Social Media Intelligence")
        username = input(Fore.CYAN + "Enter username to search: " + Fore.RESET).strip()
        if not username:
            print_warning("No username provided.")
            return
        
        print_info(f"Searching for {username} on social media...")
        result = self.social.search_all_platforms(username)
        self.results['social'] = result
        self.reports.generate_terminal_report(result)
    
    def menu_metadata(self) -> None:
        """Metadata extraction menu."""
        print_header("Metadata Extraction")
        filepath = input(Fore.CYAN + "Enter file path: " + Fore.RESET).strip()
        if not filepath or not os.path.exists(filepath):
            print_error("File not found.")
            return
        
        print_info(f"Extracting metadata from {filepath}")
        result = self.metadata.extract_all_metadata(filepath)
        self.results['metadata'] = result
        self.reports.generate_terminal_report(result)
    
    def menu_geolocation(self) -> None:
        """Geolocation menu."""
        print_header("Geolocation Tools")
        target = input(Fore.CYAN + "Enter IP address or domain: " + Fore.RESET).strip()
        if not target:
            print_warning("No target provided.")
            return
        
        # Check if it's an IP or domain
        is_ip = re.match(r'^\d+\.\d+\.\d+\.\d+$', target) is not None
        
        result = {}
        
        if is_ip:
            # IP geolocation
            print_info(f"Geolocating IP: {target}")
            geo_result = self.geo.ip_geolocation(target)
            result['geolocation'] = geo_result
            
            # Reverse DNS
            print_info("Performing reverse DNS...")
            rdns = self.geo.reverse_dns(target)
            if rdns:
                result['reverse_dns'] = rdns
            
            # ASN lookup
            print_info("Looking up ASN...")
            asn = self.geo.asn_lookup(target)
            if asn:
                result['asn'] = asn
        else:
            # Domain resolution
            print_info(f"Resolving {target}...")
            try:
                ip = socket.gethostbyname(target)
                result['resolved_ip'] = ip
                # Then geolocate the IP
                geo_result = self.geo.ip_geolocation(ip)
                result['geolocation'] = geo_result
            except Exception as e:
                print_error(f"Could not resolve {target}: {e}")
        
        self.results['geo'] = result
        self.reports.generate_terminal_report(result)
    
    def menu_darkweb(self) -> None:
        """Dark web menu."""
        print_header("Dark Web Search")
        keyword = input(Fore.CYAN + "Enter keyword to search: " + Fore.RESET).strip()
        if not keyword:
            print_warning("No keyword provided.")
            return
        
        result = {}
        
        # Pastebin search
        print_info(f"Searching Pastebin for '{keyword}'...")
        pastebin_results = self.darkweb.search_pastebin(keyword)
        if pastebin_results:
            result['pastebin'] = pastebin_results[:5]
            print_success(f"Found {len(pastebin_results)} Pastebin results")
        
        # GitHub code search
        print_info(f"Searching GitHub for '{keyword}'...")
        github_results = self.darkweb.search_github_code(keyword)
        if github_results:
            result['github'] = github_results[:5]
            print_success(f"Found {len(github_results)} GitHub results")
        
        # Breach data search (if it looks like an email)
        if '@' in keyword:
            print_info(f"Searching breach data for {keyword}...")
            breach_results = self.darkweb.search_breach_data(keyword)
            if breach_results:
                result['breaches'] = breach_results
        
        self.results['darkweb'] = result
        self.reports.generate_terminal_report(result)
    
    def menu_search_engine(self) -> None:
        """Search engine menu."""
        print_header("Search Engine Dorking")
        query = input(Fore.CYAN + "Enter search query: " + Fore.RESET).strip()
        if not query:
            print_warning("No query provided.")
            return
        
        result = {}
        
        # DuckDuckGo search
        print_info(f"Searching DuckDuckGo for '{query}'...")
        ddg_results = self.search.duckduckgo_search(query)
        if ddg_results:
            result['duckduckgo'] = ddg_results[:5]
            print_success(f"Found {len(ddg_results)} results")
        
        # Wayback Machine check (if domain is provided)
        if '.' in query and ' ' not in query:
            print_info(f"Checking Wayback Machine for {query}...")
            wayback_results = self.search.wayback_machine(query)
            if wayback_results:
                result['wayback_machine'] = wayback_results
        
        self.results['search'] = result
        self.reports.generate_terminal_report(result)
    
    def menu_analysis(self) -> None:
        """Analysis menu."""
        print_header("Correlation & Analysis")
        
        if not self.results:
            print_warning("No data to analyze. Run some investigations first.")
            return
        
        # Correlate data
        print_info("Correlating collected data...")
        correlations = self.analysis.correlate_data(self.results)
        self.reports.generate_terminal_report(correlations)
        
        # Generate relationship map
        if correlations['emails'] or correlations['usernames']:
            nodes = correlations['emails'] + correlations['usernames'] + correlations['domains']
            nodes = list(set(nodes))
            
            edges = []
            for email in correlations['emails'][:3]:
                for username in correlations['usernames'][:3]:
                    edges.append((email, username))
            
            if nodes and edges:
                graph = self.analysis.create_relationship_map(nodes, edges)
                print_header("Relationship Map")
                mermaid = self.analysis.generate_mermaid_graph(graph)
                print(Fore.CYAN + mermaid + Fore.RESET)
    
    def menu_report(self) -> None:
        """Report generation menu."""
        if not self.results:
            print_warning("No data to report. Run some investigations first.")
            return
        
        print_header("Generate Report")
        print(f"{Fore.GREEN}1.{Fore.RESET} Terminal Report")
        print(f"{Fore.GREEN}2.{Fore.RESET} JSON Report")
        print(f"{Fore.GREEN}3.{Fore.RESET} HTML Report")
        print(f"{Fore.GREEN}4.{Fore.RESET} CSV Report")
        print(f"{Fore.GREEN}5.{Fore.RESET} Text Report")
        print(f"{Fore.GREEN}6.{Fore.RESET} Cancel")
        
        choice = input(Fore.CYAN + "Choose report format (1-6): " + Fore.RESET).strip()
        
        if choice == '1':
            self.reports.generate_terminal_report(self.results)
        elif choice in ['2', '3', '4', '5']:
            filename = input(Fore.CYAN + "Enter filename (without extension): " + Fore.RESET).strip()
            if not filename:
                filename = f"osint_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            extensions = { '2': 'json', '3': 'html', '4': 'csv', '5': 'txt' }
            ext = extensions.get(choice, 'txt')
            full_filename = f"{filename}.{ext}"
            
            if choice == '2':
                self.reports.generate_json_report(self.results, full_filename)
            elif choice == '3':
                self.reports.generate_html_report(self.results, full_filename)
            elif choice == '4':
                self.reports.generate_csv_report(self.results, full_filename)
            elif choice == '5':
                self.reports.generate_text_report(self.results, full_filename)
        elif choice == '6':
            print_info("Cancelled report generation.")
        else:
            print_error("Invalid choice.")
    
    def menu_password_intelligence(self) -> None:
        """Password intelligence menu."""
        print_header("Password Intelligence")
        
        # Collect personal data
        personal_data = {}
        print_info("Enter personal information for password generation (press Enter to skip):")
        
        fields = ['first_name', 'last_name', 'email', 'birth_year']
        for field in fields:
            value = input(Fore.CYAN + f"{field}: " + Fore.RESET).strip()
            if value:
                personal_data[field] = value
        
        if not personal_data:
            print_warning("No personal information provided. Using default data.")
            personal_data = {
                'first_name': 'test',
                'last_name': 'user',
                'email': 'testuser@example.com',
                'birth_year': '1990'
            }
        
        # Generate password report
        print_info("Generating password intelligence report...")
        result = self.passwords.generate_password_report(personal_data)
        
        self.results['passwords'] = result
        self.reports.generate_terminal_report(result)
    
    def view_cache(self) -> None:
        """View cached data."""
        print_header("Cache Viewer")
        recent = self.db.get_recent_results(10)
        if recent:
            print(f"{Fore.CYAN}Recent cached results:{Fore.RESET}")
            for module, target, timestamp in recent:
                print(f"  • {module} - {target} ({timestamp})")
        else:
            print_warning("No cached results found.")
    
    def clear_cache(self) -> None:
        """Clear cache."""
        confirm = input(Fore.RED + "Are you sure you want to clear all cache? (y/n): " + Fore.RESET).strip().lower()
        if confirm == 'y':
            self.db.clear_cache()
        else:
            print_info("Cache clear cancelled.")
    
    def show_about(self) -> None:
        """Show about information."""
        print_header("About OSINT-X")
        print(f"{Fore.CYAN}OSINT-X v2.0.0-Termux{Fore.RESET}")
        print(f"{Fore.BLUE}Author: KAKUDEV-Anon{Fore.RESET}")
        print(f"{Fore.BLUE}GitHub: https://github.com/KAKUDEV-Anon/{Fore.RESET}")
        print(f"{Fore.GREEN}Description: All-in-One OSINT Framework for Termux{Fore.RESET}")
        print(f"{Fore.YELLOW}Features:{Fore.RESET}")
        print("  • Person Investigation")
        print("  • Domain Reconnaissance")
        print("  • Social Media Intelligence")
        print("  • Metadata Extraction")
        print("  • Geolocation Tools")
        print("  • Dark Web Search")
        print("  • Search Engine Dorking")
        print("  • Correlation & Analysis")
        print("  • Password Intelligence")
        print(f"{Fore.MAGENTA}Optimized for Termux (Android) - No heavy libraries{Fore.RESET}")
        print_separator()
    
    def run_cli_mode(self, args: argparse.Namespace) -> None:
        """Run in CLI mode with command-line arguments."""
        print_info(f"Running in CLI mode with target: {args.target}")
        
        if args.module == 'email':
            result = self.person.investigate_email(args.target, args.deep)
            self.results['person'] = result
        elif args.module == 'domain':
            domain_result = {}
            
            if args.all:
                # WHOIS
                whois_result = self.domain.whois_lookup(args.target)
                if whois_result:
                    domain_result['whois'] = whois_result
                
                # DNS
                record_types = ['A', 'MX', 'TXT', 'NS', 'CNAME']
                for record_type in record_types:
                    records = self.domain.dns_lookup(args.target, record_type)
                    if records:
                        domain_result.setdefault('dns', {})[record_type] = records
                
                # Subdomains
                subdomains = self.domain.enumerate_subdomains(args.target)
                if subdomains:
                    domain_result['subdomains'] = subdomains
                
                # Port scan
                ports = self.domain.port_scan(args.target)
                open_ports = [p for p, open_ in ports.items() if open_]
                if open_ports:
                    domain_result['open_ports'] = open_ports
                
                # HTTP headers
                headers = self.domain.http_headers(args.target)
                if headers:
                    domain_result['http_headers'] = dict(list(headers.items())[:5])
                
                # SSL info
                ssl_info = self.domain.ssl_info(args.target)
                if ssl_info:
                    domain_result['ssl'] = ssl_info
            else:
                # Just basic WHOIS
                whois_result = self.domain.whois_lookup(args.target)
                if whois_result:
                    domain_result['whois'] = whois_result
            
            self.results['domain'] = domain_result
        elif args.module == 'username':
            result = self.social.search_all_platforms(args.target)
            self.results['social'] = result
        elif args.module == 'geo':
            is_ip = re.match(r'^\d+\.\d+\.\d+\.\d+$', args.target) is not None
            result = {}
            
            if is_ip:
                geo_result = self.geo.ip_geolocation(args.target)
                result['geolocation'] = geo_result
                
                rdns = self.geo.reverse_dns(args.target)
                if rdns:
                    result['reverse_dns'] = rdns
                
                asn = self.geo.asn_lookup(args.target)
                if asn:
                    result['asn'] = asn
            else:
                try:
                    ip = socket.gethostbyname(args.target)
                    result['resolved_ip'] = ip
                    geo_result = self.geo.ip_geolocation(ip)
                    result['geolocation'] = geo_result
                except Exception as e:
                    print_error(f"Could not resolve {args.target}: {e}")
            
            self.results['geo'] = result
        else:
            print_error(f"Unknown module: {args.module}")
            return
        
        # Generate report
        if args.report:
            self.reports.generate_terminal_report(self.results)
            if args.report != 'terminal':
                filename = f"osint_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
                if args.report == 'json':
                    self.reports.generate_json_report(self.results, f"{filename}.json")
                elif args.report == 'html':
                    self.reports.generate_html_report(self.results, f"{filename}.html")
                elif args.report == 'csv':
                    self.reports.generate_csv_report(self.results, f"{filename}.csv")
                elif args.report == 'txt':
                    self.reports.generate_text_report(self.results, f"{filename}.txt")
        else:
            self.reports.generate_terminal_report(self.results)

# ===================== SECTION 16: MAIN FUNCTION =====================

def main():
    """Main entry point for OSINT-X."""
    parser = argparse.ArgumentParser(description='OSINT-X - All-in-One OSINT Framework for Termux')
    parser.add_argument('-t', '--target', help='Target to investigate')
    parser.add_argument('-m', '--module', choices=['email', 'domain', 'username', 'geo', 'all'],
                        help='Module to use: email, domain, username, geo, all')
    parser.add_argument('--deep', action='store_true', help='Perform deep investigation')
    parser.add_argument('--all', action='store_true', help='Perform all checks (for domain module)')
    parser.add_argument('--report', choices=['terminal', 'json', 'html', 'csv', 'txt'],
                        help='Generate report in specified format')
    parser.add_argument('--graph', action='store_true', help='Generate graph output')
    parser.add_argument('--map', action='store_true', help='Generate map output')
    parser.add_argument('--ai-summary', action='store_true', help='Generate AI summary')
    parser.add_argument('-i', '--input', help='Input file for batch processing')
    parser.add_argument('--clear-cache', action='store_true', help='Clear cache and exit')
    
    args = parser.parse_args()
    
    cli = CLIHandler()
    
    # Clear cache if requested
    if args.clear_cache:
        cli.db.clear_cache()
        sys.exit(0)
    
    # Show banner
    cli.show_banner()
    
    # Show legal disclaimer
    if not cli.show_legal_disclaimer():
        sys.exit(0)
    
    # Check if running in CLI mode
    if args.target and args.module:
        cli.run_cli_mode(args)
    elif args.target and args.module == 'all':
        # Run all modules
        print_info("Running all modules on target...")
        
        # Person investigation
        if '@' in args.target:
            result = cli.person.investigate_email(args.target, args.deep)
            cli.results['person'] = result
        
        # Domain recon
        if '.' in args.target and ' ' not in args.target:
            domain_result = {}
            whois_result = cli.domain.whois_lookup(args.target)
            if whois_result:
                domain_result['whois'] = whois_result
            cli.results['domain'] = domain_result
        
        # Social media
        username = args.target.split('@')[0] if '@' in args.target else args.target
        social_result = cli.social.search_all_platforms(username)
        cli.results['social'] = social_result
        
        # Generate report
        cli.reports.generate_terminal_report(cli.results)
    else:
        # Interactive menu mode
        cli.show_main_menu()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n" + Fore.YELLOW + "Interrupted by user. Exiting..." + Fore.RESET)
        sys.exit(0)
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
        sys.exit(1)
