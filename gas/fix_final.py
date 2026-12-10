import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# Completely remove the textToType and typeEffect block
html = re.sub(r'const textToType = ".*?function typeEffect\(\) \{.*?\}', '', html, flags=re.DOTALL)

# Adjust login-left width for PC so it doesn't wrap
# I'll modify the flex for login-left
html = html.replace('.login-left { flex: 0.8;', '.login-left { flex: 1.0;')

# Add the SVG logo before the login-title
svg_logo = '''<svg width="60" height="60" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" style="margin-bottom:15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">
  <path d="M20 20 L50 10 L80 20 L80 80 L50 90 L20 80 Z" fill="#ffffff" opacity="0.9" />
  <path d="M50 10 L50 90" stroke="#2563eb" stroke-width="4" />
  <path d="M35 45 L65 45" stroke="#2563eb" stroke-width="4" />
  <path d="M50 25 L50 75" stroke="#2563eb" stroke-width="4" />
</svg>'''

html = html.replace('<h2 id="login-title"', svg_logo + '\n          <h2 id="login-title"')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
