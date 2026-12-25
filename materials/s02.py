"""Session 2: answer from the leaflets. Search, labels, sources, Knowledge Bases."""
from pagelib import *
f1 = fig("sa", 300, "The question goes to a search over labelled leaflet pages. Pages from another clinic or with old dates are removed first. The best pages go to the model together with the question. The answer comes back with its source. If no page fits, the patient hears: I do not know.",
 "labels first, search second, model last",
 R(30,90,130,66)+R(220,90,150,66,C["soft"])+R(430,90,150,66,C["soft"])+R(640,90,200,66,C["warm"])+R(430,214,150,50,"#FFFFFF",True)
 +A("sa","M164 123 L215 123")+A("sa","M374 123 L425 123")+A("sa","M584 123 L635 123")+A("sa","M505 160 L505 209",True),
 T("saH",46,118,"Question")+T("saS",46,138,"and the clinic")+T("saH",236,118,"Check labels")+T("saS",236,138,"clinic and dates")+T("saH",446,118,"Search")+T("saS",446,138,"best pages first")+T("saH",656,118,"Model")+T("saS",656,138,"answers from these pages")
 +T("saH",446,236,"I do not know")+T("saS",446,254,"and a phone number")+T("saA",518,190,"NOTHING FITS")+T("saA",30,60,"EVERY QUESTION")+T("saS",656,182,"shows the leaflet and its date"))
f2 = fig("sb", 290, "Two moments. Before: leaflets are cut into pages, each piece is turned into numbers and stored with its labels. During a question: the question is turned into numbers too, and the nearest pieces are found.",
 "the top row runs when a leaflet changes, the bottom row runs for each question",
 "".join(R(x,56,150,60,C["soft"] if i else "#FFFFFF") for i,x in enumerate((30,250,470)))+R(690,56,160,60,C["warm"])+"".join(A("sb",f"M{x} 86 L{x+61} 86") for x in (184,404,624))
 +R(30,196,150,60)+R(250,196,150,60,C["soft"])+R(690,196,160,60)+A("sb","M184 226 L245 226")+'<path d="M404 226 L560 226"/>'+A("sb","M560 226 L685 226")+A("sb","M770 120 L770 191"),
 T("sbA",30,40,"WHEN A LEAFLET CHANGES")+T("sbH",46,82,"Leaflet")+T("sbS",46,102,"PDF or web page")+T("sbH",266,82,"Cut into pieces")+T("sbS",266,102,"a few sentences")+T("sbH",486,82,"Turn into numbers")+T("sbS",486,102,"for the meaning")+T("sbH",706,82,"Store")+T("sbS",706,102,"numbers and labels")
 +T("sbA",30,180,"WHEN A PATIENT ASKS")+T("sbH",46,222,"Question")+T("sbS",46,242,"plain text")+T("sbH",266,222,"Turn into numbers")+T("sbS",266,242,"the same way")+T("sbH",706,222,"Nearest pieces")+T("sbS",706,242,"with their source")+T("sbA",440,214,"COMPARE"),17)
META = '''{
  "metadataAttributes": {
    "clinic": "Mill Lane",
    "valid_from": 20260901,
    "valid_to": 20270228
  }
}'''
FILTER = '''client.retrieve(
    knowledgeBaseId=KB,
    retrievalQuery={"text": question},
    retrievalConfiguration={"vectorSearchConfiguration": {
        "numberOfResults": 3,
        "filter": {"andAll": [
            {"in": {"key": "clinic", "value": [clinic, "all"]}},
            {"lessThanOrEquals": {"key": "valid_from", "value": 20270111}},
            {"greaterThanOrEquals": {"key": "valid_to", "value": 20270111}},
        ]},
    }},
)'''
PROMPT = '''Answer only from the leaflets below.
If the answer is not there, say: "I do not know. Reception can help you: 555-0100."
Do not add advice. Use short sentences.'''
desc = "Session 2 of 6. Answer from a clinic's own leaflets: labels for clinic and date, a search, a visible source, and an honest \"I do not know\". Ends with a 25-minute Python drill."
body = intro("Brackenhall has 200 leaflets. Some are old, and some are for one clinic only. In a test, the assistant told a patient not to eat for 6 hours before a blood test. That was in a leaflet from 2024. Today the rule is 8 hours. The nurse who found it asks: \"Where did it get that?\" Nobody can say.",
 "A tested search that never uses an old leaflet or another clinic's, always shows its source, and says so when it does not know.")
body += part(1,"finding the right text before the model answers","Right words, wrong page",5,f'''<p class="lede">A model does not know your leaflets. So you find the right page first, and give it to the model with the question. This is called retrieval-augmented generation, or RAG. The model then only has to read, not to remember.</p>
{f1}
<p><strong>Try it.</strong> Four patients ask a question. Every page that the search finds contains the right words. Switch the checks on, one at a time.</p>
<div class="lp-box" id="search-lab"></div>
{card("live","Three labels for every page",2,tbl(("Label","Question it answers","Without it"),[("Clinic","Is this page for this patient?","Mill Lane patients look for a car park that is not there"),("Valid from, valid to","Is it true today?","Last year's rule wins, because it uses the same words"),("Title and version","Where did this come from?","Nobody can check the answer")])+"<p>The label must come from the person who owns the leaflet. Do not let the model guess a date from the text.</p>"," open")}
{card("live","Remove first, then choose the best",1,"<p>Suppose the three best matches are all old. If you choose three and then check the dates, nothing is left, although the right page was number four. Check the labels first, then take the best.</p>")}''')
body += part(2,"Knowledge Bases on Amazon Bedrock","Let AWS do the search?",5,f'''<p class="lede">Bedrock Knowledge Bases do this work for you. They read your files, cut them into pieces, and search by meaning. So "Where can I leave my car?" can find a page that only says "parking".</p>
{f2}
{card("live","Managed, or your own storage?",2,tbl(("Choice","You get","You give up"),[("Managed knowledge base","AWS runs storage, search and ranking. It searches by words and by meaning","Some control over how it searches"),("Your own storage","You choose it, for example OpenSearch, Aurora or S3 Vectors","You pay for it and look after it"),("Search in your own code","Easy to read and test","Only good for a few pages")])+"<p>AWS recommends the managed one. S3 Vectors is made for low cost, but with a knowledge base it searches by meaning only, not by exact words.</p>")}
{card("live","Labels in a knowledge base",2,"<p>Next to each leaflet in S3 you put a small file with its labels. For <code>opening.pdf</code>, it is called <code>opening.pdf.metadata.json</code>. Dates are numbers here, because the comparison needs numbers.</p><div class='prompt-box good'><span class='label'>★ opening.pdf.metadata.json</span>"+esc(META)+"</div><div class='prompt-box good'><span class='label'>★ Search with the labels</span>"+esc(FILTER)+"</div><p>A leaflet with no end date still needs a <code>valid_to</code>, such as 99991231. Without the label, the filter leaves it out.</p>")}
{card("self","When a leaflet changes",1,"<p>A new file in S3 does nothing until the knowledge base has read it again. This is called a sync, and you have to start it, or schedule it. If you delete a leaflet, sync again too. Then ask one question that only the new leaflet can answer.</p>")}
{card("self","How to cut, and how to rank",1,"<p>"+lk("learn-rag-with-phoebe","Learn RAG")+" goes deeper: how to cut long texts, how to compare two searches, and how to rank the results again.</p>")}''')
body += part(3,"answers with a source","Show it, or say you do not know",5,f'''<p class="lede">A patient cannot see if an answer is right. But they can see "Opening times, valid from 1 September 2026", and open it. The source also helps you: when an answer is wrong, you know which leaflet to look at.</p>
{card("live","Instructions that keep the model on the page",2,"<div class='prompt-box good'><span class='label'>★ System prompt</span>"+esc(PROMPT)+"</div><p>This helps, but it is a request, not a lock. The model can still add something. In session 4 you check the answer after it is written.</p>"," open")}
{card("live","Let your code add the source",1,"<p>Do not ask the model to write the source. It can invent a title that sounds right. Your code knows which page it sent, so your code adds the title and the date.</p>")}
{real("&quot;I do not know&quot; is worth collecting.","Each one is a question that no leaflet answers. Give the list to the clinic once a week. After a month, they know which leaflet to write next.")}
{card("self","Who may read which page?",1,"<p>Labels can also protect. If some pages are only for staff, the filter must use the role from the sign-in, never something the user typed. Otherwise anyone can ask for the staff pages.</p>")}''')
body += drill(2,"Find the page a person would choose","You get 19 leaflet pages and 12 questions. Two leaflets have old versions, and one starts in March. Write the search in plain Python, so that you can see each step. Work without AI the first time.",[
 step("<strong>Look before you code (3 min).</strong> Open <code>starter/session-02/leaflets.json</code>. Find the three pages about opening times. Today is 11 January 2027. Which one is right?","★ One page",'{"id": "opening-2026", "title": "Opening times", "clinic": "all",\n "valid_from": "2026-09-01", "valid_to": "2027-02-28", "text": "Opening times. All four clinics open on ..."}'),
 fails(2),
 step("<strong>Fill in <code>drill.py</code>, one function at a time (17 min).</strong> Start with <code>words</code>. In <code>find</code>, remove the pages that are not allowed before you choose the best ones. One test checks exactly that.","★ The five functions","words(text)                     the words that matter\nallowed(page, clinic, today)    right clinic, right dates\nscore(question, page)           share of the question's words on the page\nfind(question, pages, clinic, today)   allowed first, then the best\nanswer(found)                   the text and its source, or \"I do not know\""),
 step("<strong>Print the report (1 min).</strong> Run <code>python3 drill.py</code>. One question is still wrong. Why?","★ What you should see",report(2)),
 step("<strong>Explain it to the nurse (3 min).</strong> Out loud: where did the 6 hours come from, and why can it not happen again? Then stop the timer.")],
 tip("One good answer.",'"It read a leaflet from 2024. The words matched, and nothing checked the date. Now every page has a clinic and dates, and old pages are removed before the search. Each answer also shows its leaflet, so you can check it yourself. If you change a rule, please give me the new leaflet and the day it starts."')
 +tip("About the car.",'"Where can I leave my car?" and "Free parking behind the clinic" share no words. This is why knowledge bases search by meaning. And notice what happened: the assistant said "I do not know", which is a much better mistake than a wrong page.')
 +answer(2,"def words")
 +card("self","Stretch: a page that is almost right",10,"<p>Ask: &quot;How much does an ultrasound scan cost?&quot; The search finds the page about ultrasound scans, with a good score. But the page says nothing about the price.</p><p>So a good match is not proof that the answer is there. Write down two ways to notice this. One is in the instructions above, and one comes in session 4.</p>"))
body += ending(2,["<strong>Repeat the drill in a week</strong> from a blank <code>drill.py</code>. Aim to beat your time.","<strong>Do it once with an AI assistant.</strong> Check if it removes old pages before or after it takes the best three.","<strong>Choose ten documents at work.</strong> Can you tell who owns each one, and until when it is valid? If not, no search will save you."],
 [(1,"The three best matches are all out of date. The right page is number four. What went wrong?",["The model is too small","The dates were checked after the best three were chosen","The question was too short","The leaflet needs more words"],"Remove the pages that are not allowed first. Then the right page is number one, and it cannot be pushed out by old ones."),
  (3,"A new leaflet is in S3, but the assistant still gives the old answer. What do you check first?",["The size of the model","The temperature","The patient's browser","If the knowledge base has read the files again, and the dates of the old page"],"A knowledge base only knows what it has read in its last sync. And as long as the old page has no end date, it is still allowed."),
  (0,"Who should write the source under an answer?",["Your code, from the page it sent to the model","The model, because it wrote the answer","The patient","Nobody, because it confuses people"],"The model can invent a title. Your code knows exactly which page it used.")],
 [(1,"AWS Generative AI Developer - Professional exam guide, AIP-C01","Tasks 1.4 and 1.5: storage, search and finding text for a model. Data checks (1.3) are only touched here; read 2026-12-25"),(1,"Amazon Bedrock guide: Knowledge Bases","Managed or your own storage, labels, filters, sync; read 2026-12-25"),(1,"Amazon S3 guide: S3 Vectors with Knowledge Bases","Search by meaning only, and its limits; read 2026-12-25"),(0,"Cutting and ranking in depth","See Learn RAG"),(1,"Brackenhall Clinics","Constructed example. The leaflets and questions are invented. Nothing here is medical advice")],
 [("Labels first","Remove other clinics and old dates, then search."),("Clinic, dates, title","Three labels. The owner of the leaflet writes them."),("Meaning or words?","Meaning finds \"car\" on a parking page. Exact words find names and codes."),("Source","Your code adds it, not the model."),("\"I do not know\"","A good answer. Collect them, and write the missing leaflet."),("Sync","A new file changes nothing until it has been read.")],
 "An assistant that can act. So far it only answers. Now a patient writes: \"Can you move my appointment to Thursday?\" You give the model tools, and you decide what it may do without asking.")
shell(2,'Answer <span class="accent">from the leaflets</span>',"A model does not know your clinic. This session shows how to give it the right page, keep it away from old ones, and show the patient where the answer came from.",desc,CHIPS,"Label, search, show",body,scripts=("labs.js",))
