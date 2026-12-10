import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

show_app_injection = '''document.getElementById('login-wrapper').style.display = 'none';
      document.getElementById('app-container').style.display = 'block';
      
      if (currentUser) {
        const welcomeText = (currentUser.name || '알수없음') + "님 환영합니다";
        const pcDisplay = document.getElementById('currentUserDisplayPC');
        const mobDisplay = document.getElementById('currentUserDisplayMobile');
        if(pcDisplay) pcDisplay.innerText = welcomeText;
        if(mobDisplay) mobDisplay.innerText = welcomeText;
      }'''

html = re.sub(r"document\.getElementById\('login-wrapper'\)\.style\.display = 'none';\s*document\.getElementById\('app-container'\)\.style\.display = 'block';", show_app_injection, html)

# Fix lunar
html = html.replace('b.name + (b.isLunar ? " [음]" : "") + (b.isLunar ? " [음]" : "")', 'b.name + (b.isLunar ? " [음]" : "")')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
