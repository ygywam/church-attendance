import codecs
import re

# 1. Update Code.gs
with codecs.open('Code.gs', 'r', 'utf-8') as f:
    code_gs = f.read()

login_func = """
/**
 * 로그인 처리 함수
 */
function processLogin(username, password) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("users");
  if (!sheet) return { success: false, message: "users 시트가 없습니다." };

  var data = sheet.getDataRange().getValues();
  if (data.length <= 1) return { success: false, message: "등록된 사용자가 없습니다." };

  var headers = data[0];
  var idIdx = headers.indexOf("아이디");
  var pwIdx = headers.indexOf("비밀번호");
  var nameIdx = headers.indexOf("이름");
  var roleIdx = headers.indexOf("역할");
  var groupIdx = headers.indexOf("소그룹");

  if (idIdx === -1 || pwIdx === -1) return { success: false, message: "users 시트 형식이 잘못되었습니다. (아이디/비밀번호 열 필요)" };

  for (var i = 1; i < data.length; i++) {
    var row = data[i];
    if (String(row[idIdx]) === String(username) && String(row[pwIdx]) === String(password)) {
      var groupsStr = row[groupIdx] !== undefined ? String(row[groupIdx]) : "";
      var groups = groupsStr.split(",").map(function(s){return s.trim();}).filter(function(s){return s;});
      return {
        success: true,
        user: {
          id: row[idIdx],
          name: row[nameIdx] !== undefined ? row[nameIdx] : "",
          role: row[roleIdx] !== undefined ? row[roleIdx] : "",
          groups: groups
        }
      };
    }
  }
  return { success: false, message: "아이디 또는 비밀번호가 일치하지 않습니다." };
}
"""
if "function processLogin" not in code_gs:
    code_gs += login_func
    with codecs.open('Code.gs', 'w', 'utf-8') as f:
        f.write(code_gs)

# 2. Update index.html
with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# Add Login UI & Wrap App
login_ui = '''</head>
<body>
  <div id="login-container" class="container section active" style="max-width: 400px; margin: 100px auto; padding: 30px;">
    <h2 style="text-align:center; color:var(--color-primary); margin-bottom:20px;">온정교회 관리자 로그인</h2>
    <div style="margin-bottom:15px;">
      <label style="display:block; margin-bottom:5px; color:var(--color-text);">아이디</label>
      <input type="text" id="loginId" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;">
    </div>
    <div style="margin-bottom:25px;">
      <label style="display:block; margin-bottom:5px; color:var(--color-text);">비밀번호</label>
      <input type="password" id="loginPw" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;" onkeypress="if(event.keyCode===13) doLogin()">
    </div>
    <button id="loginBtn" onclick="doLogin()" style="width:100%; padding:12px; font-size:18px; border-radius:8px;">로그인</button>
    <div id="loginError" style="color:red; text-align:center; margin-top:15px; font-size:14px;"></div>
  </div>

  <div id="app-container" style="display:none;">'''

if 'id="login-container"' not in html:
    html = html.replace('</head>\n<body>', login_ui)
    
    # modify header for logout
    old_header = '<div id="header">\n    <h2>온정교회 출석부</h2>\n  </div>'
    new_header = '''<div id="header" style="display:flex; justify-content:space-between; align-items:center;">
    <h2 style="margin:0;">온정교회 출석부</h2>
    <button onclick="doLogout()" style="padding: 6px 12px; font-size: 14px; width:auto; border-radius: 5px; background: #ef4444;">로그아웃</button>
  </div>'''
    html = html.replace(old_header, new_header)

    # close app-container right before script
    html = html.replace('  <!-- 외부 라이브러리 -->', '  </div>\n\n  <!-- 외부 라이브러리 -->')

# Replace initialization JS logic
js_regex = r'window\.onload = function\(\) \{.*?\};'
new_init = '''let currentUser = null;

    window.onload = function() {
      checkLogin();
    };

    function checkLogin() {
      let saved = localStorage.getItem('church_user');
      if (saved) {
        currentUser = JSON.parse(saved);
        showApp();
      } else {
        document.getElementById('login-container').style.display = 'block';
        document.getElementById('app-container').style.display = 'none';
      }
    }

    function doLogin() {
      const id = document.getElementById('loginId').value;
      const pw = document.getElementById('loginPw').value;
      if(!id || !pw) return;
      const btn = document.getElementById('loginBtn');
      btn.disabled = true; btn.innerText = "로그인 중...";
      document.getElementById('loginError').innerText = "";
      
      google.script.run.withSuccessHandler(res => {
        btn.disabled = false; btn.innerText = "로그인";
        if(res.success) {
          localStorage.setItem('church_user', JSON.stringify(res.user));
          currentUser = res.user;
          showApp();
        } else {
          document.getElementById('loginError').innerText = res.message;
        }
      }).withFailureHandler(err => {
        btn.disabled = false; btn.innerText = "로그인";
        document.getElementById('loginError').innerText = "오류: " + err.message;
      }).processLogin(id, pw);
    }

    function doLogout() {
      if(!confirm("로그아웃 하시겠습니까?")) return;
      localStorage.removeItem('church_user');
      currentUser = null;
      document.getElementById('app-container').style.display = 'none';
      document.getElementById('login-container').style.display = 'block';
      document.getElementById('loginId').value = "";
      document.getElementById('loginPw').value = "";
    }

    function showApp() {
      document.getElementById('login-container').style.display = 'none';
      document.getElementById('app-container').style.display = 'block';
      const now = new Date();
      const y = now.getFullYear();
      const m = String(now.getMonth()+1).padStart(2, '0');
      const d = String(now.getDate()).padStart(2, '0');
      document.getElementById("attDate").value = `${y}-${m}-${d}`;
      fetchData();
    }'''

html = re.sub(js_regex, new_init, html, flags=re.DOTALL)

# Update `updateGroupSelect` to filter by currentUser
old_group_sel = '''function updateGroupSelect() {
      const sel = document.getElementById("grpSelect");
      sel.innerHTML = "<option value='전체 보기'>전체 보기</option>";
      if (globalData && globalData.groups) {
        globalData.groups.forEach(g => {
          sel.innerHTML += `<option value='${g}'>${g}</option>`;
        });
      }
    }'''
new_group_sel = '''function updateGroupSelect() {
      const sel = document.getElementById("grpSelect");
      sel.innerHTML = "";
      let allowedGroups = [];
      if (currentUser && (currentUser.role === 'admin' || currentUser.role === 'viewer')) {
        sel.innerHTML = "<option value='전체 보기'>전체 보기</option>";
        allowedGroups = globalData.groups || [];
      } else if (currentUser && currentUser.groups) {
        allowedGroups = (globalData.groups || []).filter(g => currentUser.groups.includes(g));
      }
      
      allowedGroups.forEach(g => {
        sel.innerHTML += `<option value='${g}'>${g}</option>`;
      });
      
      // 만약 선택 가능한 그룹이 한 개뿐이면 자동 선택
      if(allowedGroups.length === 1 && sel.value !== allowedGroups[0]) {
        sel.value = allowedGroups[0];
      }
    }'''
html = html.replace(old_group_sel, new_group_sel)

# Update `initStatsTab` group logic
old_stats_group = '''if (globalData && globalData.groups) {
        const sel = document.getElementById("grpSelectStats");
        sel.innerHTML = "<option value='전체 보기'>전체 보기</option>";
        globalData.groups.forEach(g => {
          sel.innerHTML += `<option value='${g}'>${g}</option>`;
        });
      }'''
new_stats_group = '''if (globalData && globalData.groups) {
        const sel = document.getElementById("grpSelectStats");
        sel.innerHTML = "";
        let allowedGroups = [];
        if (currentUser && (currentUser.role === 'admin' || currentUser.role === 'viewer')) {
          sel.innerHTML = "<option value='전체 보기'>전체 보기</option>";
          allowedGroups = globalData.groups || [];
        } else if (currentUser && currentUser.groups) {
          allowedGroups = (globalData.groups || []).filter(g => currentUser.groups.includes(g));
        }
        allowedGroups.forEach(g => {
          sel.innerHTML += `<option value='${g}'>${g}</option>`;
        });
      }'''
html = html.replace(old_stats_group, new_stats_group)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
