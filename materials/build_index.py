"""Landing page."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pagelib import *
donor = (ROOT.parent/"learn-ship-data-app-aws-with-phoebe/index.html").read_text()
style_css = re.search(r"<style>.*?</style>", donor, re.S).group(0)
G,Y,O,R = "#34D399","#FBBF24","#FB923C","#F87171"
S = [
 ("⚖️",Y,"core","Choose a model with your own questions and rules, send one kind of request to many models, and have a second one ready.","Score three models, and choose the cheapest that passes",["Your own test","One request","A second model"]),
 ("📄",Y,"core","Find the right leaflet page, keep old ones and other clinics away, show the source, and say \"I do not know\".","Find the page a person would choose",["Labels first","Knowledge Bases","Show the source"]),
 ("🔁",O,"stretch","Give a model tools, write the loop behind an agent, stop it, and ask the patient before a change.","Write the loop, and refuse four kinds of trouble",["The loop","Limits","AgentCore, MCP"]),
 ("🛡️",O,"stretch","Check questions and answers with Guardrails, protect private details, and survive a leaflet that gives orders.","Set a limit, and count the good answers you lose",["Guardrails","What they miss","Check the source"]),
 ("🎚️",O,"stretch","Compare two versions group by group, reuse repeated text, and meet four goals at the same time.","Stop a release that looks better overall",["Better for whom?","Pay less","Four goals"]),
 ("🎤",R,"capstone","Log what each step did, find out why an answer went wrong, and show a customer what works and what does not.","60-minute live build, from one paragraph to a demo",["One log line","Find the cause","Honest demo"]),
]
cards = "".join(f'''<a class="course-card" href="courses/{PAGES[i][0]}" style="--diff:{d}"><span class="cicon">{ic}</span><span class="cnum">Session {i+1} · {lv}</span><h3>{PAGES[i][1]}</h3><p>{p}</p><p><strong>Drill:</strong> {dr}.</p>{'<span class="meta"><span class="pill amber">▶ Start here</span></span>' if i==0 else '<span class="meta"><span class="pill amber">★ live build</span></span>' if i==5 else ''}</a>
''' for i,(ic,d,lv,p,dr,_) in enumerate(S))
cards += f'''<a class="course-card" href="courses/{LAB[0]}" style="--diff:{R}"><span class="cicon">☁️</span><span class="cnum">AWS lab · capstone</span><h3>A real model</h3><p>Run the assistant on your own AWS account, ask it 40 questions, attack it, write down how good it is, and remove it.</p><p><strong>You need:</strong> an AWS account and about two hours.</p><span class="meta"><span class="pill amber">☁️ real AWS</span></span></a>
'''
mm = {"title":"GenAI on\nBedrock","centerColor":C["deep"],"sessions":[{"label":lab,"href":"courses/"+PAGES[i][0],"color":s[1],"concepts":[{"label":c,"href":"courses/"+PAGES[i][0]+f"#part-{k+1}"} for k,c in enumerate(s[5])]} for i,(s,lab) in enumerate(zip(S,["Which\nmodel?","From the\nleaflets","It can\nact","Safe\nenough","Good, fast,\ncheap","Request\nto demo"]))]}
def path(name, ns, why):
    a = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{PAGES[n-1][0]}">{n}</a>' for n in ns)
    return f'<div class="path"><b>{name}</b>{a}<span style="font-size:.82rem;color:var(--muted)">{why}</span></div>'
desc = "Six sessions and one AWS lab: build an assistant that answers from a clinic's leaflets and can move an appointment, and prove that it is good enough. A timed Python drill in each session. Helps you prepare for AWS Generative AI Developer - Professional. Free, by Phoebe Fu."
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Learn Production GenAI on Bedrock with Phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}{SLUG}/">
<meta property="og:image" content="{base}{SLUG}/assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<!-- social:end -->
<title>Learn Production GenAI on Bedrock with Phoebe</title>
<link rel="stylesheet" href="assets/style.css{V}">
{style_css}
</head>
<body>
<header class="masthead"><div class="wrap">
<div class="eyebrow">Learn with Phoebe · AWS generative AI</div>
<h1>Learn <span class="accent">Production GenAI on Bedrock</span> with Phoebe</h1>
<p class="sub">A demo that works once is easy. Build an assistant that answers patients from the clinic's own leaflets and can move an appointment. Then find out if it is good enough: test it, limit it, attack it, and check the bill. For the AWS Generative AI Developer - Professional exam.</p>
<div class="stats-row"><div class="stat"><b data-count="6">6</b><span>sessions</span></div><div class="stat"><b data-count="1">1</b><span>AWS lab</span></div><div class="stat"><b data-count="6">6</b><span>Python drills</span></div><div class="stat"><b data-count="1">1</b><span>AWS exam</span></div></div>
</div></header>
<main class="wrap">
<section class="section"><div class="paths" style="margin-top:0"><h2>The six sessions 🎯</h2>
<p class="plede">You help <strong>Brackenhall Clinics</strong>, a constructed group of four clinics, add an assistant to their booking page. Sessions 1 to 5 take 45 minutes: 15 of ideas, a 25-minute drill and a short quiz. Session 6 takes 80 minutes, because it ends with a 60-minute live build. You need basic Python. The drills use saved answers, so you need an AWS account only for the lab.</p></div>
<div class="course-grid">
{cards}</div>
<div class="diff-legend"><span><i style="background:{G}"></i>foundations</span><span><i style="background:{Y}"></i>core</span><span><i style="background:{O}"></i>stretch</span><span><i style="background:{R}"></i>capstone</span></div></section>
<section class="section"><div class="paths"><h2>Choose your path 🗺️</h2><p class="plede">New to this? Go in order. Short of time? Choose the row that fits.</p>
{path("🎓 GenAI Developer exam",[1,2,3,4,5,6],"all six, then the lab and AWS practice questions")}
{path("🛠️ Forward deployed engineer practice",[1,3,5,6],"model choice, the loop, releases, live build")}
{path("🔐 Security review next week",[3,4],"what it may do, then what it may say")}
{path("🐞 It gives wrong answers",[2,6,4],"the right page, the cause, then the limit")}
</div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>Your passport 🎫</h2><p class="plede">Answer all three quiz questions in a session to stamp it. Stamps are saved in this browser only.</p></div><div class="pp-strip"></div></section>
<section class="section"><div class="not-this"><h3>Looking for something else? 🧭</h3><table class="clean">
<tr><th>If you want to</th><th>Go here</th></tr>
<tr><td>Write your first Bedrock request, and learn what a token costs</td><td>{lk("learn-aws-with-phoebe","AWS for Data and AI Teams")}</td></tr>
<tr><td>Go deeper into searching documents for a model</td><td>{lk("learn-rag-with-phoebe","Learn RAG")}</td></tr>
<tr><td>Build test sets, and let a model do the marking</td><td>{lk("learn-ai-evals-with-phoebe","Learn Evals")}</td></tr>
<tr><td>Attack an AI system before someone else does</td><td>{lk("learn-ai-red-team-with-phoebe","AI Red Team")}</td></tr>
<tr><td>Build the booking app itself</td><td>{lk("learn-aws-serverless-with-phoebe","Serverless and Event-Driven Apps")}</td></tr></table></div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>What is real here 🧾</h2></div><table class="clean">
<tr><th>What</th><th>Status</th></tr>
<tr><td>AWS facts, limits and exam areas</td><td><strong>Read on AWS's own pages</strong> in December 2026. They change, so check before you rely on them</td></tr>
<tr><td>Brackenhall Clinics, its patients, leaflets, bookings, scores and the three models</td><td><strong>Constructed</strong> for teaching. No real clinic or patient, and nothing here is medical advice</td></tr>
<tr><td>The answers in the drills</td><td><strong>Written by hand</strong> to teach one point each. A real model behaves differently, and you meet one in the lab</td></tr>
<tr><td>The scores and costs you calculate</td><td><strong>Really computed</strong> from that data. Every drill comes with tests and a worked answer</td></tr>
<tr><td>The AWS lab</td><td><strong>Tested on a local imitation of AWS,</strong> with made-up model answers. It has not been deployed to a real account yet</td></tr>
<tr><td>Exam coverage</td><td><strong>Main ideas, not everything.</strong> Release pipelines, private networks, hosting your own model and company rules for AI are only named. Also use AWS's exam guide and official practice questions. This is not an AWS product</td></tr></table></section>
<section class="section mm-section"><h2>The knowledge map 🧠</h2><p class="mm-lede">Point at a session to highlight its ideas. Click any box to go there.</p><div class="mm-wrap"><div id="mindmap"></div></div></section>
<footer class="pagefoot"><span>{SLUG} · by Phoebe Fu</span><span>📚 <a href="{base}learn-with-phoebe/">Learn with Phoebe ↗</a></span></footer>
</main>
<script>window.MINDMAP_DATA = {json.dumps(mm)};</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js{V}"></script>
</body>
</html>
'''
(ROOT/"index.html").write_text(html); print("index")
