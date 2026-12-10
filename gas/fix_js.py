import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx1 = html.find('let currentUser = null;')
idx2 = html.find('function updateGroupSelect()')

clean_js = '''let currentUser = null;
    const textToType = "회정교회 출석체크 시스템";
    let typeIdx = 0;
    let typeTimer = null;

    window.onload = function() {
      checkLogin();
    };

    function typeEffect() {
      if (typeIdx < textToType.length) {
        document.getElementById('login-title').innerHTML += textToType.charAt(typeIdx);
        typeIdx++;
        typeTimer = setTimeout(typeEffect, 100);
      }
    }

    function checkLogin() {
      let saved = localStorage.getItem('church_user');
      if (saved) {
        currentUser = JSON.parse(saved);
        showApp();
      } else {
        document.getElementById('login-wrapper').style.display = 'block';
        document.getElementById('app-container').style.display = 'none';
        
        // Typing effect reset and start
        clearTimeout(typeTimer);
        document.getElementById('login-title').innerHTML = "";
        typeIdx = 0;
        typeEffect();
      }
    }

    function switchAuth(type) {
      if (type === 'login') {
        document.getElementById('formLogin').style.display = 'block';
        document.getElementById('formSignup').style.display = 'none';
        document.getElementById('tabLogin').classList.add('active');
        document.getElementById('tabSignup').classList.remove('active');
        document.getElementById('loginError').innerText = "";
      } else {
        document.getElementById('formLogin').style.display = 'none';
        document.getElementById('formSignup').style.display = 'block';
        document.getElementById('tabLogin').classList.remove('active');
        document.getElementById('tabSignup').classList.add('active');
        document.getElementById('signupError').innerText = "";
      }
    }

    function doSignup() {
      const name = document.getElementById('regName').value.trim();
      const id = document.getElementById('regId').value.trim();
      const pw = document.getElementById('regPw').value.trim();
      const pwChk = document.getElementById('regPwChk').value.trim();
      
      const err = document.getElementById('signupError');
      err.innerText = "";
      
      if(!name || !id || !pw) { err.innerText = "모든 항목을 입력해 주세요."; return; }
      if(pw !== pwChk) { err.innerText = "비밀번호가 일치하지 않습니다."; return; }
      
      const btn = document.getElementById('signupBtn');
      btn.disabled = true; btn.innerText = "처리 중...";

      google.script.run.withSuccessHandler(res => {
        btn.disabled = false; btn.innerText = "가입하기";
        if(res.success) {
          alert(res.message);
          switchAuth('login');
          document.getElementById('loginId').value = id;
          document.getElementById('loginPw').value = "";
        } else {
          err.innerText = res.message;
        }
      }).withFailureHandler(err => {
        btn.disabled = false; btn.innerText = "가입하기";
        document.getElementById('signupError').innerText = "오류: " + err.message;
      }).processSignup(name, id, pw);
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
      document.getElementById('login-wrapper').style.display = 'block';
      document.getElementById('loginId').value = "";
      document.getElementById('loginPw').value = "";
      
      clearTimeout(typeTimer);
      document.getElementById('login-title').innerHTML = "";
      typeIdx = 0;
      typeEffect();
    }

    function showApp() {
      document.getElementById('login-wrapper').style.display = 'none';
      document.getElementById('app-container').style.display = 'flex'; // Use flex so column/row applies
      
      // Select the first tab if none active
      document.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
      const firstTab = document.querySelector('.tab-item');
      if (firstTab) firstTab.classList.add('active');
      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      document.getElementById('sec-attendance').classList.add('active');

      const now = new Date();
      const y = now.getFullYear();
      const m = String(now.getMonth()+1).padStart(2, '0');
      const d = String(now.getDate()).padStart(2, '0');
      document.getElementById("attDate").value = `${y}-${m}-${d}`;
      fetchData();
    }

    '''

if idx1 != -1 and idx2 != -1:
    html = html[:idx1] + clean_js + html[idx2:]
    with codecs.open('index.html', 'w', 'utf-8') as f:
        f.write(html)
