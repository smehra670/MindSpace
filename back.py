
from flask import (
    Flask, request, jsonify, render_template_string,
    redirect, url_for, session, send_from_directory
)
import os
import traceback


try:
    from mp import ask_mental, ask_motivation, make_fitness_plan
    print("✅ Imported agent helpers from mp.py")
except Exception as e:
    print("⚠️ mp.py import failed:", e)

    def ask_mental(msg: str) -> str:
        return ("You're not alone.\n"
                "• Try a slow 4–7–8 breath\n"
                "• Write one tiny next step\n"
                "• Text a friend to check in\n"
                "How can I support you?")

    def ask_motivation(feeling: str) -> str:
        return "\"Believe you can and you're halfway there.\" — Theodore Roosevelt"

    def make_fitness_plan(activities):
        return "Start with 15–20 min, 3×/week. Warm up, cool down, hydrate. 🏃‍♂️"

app = Flask(__name__)
app.secret_key = "dev-mindspace-secret" 


@app.route("/home.png")
def serve_home_png():

    return send_from_directory(os.getcwd(), "home.png")


BASE_CSS = """
:root{
  --bg:#0b0b0f;
  --bg-elev:#12121a;
  --card:rgba(22,22,30,.72);
  --ink:#f7f7fb;
  --muted:#a1a1b3;
  --line:#2a2a3a;
  --brand:#ff7a45;
  --brand2:#ffb347;
  --good:#10b981;
  --shadow:0 10px 30px rgba(0,0,0,.35);
}

*{box-sizing:border-box}
html,body{height:100%}
body{
  margin:0;
  font-family: Inter, ui-sans-serif, system-ui, Segoe UI, Roboto, Arial, sans-serif;
  color:var(--ink);
  background:
    radial-gradient(1000px 600px at 10% -10%, rgba(255,122,69,.08), transparent 55%),
    radial-gradient(900px 500px at 110% -10%, rgba(255,179,71,.08), transparent 55%),
    linear-gradient(180deg,var(--bg),#06060a 60%);
}

/* Topbar (glassy) */
.topbar{
  position:sticky; top:0; z-index:40;
  height:66px; display:flex; align-items:center; justify-content:space-between;
  padding:0 20px;
  background:linear-gradient(180deg, rgba(18,18,26,.85), rgba(18,18,26,.70));
  backdrop-filter:saturate(1.2) blur(14px);
  border-bottom:1px solid var(--line);
}
.brand{
  display:flex; align-items:center; gap:12px; font-weight:800; letter-spacing:.2px;
}
.badge{
  width:36px; height:36px; border-radius:10px;
  background:
    radial-gradient(80% 80% at 30% 30%, #fff3, transparent 60%),
    conic-gradient(from 210deg, var(--brand), var(--brand2), var(--brand), var(--brand2));
  box-shadow:0 8px 24px rgba(255,122,69,.25);
}
.navlinks{display:flex; align-items:center; gap:8px}
.link{
  text-decoration:none; color:#ffffff; font-weight:600;
  padding:.55rem .90rem; border-radius:999px; border:1px solid transparent;
  transition:all .18s ease;
}
.link:hover{background:#262636}
.link.ghost{border-color:var(--line); background:#181822}
.link.primary{
  color:#fff; border-color:#0000;
  background:linear-gradient(135deg, var(--brand), var(--brand2));
  box-shadow:0 10px 24px rgba(255,122,69,.25);
}
.link:focus-visible{outline:2px solid var(--brand2); outline-offset:2px}

/* App layout */
.main{max-width:1200px; margin:0 auto; padding:24px}
.card{
  background:var(--card);
  border:1px solid var(--line);
  border-radius:18px;
  box-shadow:var(--shadow);
}

/* Buttons */
.btn{
  display:inline-flex; align-items:center; justify-content:center; gap:.5rem;
  padding:.8rem 1.05rem; border-radius:12px; border:1px solid var(--line);
  background:#181822; font-weight:700; cursor:pointer; color:var(--ink);
  transition:transform .12s ease, background .12s ease, border-color .12s ease;
}
.btn:hover{transform:translateY(-1px); background:#1f1f2b; border-color:#3a3a4a}
.btn:active{transform:translateY(0)}
.btn.primary{
  background:linear-gradient(135deg,var(--brand),var(--brand2));
  color:#fff; border-color:#0000
}
.btn:focus-visible{outline:2px solid var(--brand2); outline-offset:2px}

/* Inputs */
.input{
  width:100%; padding:12px 14px; border-radius:12px;
  border:1px solid var(--line); background:#151520; color:var(--ink);
}
.input:focus{outline:2px solid #ffffff20; border-color:#3a3a4a}
.label{font-weight:700}
.helper{color:var(--muted); font-size:.92rem}

/* Pills / toggles */
.pill{
  display:inline-flex; align-items:center; gap:.55rem;
  padding:.5rem .8rem; border:1px solid var(--line);
  border-radius:999px; background:#151520; margin:.35rem .35rem 0 0;
  font-weight:700; color:var(--ink); user-select:none; cursor:pointer;
  transition:all .12s ease;
}
.pill:hover{background:#1a1a2a}
.pill input{appearance:none; width:18px; height:18px; border-radius:6px; border:1px solid #3a3a4a; display:inline-block; position:relative}
.pill input:checked{background:linear-gradient(135deg,var(--brand),var(--brand2)); border-color:#0000}
.pill input:checked::after{content:"✓"; position:absolute; inset:0; display:grid; place-items:center; font-size:.78rem}

/* Utility */
.grid{display:grid; gap:20px}
.center{display:grid; place-items:center}
.hidden{display:none}

/* ====== Home (hero) ====== */
.hero{
  min-height:calc(100vh - 66px);
  display:grid; grid-template-columns:1.05fr .95fr; gap:28px; align-items:center;
}
@media(max-width:980px){ .hero{grid-template-columns:1fr} }
.title{font-size:clamp(2.4rem, 5vw, 4rem); line-height:1.05; margin:0 0 10px; font-weight:800}
.lead{color:#c6c6d6; font-size:clamp(1rem, 1.6vw, 1.2rem); margin-bottom:22px}
.panel{padding:22px}

/* Right image wrapper */
.art{
  min-height:360px; max-width:440px; border-radius:26px; overflow:hidden;
  border:1px solid var(--line); box-shadow:var(--shadow); background:#161620;
  display:block;
}
.art img{width:100%; height:100%; object-fit:cover; display:block}

/* Features list */
.row{display:flex; gap:10px; align-items:center}
.check{
  width:22px; height:22px; border-radius:8px; display:grid; place-items:center; color:#fff;
  background:linear-gradient(135deg, var(--brand), var(--brand2));
}

/* ====== App page: full-height sidebar column ====== */
.app-frame{
  display:grid;
  grid-template-columns:300px 1fr;
  gap:24px;
  align-items:start;
  min-height:calc(100dvh - 66px); /* full height under topbar */
}
@media(max-width:1100px){ .app-frame{grid-template-columns:1fr} }

/* Sidebar stretches to bottom with internal scroll if needed */
.sidebar{
  position:sticky; top:66px; /* stick under topbar */
  align-self:stretch;
  height:calc(100dvh - 66px);
}
.sidecard{
  height:100%;
  display:flex; flex-direction:column;
  padding:14px;
  background:linear-gradient(180deg, rgba(24,24,34,.9), rgba(18,18,26,.8));
  backdrop-filter:saturate(1.1) blur(8px);
}
.menu{display:flex; flex-direction:column; gap:8px; overflow:auto; padding:6px}

/* Nav buttons */
.navbtn{
  appearance:none; border:1px solid var(--line); background:#141420;
  padding:12px 14px; border-radius:12px; font-weight:700; text-align:left; cursor:pointer; color:var(--ink);
  transition:all .12s ease;
}
.navbtn:hover{background:#1a1a2a; border-color:#3a3a4a}
.navbtn.active{
  background:linear-gradient(135deg,#201522,#141420);
  outline:2px solid rgba(255,122,69,.35);
  border-color:#3a3a4a;
}

/* Sidebar footer (fills bottom) */
.side-footer{
  margin-top:auto; padding:10px 8px; border-top:1px dashed #2e2e3c; color:#c8c8d4; font-size:.92rem;
}

/* Content area */
.content-area{display:grid; gap:20px}
.section{padding:0; overflow:hidden}
.header{
  padding:16px 20px; border-bottom:1px solid var(--line);
  display:flex; align-items:center; gap:10px; font-weight:800
}
.body{padding:18px 20px}

/* Chat bubbles */
.chat{max-height:58dvh; overflow:auto; padding:14px; background:#12121a}
.msg{display:flex; gap:10px; margin:10px 0}
.msg.user{justify-content:flex-end}
.bubble{
  max-width:640px; padding:12px 14px; border-radius:14px; border:1px solid var(--line);
  background:linear-gradient(180deg,#161622,#12121a); box-shadow:0 4px 10px rgba(0,0,0,.25)
}
.msg.user .bubble{
  background:linear-gradient(135deg,#ff7a45,#ffb347); color:#1a0f08; font-weight:700
}
.bar{
  display:flex; gap:10px; padding:12px 14px; border-top:1px solid var(--line);
  background:linear-gradient(180deg,#141420,#101018)
}
.inputbox{flex:1}

/* Micro motion */
@media (prefers-reduced-motion:no-preference){
  .btn,.navbtn,.pill{transition:transform .12s ease, background .12s ease, border-color .12s ease, outline-color .12s ease}
}
"""


HOME_HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>MindSpace — Find Your Calm</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
  <style>{{ css }}
  body{
    background:linear-gradient(180deg,#111111,#1c1c1c); /* simpler dark gradient */
  }
  .hero{
    min-height:calc(100vh - 66px);
    display:grid; grid-template-columns:1.05fr .95fr; gap:40px; align-items:center;
  }
  @media(max-width:980px){ .hero{grid-template-columns:1fr; text-align:center} }
  .title{font-size:clamp(2.6rem, 5vw, 4.4rem); line-height:1.1; margin:0 0 16px; font-weight:800}
  .lead{color:#d1d5db; font-size:clamp(1rem, 1.6vw, 1.25rem); margin-bottom:26px}
  .panel{padding:22px}
  .art{
    min-height:360px; max-width:440px; border-radius:28px; overflow:hidden;
    border:1px solid var(--line);
    box-shadow:0 16px 40px rgba(0,0,0,.45);
    background:var(--card);
    display:block;
    margin:auto;
  }
  .art img{width:100%; height:100%; object-fit:cover; display:block;}
  .features{margin-top:20px}
  .row{display:flex; gap:12px; align-items:center; margin-top:8px}
  .check{width:22px; height:22px; border-radius:6px; display:grid; place-items:center; color:#fff;
         background:linear-gradient(135deg, var(--brand), var(--brand2))}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand"><div class="badge"></div><div>MindSpace</div></div>
    <nav class="navlinks">
      {% if user %}
        <a class="link ghost" href="{{ url_for('app_page') }}">Dashboard</a>
        <a class="link" href="{{ url_for('logout') }}">Logout</a>
      {% else %}
        <a class="link" href="{{ url_for('login') }}">Log in</a>
        <a class="link primary" href="{{ url_for('signup') }}">Sign up</a>
      {% endif %}
    </nav>
  </header>

  <main class="main hero">
    <section>
      <h1 class="title">Find Your Calm</h1>
      <p class="lead">Sleep more. Stress less. Live better.</p>

      <div class="card panel features">
        <div class="row"><div class="check">✓</div><div>Fitness planner tailored to your activities</div></div>
        <div class="row"><div class="check">✓</div><div>Mental health chatbot for quick, caring support</div></div>
        <div class="row"><div class="check">✓</div><div>Motivational quotes based on how you feel</div></div>
      </div>
    </section>

    <aside class="art">
      <img src="/home.png" alt="MindSpace">
    </aside>
  </main>
</body>
</html>
"""

# -------------------------------------------------------
APP_HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>MindSpace App</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Poppins:wght@600;700&display=swap" rel="stylesheet">
  <style>{{ css }}</style>
</head>
<body>
  <header class="topbar">
    <div class="brand"><div class="badge"></div><div>MindSpace</div></div>
    <nav class="navlinks">
      <a class="link" href="{{ url_for('home_page') }}">Home</a>
      {% if user %}
        <a class="link" href="{{ url_for('logout') }}">Logout</a>
      {% else %}
        <a class="link" href="{{ url_for('login') }}">Log in</a>
        <a class="link primary" href="{{ url_for('signup') }}">Sign up</a>
      {% endif %}
    </nav>
  </header>

  <main class="main app-frame">
    <!-- Sidebar (full height) -->
    <aside class="sidebar">
      <div class="card sidecard">
        <div style="font-weight:800; margin:4px 4px 10px">Tools</div>
        <div class="menu" id="nav">
          <button type="button" class="navbtn active" data-tab="mental">🧠 Mental Chat</button>
          <button type="button" class="navbtn" data-tab="quotes">💬 Quotes</button>
          <button type="button" class="navbtn" data-tab="fitness">💪 Fitness</button>
        </div>
        <div class="side-footer">
          <div style="opacity:.9">Logged in as: <strong>{{ user or "Guest" }}</strong></div>
          <div class="helper" style="margin-top:6px">Tip: Press <code>Enter</code> to send.</div>
        </div>
      </div>
    </aside>

    <!-- Content -->
    <section class="content-area">

      <!-- Mental -->
      <div id="tab-mental" class="card section">
        <div class="header"><div>🧠</div><div>Mental Health Chat</div></div>
        <div class="body">
          <div id="chatScroll" class="card chat" style="border-radius:12px">
            <div class="msg">
              <div class="bubble">Hey, I'm here with you. What's on your mind?</div>
            </div>
          </div>
        </div>
        <div class="bar">
          <input class="input inputbox" id="chatInput" placeholder="Type your message...">
          <button type="button" class="btn primary" id="sendChat">Send</button>
          <button type="button" class="btn" id="resetChat">Reset</button>
        </div>
      </div>

      <!-- Quotes -->
      <div id="tab-quotes" class="card section hidden">
        <div class="header"><div>💬</div><div>Motivational Quotes</div></div>
        <div class="body center" style="min-height:260px">
          <div style="text-align:center">
            <div id="quoteText" style="font-weight:800; font-size:1.4rem">Tell me how you feel</div>
            <div id="quoteAuthor" class="helper" style="margin-top:6px"></div>
          </div>
        </div>
        <div class="bar">
          <input class="input inputbox" id="feelInput" placeholder="e.g., anxious about exams">
          <button type="button" class="btn primary" id="getQuote">Send</button>
          <button type="button" class="btn" id="resetQuote">Reset</button>
        </div>
      </div>

      <!-- Fitness -->
      <div id="tab-fitness" class="card section hidden">
        <div class="header"><div>💪</div><div>Fitness Planner (14-Day)</div></div>
        <div class="body">
          <div>
            <label class="pill"><input type="checkbox" value="cardio"> 🏃 Cardio</label>
            <label class="pill"><input type="checkbox" value="weight lifting"> 🏋️ Weight Lifting</label>
            <label class="pill"><input type="checkbox" value="meditation"> 🧘 Meditation</label>
            <label class="pill"><input type="checkbox" value="calisthenics"> 💪 Calisthenics</label>
          </div>
          <div id="planOut" class="card" style="margin-top:14px; padding:14px; border-radius:12px"></div>
        </div>
        <div class="bar">
          <div class="helper" style="flex:1">Choose your vibe, then generate ✨</div>
          <button type="button" class="btn primary" id="makePlan">Generate</button>
          <button type="button" class="btn" id="resetPlan">Reset</button>
        </div>
      </div>

    </section>
  </main>

<script>
document.addEventListener('DOMContentLoaded', function () {
  // NAV tabs
  var nav = document.getElementById('nav');
  if (nav) {
    nav.addEventListener('click', function(e){
      var b = e.target.closest('button'); if(!b) return;
      document.querySelectorAll('#nav .navbtn').forEach(function(x){ x.classList.remove('active'); });
      b.classList.add('active');
      var id = b.dataset.tab;
      document.querySelectorAll('[id^="tab-"]').forEach(function(s){ s.classList.add('hidden'); });
      var pane = document.getElementById('tab-'+id);
      if (pane) pane.classList.remove('hidden');
    });
  }

  // Utils
  function addMsg(text, who){
    if (who === void 0) { who = 'bot'; }
    var row=document.createElement('div'); row.className='msg'+(who==='user'?' user':'');
    var bubble=document.createElement('div'); bubble.className='bubble'; bubble.innerText=text;
    row.appendChild(bubble);
    var box=document.getElementById('chatScroll'); box.appendChild(row); box.scrollTop=box.scrollHeight;
  }

  // Chat
  (function(){
    var input=document.getElementById('chatInput');
    var send=document.getElementById('sendChat');
    var reset=document.getElementById('resetChat');
    if(!input || !send || !reset) return;
    var history=[];
    async function doSend(){
      var msg=input.value.trim(); if(!msg) return;
      addMsg(msg,'user'); input.value='';
      var payload={message:msg, history:history.slice(-8)};
      try{
        var r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
        var d=await r.json();
        addMsg(d.response||"I'm here with you 💙");
        history.push({role:'user',text:msg},{role:'assistant',text:d.response||''});
      }catch(err){
        addMsg("Network error — try again?");
      }
    }
    send.addEventListener('click', function(e){ e.preventDefault(); doSend(); });
    input.addEventListener('keydown', function(e){ if(e.key==='Enter'){ e.preventDefault(); doSend(); }});
    reset.addEventListener('click', function(e){ e.preventDefault(); var box=document.getElementById('chatScroll'); box.innerHTML=''; addMsg("Hey, I'm here with you. What's on your mind?"); });
  })();

  // Quotes
  (function(){
    var feel=document.getElementById('feelInput');
    var go=document.getElementById('getQuote');
    var reset=document.getElementById('resetQuote');
    var q=document.getElementById('quoteText');
    var a=document.getElementById('quoteAuthor');
    if(!feel || !go || !reset || !q || !a) return;
    async function run(){
      var feeling=feel.value.trim(); if(!feeling) return;
      q.textContent='Finding something perfect…'; a.textContent='';
      try{
        var r=await fetch('/quote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({feeling:feeling})});
        var d=await r.json(); var txt=d.response||"You've got this.";
        var m = txt.match(/^[""](.*?)[""]\\s*[—-]\\s*(.*)$/);
        if(m){ q.textContent='"'+m[1]+'"'; a.textContent='— '+m[2]; } else { q.textContent=txt; }
      }catch(err){
        q.textContent="Couldn't fetch a quote right now."; a.textContent='';
      }
    }
    go.addEventListener('click', function(e){ e.preventDefault(); run(); });
    feel.addEventListener('keydown', function(e){ if(e.key==='Enter'){ e.preventDefault(); run(); }});
    reset.addEventListener('click', function(e){ e.preventDefault(); feel.value=''; q.textContent='Tell me how you feel'; a.textContent=''; });
  })();

  // Fitness
  (function(){
    var make=document.getElementById('makePlan');
    var reset=document.getElementById('resetPlan');
    var out=document.getElementById('planOut');
    if(!make || !reset || !out) return;
    async function build(){
      var acts=[].slice.call(document.querySelectorAll('input[type=checkbox]:checked')).map(function(x){return x.value;});
      if(!acts.length){ out.textContent='Select at least one activity.'; return; }
      out.textContent='Building your plan…';
      try{
        var r=await fetch('/fitness',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({activities:acts})});
        var d=await r.json(); out.innerHTML=(d.response||'Try 15–20 minutes, 3× this week.').replace(/\\n/g,'<br>');
      }catch(err){
        out.textContent='Network error — please try again.';
      }
    }
    make.addEventListener('click', function(e){ e.preventDefault(); build(); });
    reset.addEventListener('click', function(e){ e.preventDefault(); document.querySelectorAll('input[type=checkbox]').forEach(function(c){c.checked=false;}); out.innerHTML=''; });
  })();
});
</script>
</body>
</html>
"""


AUTH_CSS = """
<style>{{ css }}
.auth{
  min-height:calc(100vh - 66px); display:grid; grid-template-columns:1.05fr .95fr; gap:24px; align-items:center;
}
@media(max-width:980px){ .auth{grid-template-columns:1fr} .art{min-height:260px} }
.formbox{padding:24px}
.title{font-weight:800; font-size:2rem; margin:0 0 6px}
.actions{display:flex; gap:10px; align-items:center; margin-top:10px}
.art{
  min-height:360px; max-width:420px; border-radius:26px; overflow:hidden; border:1px solid var(--line);
  box-shadow:var(--shadow); background:#161620; display:block;
}
.art img{width:100%; height:100%; object-fit:cover; display:block}
</style>
"""

LOGIN_HTML = f"""
<!doctype html>
<html>
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Log in — MindSpace</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
  {AUTH_CSS}
</head>
<body>
  <header class="topbar">
    <div class="brand"><div class="badge"></div><div>MindSpace</div></div>
    <nav class="navlinks">
      <a class="link" href="{{{{ url_for('home_page') }}}}">Home</a>
      <a class="link primary" href="{{{{ url_for('signup') }}}}">Sign up</a>
    </nav>
  </header>

  <main class="main auth">
    <section class="card formbox">
      <h2 class="title">Welcome back</h2>
      <div class="helper">Log in with your username and password.</div>
      <form method="post" style="margin-top:14px" class="grid">
        <div>
          <div class="label">Username</div>
          <input class="input" name="username" required>
        </div>
        <div>
          <div class="label">Password</div>
          <input class="input" type="password" name="password" required>
        </div>
        <div class="actions">
          <button class="btn primary" type="submit">Sign in</button>
          <a class="link" href="{{{{ url_for('signup') }}}}">Create account</a>
        </div>
      </form>
    </section>
    <aside class="art">
      <img src="/home.png" alt="MindSpace">
    </aside>
  </main>
</body>
</html>
"""

SIGNUP_HTML = f"""
<!doctype html>
<html>
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Sign up — MindSpace</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
  {AUTH_CSS}
</head>
<body>
  <header class="topbar">
    <div class="brand"><div class="badge"></div><div>MindSpace</div></div>
    <nav class="navlinks">
      <a class="link" href="{{{{ url_for('home_page') }}}}">Home</a>
      <a class="link" href="{{{{ url_for('login') }}}}">Log in</a>
    </nav>
  </header>

  <main class="main auth">
    <section class="card formbox">
      <h2 class="title">Create your account</h2>
      <div class="helper">Just a username and password — quick and easy.</div>
      <form method="post" style="margin-top:14px" class="grid">
        <div>
          <div class="label">Username</div>
          <input class="input" name="username" required>
        </div>
        <div>
          <div class="label">Password</div>
          <input class="input" type="password" name="password" minlength="6" required>
        </div>
        <div class="actions">
          <button class="btn primary" type="submit">Sign up</button>
          <a class="link" href="{{{{ url_for('login') }}}}">I already have an account</a>
        </div>
      </form>
    </section>
    <aside class="art">
      <img src="/home.png" alt="MindSpace">
    </aside>
  </main>
</body>
</html>
"""



@app.get("/")
def home_page():
    return render_template_string(HOME_HTML, css=BASE_CSS, user=session.get("user"))

@app.get("/app")
def app_page():
    return render_template_string(APP_HTML, css=BASE_CSS, user=session.get("user"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        u = (request.form.get("username") or "").strip()
        p = (request.form.get("password") or "").strip()
        if u and p:
            session["user"] = u
            return redirect(url_for("app_page"))
    return render_template_string(LOGIN_HTML, css=BASE_CSS)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        u = (request.form.get("username") or "").strip()
        p = (request.form.get("password") or "").strip()
        if u and p:
            session["user"] = u  
            return redirect(url_for("app_page"))
    return render_template_string(SIGNUP_HTML, css=BASE_CSS)

@app.get("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home_page"))



@app.post("/chat")
def chat():
    try:
        data = request.get_json(force=True) or {}
        msg = (data.get("message") or "").strip()
        hist = data.get("history") or []
        if not msg:
            return jsonify({"error": "message is required"}), 400

        convo_lines = []
        for t in hist[-8:]:
            role = "User" if t.get("role") == "user" else "You"
            convo_lines.append(f"{role}: {t.get('text','')}")
        convo = "\n".join(convo_lines)

        prompt = f"""
You are MindSpace, an empathetic teen mental-health chatbot.

Write a SHORT reply (<= 120 words).
Structure strictly:
- One short validating sentence.
- Then 3–4 bullet lines, each starting with "• " and on its own line.
- End with a brief check-in question (<= 10 words).
- No giant paragraphs. No diagnosis or medical claims.

Conversation so far:
{convo}

User: {msg}
"""
        reply = ask_mental(prompt) or (
            "You're not alone.\n"
            "• 4–7–8 breath\n"
            "• One tiny next step\n"
            "• Text a friend\n"
            "What would help first?"
        )
        return jsonify({"response": reply})
    except Exception:
        traceback.print_exc()
        return jsonify({"response": "Sorry, I hit a hiccup. Want to try again?"})

@app.post("/quote")
def quote():
    try:
        data = request.get_json(force=True) or {}
        feeling = (data.get("feeling") or "").strip()
        if not feeling:
            return jsonify({"error": "feeling is required"}), 400
        reply = ask_motivation(feeling) or "\"This too shall pass.\" — Unknown"
        return jsonify({"response": reply})
    except Exception:
        traceback.print_exc()
        return jsonify({"response": "Couldn't fetch a quote right now."})

@app.post("/fitness")
def fitness():
    try:
        data = request.get_json(force=True) or {}
        activities = data.get("activities") or []
        if not isinstance(activities, list):
            return jsonify({"error": "activities must be a list"}), 400
        reply = make_fitness_plan(activities) or "Pick at least one activity to begin!"
        return jsonify({"response": reply})
    except Exception:
        traceback.print_exc()
        return jsonify({"response": "Couldn't build the plan right now."})


if __name__ == "__main__":
    print("🏠 Home:     http://127.0.0.1:8000")
    print("📱 App:      http://127.0.0.1:8000/app")
    app.run(host="0.0.0.0", port=8000, debug=True)
