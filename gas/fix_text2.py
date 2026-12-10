import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. User wants WELCOME -> "회정교회 출석체크 시스템" (Wait, the badge? The user crossed out the badge in red and wrote "회정교회 출석체크 시스템". But wait! I ALREADY have #login-title saying "회정교회 출석체크 시스템" right below the badge, powered by the typing effect! 
# In their screenshot, they saw "회정교회 출석체크 시스템" written statically in the image, and the badge "CHURCH SERVICE" was boxed in red. 
# Let's just remove the badge entirely, because the typing effect types "회정교회 출석체크 시스템" into #login-title anyway. Wait, the user might have seen the title "회정교회 출석체크 시스템" because in their restored version there was no typing effect, or it was hardcoded. In my `build_perfect`, `#login-title` is empty and filled by JS. I will make sure the badge is removed.

html = re.sub(r'<span class="badge">.*?</span>', '', html, flags=re.DOTALL)

# 2. Text "예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!"
html = re.sub(r'<p style="margin-top:10px; font-size:14px; opacity:0\.8;">.*?</p>', 
              '<p style="margin-top:10px; font-size:16px; font-weight:500; opacity:0.9; line-height:1.5;">예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!</p>', html, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
