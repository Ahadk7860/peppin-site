#!/usr/bin/env python3
"""
Renders public/privacy.html and public/terms.html from the content below.

ONE layout, two pages. The marketing routes are compiled ~3.3MB bundles that must not be
hand-edited; the legal pages are deliberately NOT bundles — they are plain semantic HTML so the
text stays diffable and reviewable by counsel. Re-run this script after editing the content.

    python3 build-legal.py
"""
import html
import io
import os

EFFECTIVE = "August 29, 2026"
EMAIL = "team@berkeleystrategygroup.org"
ENTITY = "Enterprise Strategy Solutions, LLC"
PHONE = "(510) 890-6637"
PHONE_E164 = "+15108906637"

# ---------------------------------------------------------------- design tokens
# Read off the live bundles so the legal pages match the marketing routes exactly.
CSS = """
*{box-sizing:border-box}
:root{
  --bg:#FAF7F2; --surface:#fff; --ink:#23202B; --muted:#5C5766; --faint:#6B6675;
  --violet:#7A5AF8; --violet-deep:#5B3BE0; --line:rgba(35,32,43,.10);
  --measure:820px;
}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font-family:"Hanken Grotesk",system-ui,-apple-system,sans-serif;
  font-size:17.5px; line-height:1.7; overflow-wrap:break-word;
}
h1,h2,h3,.wordmark{font-family:Sora,system-ui,sans-serif;letter-spacing:-.02em}
a{color:var(--violet-deep)}
a:focus-visible,button:focus-visible{outline:3px solid var(--violet);outline-offset:3px;border-radius:4px}

/* header */
.bar{position:sticky;top:0;z-index:20;background:rgba(250,247,242,.92);
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.bar-in{max-width:1180px;margin:0 auto;padding:16px clamp(20px,5vw,56px);
  display:flex;align-items:center;justify-content:space-between;gap:16px}
.wordmark{font-weight:700;font-size:21px;color:var(--ink);text-decoration:none}
.bar nav{display:flex;gap:22px;font-size:16px}
.bar nav a{color:var(--muted);text-decoration:none}
.bar nav a:hover{color:var(--violet-deep)}

/* layout */
.wrap{max-width:1180px;margin:0 auto;padding:clamp(34px,5vw,64px) clamp(20px,5vw,56px) 0;
  display:grid;grid-template-columns:minmax(0,var(--measure)) 1fr;gap:clamp(24px,4vw,56px);
  align-items:start;justify-content:center}
main{min-width:0}
h1{font-weight:600;font-size:clamp(34px,5vw,50px);line-height:1.06;margin:0 0 12px}
.eff{color:var(--faint);font-size:16px;margin:0 0 8px}
.lede{color:var(--muted);font-size:19px;margin:22px 0 0}
section{margin:0;padding:34px 0 0;border-top:1px solid var(--line);margin-top:34px}
section:first-of-type{border-top:0;margin-top:26px}
h2{font-weight:600;font-size:clamp(23px,2.4vw,28px);line-height:1.2;margin:0 0 14px;scroll-margin-top:96px}
h3{font-weight:600;font-size:18.5px;margin:26px 0 10px}
p{margin:0 0 16px}
ul{margin:0 0 18px;padding-left:22px}
li{margin:0 0 7px}
.ex{background:var(--surface);border:1px solid var(--line);border-left:3px solid var(--violet);
  border-radius:0 14px 14px 0;padding:14px 18px;margin:0 0 18px;color:var(--muted)}
.ex .msg{display:inline-block;background:var(--violet);color:#fff;border-radius:16px 16px 16px 5px;
  padding:6px 13px;margin:4px 0;font-size:16px}
.legal{font-size:16.5px;color:var(--muted)}

/* table of contents */
aside{position:sticky;top:92px;font-size:15.5px;max-width:270px}
aside .t{font-size:12.5px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;
  color:var(--faint);margin-bottom:12px}
aside ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:9px}
aside a{color:var(--muted);text-decoration:none;display:block;line-height:1.4}
aside a:hover{color:var(--violet-deep)}
details.motoc{display:none}

/* footer */
footer{margin-top:64px;border-top:1px solid var(--line);
  padding:36px clamp(20px,5vw,56px) 44px;background:var(--bg)}
.f-in{max-width:1180px;margin:0 auto;display:flex;flex-wrap:wrap;gap:26px;
  align-items:baseline;justify-content:space-between}
.f-links{display:flex;gap:20px;flex-wrap:wrap;font-size:16px}
.f-links a{color:var(--muted);text-decoration:none}
.f-links a:hover{color:var(--violet-deep)}
.f-note{flex:1 1 100%;font-size:13.5px;line-height:1.55;color:var(--faint);margin:0;max-width:56em}
.copy{font-size:15px;color:var(--faint)}

@media (max-width:1040px){
  .wrap{grid-template-columns:minmax(0,1fr);justify-content:stretch}
  aside{display:none}
  details.motoc{display:block;background:var(--surface);border:1px solid var(--line);
    border-radius:14px;padding:12px 16px;margin:24px 0 0;font-size:16px}
  details.motoc summary{cursor:pointer;font-weight:600}
  details.motoc ol{margin:12px 0 4px;padding-left:20px;display:flex;flex-direction:column;gap:8px}
  details.motoc a{color:var(--muted);text-decoration:none}
}
@media (max-width:520px){
  body{font-size:17px}
  .bar nav{display:none}
}
"""

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Peppin</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://peppin.ai/{slug}">
<meta name="robots" content="index, follow">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Peppin">
<meta property="og:url" content="https://peppin.ai/{slug}">
<meta property="og:title" content="{title} | Peppin">
<meta property="og:description" content="{desc}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} | Peppin">
<meta name="twitter:description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@600;700&family=Hanken+Grotesk:wght@400;500;600&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<header class="bar">
  <div class="bar-in">
    <a class="wordmark" href="/">Peppin</a>
    <nav><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="mailto:{email}">Contact</a></nav>
  </div>
</header>

<div class="wrap">
  <main>
    <article>
      <h1>{title}</h1>
      <p class="eff">Effective Date: {effective}</p>
      {lede}
      <details class="motoc"><summary>On this page</summary><ol>{toc}</ol></details>
      {body}
    </article>
  </main>
  <aside aria-label="On this page">
    <div class="t">On this page</div>
    <ol>{toc}</ol>
  </aside>
</div>

<footer>
  <div class="f-in">
    <span class="copy">&copy; 2026 {entity}</span>
    <div class="f-links">
      <a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="mailto:{email}">Contact</a>
    </div>
    <p class="f-note">Peppin is a wellness and tracking tool and does not provide medical diagnosis or replace advice from your healthcare professional.</p>
  </div>
</footer>
<script>
(function(){{
  try{{
    if(window.peppinTrack) window.peppinTrack('{event}', {{route:'/{slug}'}});
  }}catch(e){{}}
}})();
</script>
</body>
</html>
"""


def esc(t):
    return html.escape(t, quote=False)


def render_blocks(blocks):
    out = []
    for kind, val in blocks:
        if kind == "p":
            out.append("<p>%s</p>" % val)
        elif kind == "legal":
            out.append('<p class="legal">%s</p>' % val)
        elif kind == "h3":
            out.append("<h3>%s</h3>" % esc(val))
        elif kind == "ul":
            items = "".join("<li>%s</li>" % i for i in val)
            out.append("<ul>%s</ul>" % items)
        elif kind == "ol":
            items = "".join("<li>%s</li>" % i for i in val)
            out.append("<ol>%s</ol>" % items)
        elif kind == "ex":
            out.append('<div class="ex">%s</div>' % val)
    return "\n      ".join(out)


def build(page):
    secs = []
    for n, (sid, heading, blocks) in enumerate(page["sections"], start=1):
        secs.append(
            '<section id="%s">\n      <h2>%d. %s</h2>\n      %s\n    </section>'
            % (sid, n, esc(heading), render_blocks(blocks))
        )
    toc = "".join(
        '<li><a href="#%s">%s</a></li>' % (sid, esc(label))
        for sid, label in page["toc"]
    )
    lede = "".join('<p class="lede">%s</p>' % p for p in page["lede"])
    return PAGE.format(
        title=esc(page["title"]), desc=esc(page["desc"]), slug=page["slug"],
        effective=EFFECTIVE, email=EMAIL, entity=esc(ENTITY), css=CSS, toc=toc, lede=lede,
        body="\n\n    ".join(secs), event=page["event"],
    )


MAIL = '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL)
TEL = '<a href="tel:%s">%s</a>' % (PHONE_E164, PHONE)

PRIVACY = {
  "title": "Privacy Policy", "slug": "privacy", "event": "privacy_page_view",
  "desc": "Learn how Peppin collects, uses, protects, and handles personal and health-related information.",
  "lede": [
    'Peppin is a product of Enterprise Strategy Solutions, LLC ("Enterprise Strategy Solutions," "Peppin," "we," "us," or "our"). Peppin provides a text-forward health and wellness companion that helps users track information such as nutrition, hydration, physical activity, sleep, weight, symptoms, medications, habits, and other wellness information.',
    "This Privacy Policy explains how we collect, use, disclose, and protect information when you use:",
    '<ul><li>peppin.ai</li><li>Peppin’s mobile or companion applications</li><li>Peppin’s messaging experiences, including text-based or iMessage-compatible experiences</li><li>Peppin integrations with health, fitness, calendar, nutrition, wearable, and other services</li><li>Any other Peppin products or services that link to this Privacy Policy</li></ul>',
    "By using Peppin, you acknowledge the practices described in this Privacy Policy.",
    "For privacy questions, contact: " + MAIL,
  ],
  "toc": [
    ("information-we-collect","Information We Collect"),("information-you-send","Information You Send"),
    ("photos-and-images","Photos and Images"),("voice-information","Voice Information"),
    ("connected-services","Connected Services"),("apple-health","Apple Health"),
    ("how-we-use-information","How We Use Information"),("how-we-share-information","How We Share Information"),
    ("ai-service-providers","AI Service Providers"),("no-sale-of-health-data","We Do Not Sell Health Data"),
    ("data-retention","Data Retention"),("your-choices","Your Choices"),
    ("state-privacy-rights","State Privacy Rights"),("consumer-health-data","Consumer Health Data"),
    ("security","Security"),("not-a-medical-records-system","Not a Medical Records System"),
    ("business-transfers","Business Transfers"),("legal-disclosures","Legal and Safety Disclosures"),
    ("children","Children"),("contact","Contact Us"),
  ],
  "sections": [
    ("information-we-collect","Information We Collect",[
      ("p","The information we collect depends on how you use Peppin."),
      ("h3","A. Account and Contact Information"),
      ("p","We may collect information such as:"),
      ("ul",["name","email address","phone number","account identifier","authentication information","profile preferences","timezone","notification preferences"]),
      ("h3","B. Health and Wellness Information"),
      ("p","Peppin is designed to help you track and understand your health and wellness habits. Depending on the features you use, you may provide information relating to:"),
      ("ul",["food and meals","calories","protein","fiber","carbohydrates","fat","hydration","weight","exercise","workouts","steps","sleep","mood","energy","symptoms","hunger","wellness notes","medications","medication dose","medication schedule","injection dates and sites","other health or wellness information you choose to share"]),
      ("p","Some of this information may be considered sensitive personal information or consumer health data under applicable law."),
    ]),
    ("information-you-send","Information You Send to Peppin",[
      ("p","Peppin may process information you send through conversations with the service. This may include:"),
      ("ul",["text messages","photos","meal photos","voice recordings, where supported","voice transcripts","diary or journal entries","questions","corrections","feedback","other information you voluntarily provide"]),
      ("ex",'For example, if you send <span class="msg">had eggs and toast</span> Peppin may interpret that message and create a structured food record.'),
      ("ex",'If you send <span class="msg">took my shot</span> Peppin may create a medication tracking record based on the information available to the service.'),
    ]),
    ("photos-and-images","Photos and Images",[
      ("p","If you use photo-based features, we may process images you upload in order to provide features such as:"),
      ("ul",["meal recognition","nutrition estimation","food logging","progress tracking","other image-based functionality"]),
      ("p","Peppin may use artificial intelligence systems to interpret images."),
      ("p","Nutrition or other information inferred from images may be approximate."),
    ]),
    ("voice-information","Voice Information",[
      ("p","Where voice features are available, we may process:"),
      ("ul",["audio recordings","speech-to-text transcripts","commands or information contained in your recording"]),
      ("p","For example, you may be able to describe a meal by voice and have Peppin convert that description into a nutrition record."),
      ("p","We may retain the transcript and, where necessary to provide the feature, the original audio according to our retention practices."),
    ]),
    ("connected-services","Information From Connected Services",[
      ("p","You may choose to connect Peppin with third-party services. Depending on the integrations available, these may include services such as:"),
      ("ul",["Apple Health","Android Health Connect","Apple Watch","Oura","WHOOP","Fitbit","Garmin","Strava","Withings","Google Calendar","nutrition databases","smart scales","other health, fitness, wearable, calendar, or wellness services"]),
      ("p","When you connect a service, Peppin may receive information that you authorize the provider to share. Examples may include:"),
      ("ul",["steps","workouts","activity","weight","sleep","heart rate","recovery information","calendar availability","nutrition information"]),
      ("p","The information we receive depends on the permissions you grant. You may be able to disconnect integrations through Peppin or the third-party service."),
    ]),
    ("apple-health","Apple Health Information",[
      ("p","If Peppin accesses information from Apple Health or HealthKit, we use that information only to provide health and wellness functionality requested by you and as permitted by Apple’s requirements."),
      ("p","We do not sell Apple Health or HealthKit data."),
      ("p","We do not use Apple Health or HealthKit data for targeted advertising."),
    ]),
    ("automatically-collected","Automatically Collected Information",[
      ("p","When you use our website or applications, we may automatically collect information such as:"),
      ("ul",["IP address","device type","browser type","operating system","application version","referring page","pages viewed","feature interactions","timestamps","crash information","diagnostic information","approximate location derived from IP address"]),
      ("p","We may use cookies or similar technologies on our website for functionality, analytics, security, and performance."),
    ]),
    ("how-we-use-information","How We Use Information",[
      ("p","We may use information to:"),
      ("h3","Provide Peppin"),("p","Including to:"),
      ("ul",["create and maintain your account","log information you provide","maintain your health and wellness dashboard","calculate nutrition totals","track habits","track medication information","generate summaries","provide reminders","maintain Peppin XP and growth","synchronize connected services"]),
      ("h3","Personalize Peppin"),("p","Peppin may remember information such as:"),
      ("ul",["your usual breakfast","recurring meals","your water bottle size","workout routines","sleep habits","medication schedule","common symptoms","preferences","goals"]),
      ("p","This allows Peppin to reduce repetitive logging and provide more relevant responses."),
      ("h3","Generate Insights"),("p","We may use your information to identify patterns within your own history. For example:"),
      ("ul",["changes in sleep over time","workout consistency","nutrition patterns","recurring symptoms","hydration patterns","changes around medication cycles"]),
      ("p","These insights are informational and should not be treated as medical diagnoses."),
      ("h3","Operate AI Features"),("p","We may process information through artificial intelligence systems to:"),
      ("ul",["understand natural-language messages","recognize foods","interpret images","transcribe speech","classify health events","generate summaries","answer questions","personalize responses"]),
      ("p","AI-generated information may contain errors."),
      ("h3","Communicate With You"),("p","We may use your information to provide:"),
      ("ul",["reminders","service messages","onboarding communications","account notices","support responses","product updates","other communications you request or authorize"]),
      ("p","You can manage applicable communication preferences through available settings."),
      ("h3","Improve Peppin"),("p","We may use information to:"),
      ("ul",["understand feature usage","diagnose technical issues","improve product performance","improve user experience","evaluate feature effectiveness","develop new functionality"]),
      ("p","We may create aggregated, statistical, or de-identified information from the data we hold, using reasonable measures to ensure it can no longer be linked to you, and we may retain and use that information indefinitely and without restriction — including to operate, analyze, evaluate, and improve Peppin, to develop new products and features, and to produce and publish aggregate statistics and research. We will not attempt to re-identify such information except to test the effectiveness of our de-identification."),
      ("h3","Protect Peppin"),("p","We may use information to:"),
      ("ul",["detect fraud","prevent abuse","secure accounts","enforce our Terms","investigate security incidents","comply with legal obligations"]),
    ]),
    ("how-we-share-information","How We Share Information",[
      ("p","We may share personal information with service providers that help us operate Peppin. These may include providers of:"),
      ("ul",["cloud hosting","databases","authentication","artificial intelligence","analytics","messaging","email","customer support","security","error monitoring","payment processing, if applicable"]),
      ("p","These providers process information on our behalf or according to their applicable agreements and privacy obligations."),
    ]),
    ("ai-service-providers","AI Service Providers",[
      ("p","Certain Peppin features may rely on third-party artificial intelligence infrastructure."),
      ("p","Information you submit may be sent to AI service providers when necessary to:"),
      ("ul",["interpret a message","analyze a meal photo","transcribe audio","produce a response","structure health information"]),
      ("p","We seek to limit information shared to what is reasonably necessary to provide the relevant functionality."),
    ]),
    ("third-party-integrations","Third-Party Integrations",[
      ("p","If you connect Peppin to another service, information may flow between Peppin and that provider according to your authorization."),
      ("p","Third-party services have their own privacy policies and terms."),
      ("p","Peppin is not responsible for the privacy practices of third-party services."),
    ]),
    ("business-transfers","Business Transfers",[
      ("p","Peppin may grow, restructure, raise investment, or be acquired."),
      ("p","If Peppin is involved in a merger, acquisition, financing, reorganization, sale of assets, or similar transaction, or in the evaluation or negotiation of one, information we hold may be reviewed by, disclosed to, or transferred to the other party and its advisers as part of that process, and may be among the assets transferred."),
      ("p","Where required by applicable law, we will provide notice of any such transfer and honor the choices you have made about your information."),
    ]),
    ("legal-disclosures","Legal and Safety Disclosures",[
      ("p","We may access, preserve, and disclose information where we believe in good faith that doing so is reasonably necessary to:"),
      ("ul",["comply with applicable law, regulation, subpoena, court order, or other legal or governmental request","enforce our Terms of Service or other applicable agreements","investigate suspected fraud, abuse, security incidents, or technical issues","protect the rights, property, or safety of Peppin, our users, or the public","establish, exercise, or defend legal claims"]),
      ("p","Where we are permitted to do so and it is reasonable in the circumstances, we may notify you of a legal request for your information."),
    ]),
    ("no-sale-of-health-data","We Do Not Sell Your Health Data",[
      ("p","Peppin does not sell your health or wellness information."),
      ("p","We also do not use your health or wellness information to target you with third-party advertising."),
      ("p","If our practices materially change, we will update this Privacy Policy and provide any notice or consent required by law."),
    ]),
    ("advertising","Advertising",[
      ("p","Peppin may use ordinary website analytics or marketing measurement technologies to understand how people discover Peppin."),
      ("p","We do not use sensitive health information you provide to Peppin to build third-party advertising profiles."),
    ]),
    ("data-retention","Data Retention",[
      ("p","We retain information for as long as reasonably necessary to:"),
      ("ul",["provide Peppin","maintain your account","preserve your requested history","comply with legal obligations","resolve disputes","maintain security","enforce agreements"]),
      ("p","Different types of information may have different retention periods."),
      ("p","If you delete information or your account, copies may persist in backups, logs, caches, and archival systems for a period, and we may retain information where we have a continuing legitimate or legal basis to do so — including to comply with legal obligations, resolve disputes, prevent fraud or abuse, enforce our agreements, or establish, exercise, or defend legal claims. We are under no obligation to store, retain, or return your information beyond the periods described in this Privacy Policy or required by law."),
    ]),
    ("your-choices","Your Choices",[
      ("p","Depending on the functionality available, you may be able to:"),
      ("ul",["edit logged information","delete logged information","disconnect integrations","change notification preferences","remove uploaded images","update account information","request deletion of your account","request access to certain personal information"]),
      ("p","To make a privacy request, contact: " + MAIL),
      ("p","We may need to verify your identity before completing certain requests."),
    ]),
    ("state-privacy-rights","State Privacy Rights",[
      ("p","Depending on where you live, applicable privacy laws may give you rights such as:"),
      ("ul",["requesting access to personal information","requesting deletion","requesting correction","obtaining a copy of certain information","learning about categories of information collected","learning about categories of recipients","opting out of certain forms of sale or sharing","limiting certain uses of sensitive personal information","appealing certain privacy decisions"]),
      ("p","Peppin will honor applicable rights as required by law."),
      ("p","To submit a request: " + MAIL),
    ]),
    ("consumer-health-data","Consumer Health Data",[
      ("p","Certain U.S. states provide additional protections for consumer health data."),
      ("p","Where applicable, we will process consumer health data according to applicable legal requirements."),
      ("p","We collect and use consumer health data primarily to:"),
      ("ul",["provide Peppin’s requested features","maintain user-entered health history","personalize the service","synchronize authorized integrations","provide reminders and summaries","operate health and wellness functionality"]),
      ("p","We do not sell consumer health data."),
    ]),
    ("security","Security",[
      ("p","We use reasonable administrative, technical, and organizational safeguards designed to protect personal information."),
      ("p","However, no electronic system is completely secure."),
      ("p","We cannot guarantee that unauthorized third parties will never be able to defeat our safeguards."),
      ("p","Users should avoid sending information to Peppin that they do not want processed by the service."),
    ]),
    ("not-a-medical-records-system","Peppin Is Not a Medical Records System",[
      ("p","Peppin is a consumer wellness and tracking product."),
      ("p","Unless expressly stated otherwise, Peppin is not:"),
      ("ul",["a healthcare provider","an insurer","a pharmacy","an emergency service","an electronic health record"]),
      ("p","Providing health information to Peppin does not create a doctor-patient relationship."),
      ("p","Peppin should not be used as your only repository for critical medical information."),
      # HIPAA no longer carries its own numbered heading. The substance is kept verbatim because it
      # is protective — it stops a user assuming HIPAA rights that do not attach to a consumer
      # wellness product — but it reads as a note here rather than as a headline topic.
      ("p",'<span id="hipaa"></span>Because Peppin is a consumer product rather than a healthcare provider, health plan, or healthcare clearinghouse, Peppin should not be assumed to be subject to the Health Insurance Portability and Accountability Act (“HIPAA”) merely because the service processes health-related information. If Peppin enters into arrangements under which HIPAA applies, we will handle relevant protected health information according to applicable contractual and legal obligations.'),
    ]),
    ("children","Children",[
      ("p","Peppin is intended for individuals who are 18 years of age or older."),
      ("p","We do not knowingly collect personal information from children under 18."),
      ("p","If you believe a minor has provided information to Peppin, contact: " + MAIL),
    ]),
    ("international-users","International Users",[
      ("p","Peppin may process information in the United States and other countries where our service providers operate."),
      ("p","Those jurisdictions may have data protection laws different from those in your jurisdiction."),
      ("p","Where required, we will use appropriate safeguards for international transfers."),
    ]),
    ("changes","Changes to This Privacy Policy",[
      ("p","We may update this Privacy Policy periodically."),
      ("p","If we make material changes, we may provide notice through:"),
      ("ul",["the Peppin service","our website","email","another appropriate method"]),
      ("p","The date at the top indicates when this Privacy Policy was last updated."),
    ]),
    ("contact","Contact Us",[
      ("p","Questions or requests regarding this Privacy Policy can be sent to:"),
      ("p",ENTITY + "<br>Peppin<br>Phone: " + TEL + "<br>Email: " + MAIL + '<br>Website: <a href="/">peppin.ai</a>'),
    ]),
  ],
}

TERMS = {
  "title": "Terms of Service", "slug": "terms", "event": "terms_page_view",
  "desc": "Read the terms governing your use of Peppin’s health and wellness companion services.",
  "lede": [
    'Peppin is a product of Enterprise Strategy Solutions, LLC ("Enterprise Strategy Solutions," "Peppin," "we," "us," or "our").',
    'These Terms of Service ("Terms") govern your use of Peppin, including:',
    '<ul><li>peppin.ai</li><li>Peppin mobile or companion applications</li><li>Peppin messaging experiences</li><li>Peppin AI features</li><li>Peppin health and wellness tracking</li><li>connected integrations</li><li>related products and services that link to these Terms</li></ul>',
    "By accessing or using Peppin, you agree to these Terms. If you do not agree, do not use Peppin.",
    "Questions may be sent to: " + MAIL,
  ],
  "toc": [
    ("what-peppin-is","What Peppin Is"),("eligibility","Eligibility"),
    ("not-medical-care","Not Medical Care"),("emergencies","Emergencies"),
    ("medication-information","Medication Information"),("ai-generated-information","AI-Generated Information"),
    ("nutrition-estimates","Nutrition Estimates"),("fitness-and-recovery","Fitness and Recovery"),
    ("connected-devices","Connected Devices"),("messaging-features","Messaging Features"),
    ("your-content","Your Content"),("acceptable-use","Acceptable Use"),
    ("intellectual-property","Intellectual Property"),("xp-and-virtual-items","XP and Virtual Items"),
    ("paid-services","Paid Services"),("disclaimers","Disclaimers"),
    ("limitation-of-liability","Limitation of Liability"),
    ("dispute-resolution","Arbitration and Class Waiver"),("time-limit","Time Limit for Claims"),
    ("governing-law","Governing Law"),("contact","Contact"),
  ],
  "sections": [
    ("what-peppin-is","What Peppin Is",[
      ("p","Peppin is a consumer health and wellness companion designed to make everyday tracking easier through natural conversation and connected data."),
      ("p","Depending on available features, Peppin may help users:"),
      ("ul",["track food and nutrition","track protein, fiber, calories, and macros","track hydration","track workouts and steps","track sleep","track weight","track symptoms","track mood and energy","track medications","track medication schedules","receive reminders","understand personal patterns","generate summaries","connect health and fitness services","earn XP","grow and interact with the Peppin penguin companion"]),
      ("p","Features may change over time."),
    ]),
    ("eligibility","Eligibility",[
      ("p","You must be at least 18 years old to use Peppin."),
      ("p","By using Peppin, you represent that:"),
      ("ul",["you are at least 18","you have the legal capacity to accept these Terms","information you provide is not knowingly false or misleading"]),
    ]),
    ("not-medical-care","Peppin Is Not Medical Care",[
      ("p","Peppin is designed for wellness, organization, education, and tracking."),
      ("p","Peppin is not:"),
      ("ul",["a doctor","a medical provider","a pharmacist","an emergency service","a substitute for professional medical care"]),
      ("p","Peppin does not create a doctor-patient relationship."),
      ("p","Information provided by Peppin is not intended to constitute:"),
      ("ul",["diagnosis","treatment","medical advice","prescribing","medication changes","emergency guidance"]),
      ("p","Always consult an appropriately qualified healthcare professional regarding medical questions, symptoms, diagnoses, treatment decisions, or medication changes."),
    ]),
    ("emergencies","Emergencies",[
      ("p","Do not use Peppin for emergencies."),
      ("p","If you believe you are experiencing a medical emergency, contact emergency services or seek immediate professional medical attention."),
      ("p","Do not wait for Peppin to respond."),
    ]),
    ("medication-information","Medication Information",[
      ("p","Peppin may help you record information such as:"),
      ("ul",["medication name","dose","shot date","injection site","medication schedule","supply"]),
      ("p","Peppin does not independently determine which medication or dose you should take."),
      ("p","You are responsible for verifying medication information against instructions provided by your healthcare professional and medication labeling."),
      ("p","Never change medication timing or dose solely because of information generated by Peppin."),
    ]),
    ("ai-generated-information","AI-Generated Information",[
      ("p","Peppin uses artificial intelligence."),
      ("p","Artificial intelligence may:"),
      ("ul",["misunderstand your message","misidentify food","estimate portions incorrectly","misunderstand dates or quantities","provide incomplete information","make factual mistakes","fail to recognize important context"]),
      ("p","You should review important information before relying on it."),
      ("p","AI output should not be treated as guaranteed accurate."),
    ]),
    ("nutrition-estimates","Nutrition Estimates",[
      ("p","Nutrition values may be generated from:"),
      ("ul",["your descriptions","photographs","food databases","restaurant information","serving estimates","artificial intelligence"]),
      ("p","Nutrition information may be approximate."),
      ("p","For example, Peppin may estimate:"),
      ("ul",["calories","protein","carbohydrates","fat","fiber","serving sizes"]),
      ("p","Actual nutritional content can differ materially based on:"),
      ("ul",["serving size","preparation","ingredients","restaurant recipes","cooking methods"]),
      ("p","Peppin should not be used where exact nutritional measurement is medically necessary."),
    ]),
    ("fitness-and-recovery","Fitness and Recovery Information",[
      ("p","Peppin may provide:"),
      ("ul",["workout plans","workout reminders","activity summaries","step goals","sleep summaries","general recovery suggestions"]),
      ("p","Fitness activities involve risks."),
      ("p","You are responsible for selecting activities appropriate for your own abilities and circumstances."),
      ("p","Peppin cannot evaluate your physical condition remotely."),
      ("p","Stop an activity and seek appropriate professional guidance if you experience concerning symptoms or pain."),
      ("p","Recovery suggestions such as “lighter day” or “well recovered” are general wellness interpretations and are not medical assessments."),
    ]),
    ("connected-devices","Connected Devices and Integrations",[
      ("p","Peppin may connect with third-party products or services such as:"),
      ("ul",["Apple Health","Health Connect","wearables","smart scales","fitness services","calendars","nutrition databases"]),
      ("p","Third-party information may be:"),
      ("ul",["delayed","incomplete","inaccurate","unavailable","duplicated","changed by the provider"]),
      ("p","Peppin is not responsible for the availability or accuracy of third-party services."),
      ("p","You are responsible for reviewing permissions granted to third-party integrations."),
    ]),
    ("messaging-features","Messaging Features",[
      ("p","Peppin may provide functionality through messaging platforms."),
      ("p","Messages may include:"),
      ("ul",["logging confirmations","reminders","summaries","check-ins","educational information","product communications"]),
      ("p","You are responsible for any messaging, carrier, or data charges imposed by your service provider."),
      ("p","Messaging delivery is not guaranteed."),
      ("p","Do not rely on Peppin messaging for emergency or time-critical medical communication."),
    ]),
    ("accounts","Accounts",[
      ("p","Certain features may require an account."),
      ("p","You are responsible for:"),
      ("ul",["maintaining accurate account information","protecting your login credentials","maintaining control of devices used to access Peppin","notifying us of suspected unauthorized access"]),
      ("p","You may not impersonate another person or access another user’s account without authorization."),
    ]),
    ("your-content","Your Content",[
      ("p","You may provide Peppin with content such as:"),
      ("ul",["messages","photos","audio","journal entries","health information","feedback","preferences"]),
      ("p","You retain ownership of content you submit."),
      ("p","You grant Peppin a limited, worldwide license to host, process, reproduce, modify, transmit, and otherwise use your content only as reasonably necessary to:"),
      ("ul",["operate the service","provide requested functionality","secure the service","improve the service as permitted by our Privacy Policy","comply with law"]),
      ("p","This license ends when the content is deleted except where continued retention is technically or legally required."),
    ]),
    ("acceptable-use","Acceptable Use",[
      ("p","You may not use Peppin to:"),
      ("ul",["violate applicable law","access another person’s account without permission","interfere with service operation","circumvent security protections","introduce malicious software","scrape the service at unreasonable scale","reverse engineer protected portions of the service except where law expressly permits","use automated systems in a way that materially disrupts Peppin","abuse or exploit Peppin’s infrastructure","use Peppin for fraudulent activity","falsely represent Peppin output as professional medical advice"]),
    ]),
    ("intellectual-property","Peppin Intellectual Property",[
      ("p","Peppin and its associated intellectual property are owned by us or our licensors."),
      ("p","This includes, where applicable:"),
      ("ul",["software","website design","brand elements","logos","Peppin penguin character","illustrations","animations","copy","interfaces","product features"]),
      ("p","These Terms do not transfer ownership of Peppin intellectual property to you."),
      ("p","Subject to these Terms, we grant you a limited, personal, non-exclusive, non-transferable, revocable right to use Peppin for its intended purpose."),
    ]),
    ("xp-and-virtual-items","Peppin XP and Virtual Items",[
      ("p","Peppin may provide:"),
      ("ul",["XP","points","coins","food","growth stages","clothing","accessories","virtual rewards","other virtual items"]),
      ("p","Unless expressly stated otherwise:"),
      ("ul",["virtual items have no real-world monetary value","virtual items cannot be redeemed for cash","virtual items are not cryptocurrency","virtual items are not property","virtual items may be changed, removed, rebalanced, or discontinued"]),
      ("p","Peppin may modify XP requirements or reward systems as the product evolves."),
    ]),
    ("paid-services","Paid Services",[
      ("p","Peppin may offer paid features or subscriptions in the future."),
      ("p","If you purchase a paid service, additional pricing, billing, renewal, cancellation, and refund terms presented at purchase will apply."),
      ("p","Where subscriptions automatically renew, we will provide disclosures required by applicable law."),
      ("p","Except where a refund is required by applicable law or expressly offered at the point of purchase, payments are non-refundable and there are no refunds or credits for partially used periods, unused features, or periods during which the service remained available to you but was not used. We may change our prices prospectively; where required, we will give notice before a price change takes effect."),
    ]),
    ("third-party-services","Third-Party Services",[
      ("p","Peppin may contain links to or integrations with third-party services."),
      ("p","We do not control third-party services and are not responsible for:"),
      ("ul",["their availability","their content","their security","their privacy practices","their terms","transactions you conduct through them"]),
      ("p","Your use of a third-party service may be governed by separate terms."),
    ]),
    ("feedback","Feedback",[
      ("p","If you submit suggestions, ideas, or feedback about Peppin, you grant us permission to use that feedback without restriction or compensation to you."),
      ("p","This does not give us ownership of unrelated personal content you submit to Peppin."),
    ]),
    ("service-changes","Service Changes",[
      ("p","Peppin is an evolving product."),
      ("p","We may:"),
      ("ul",["add features","remove features","change functionality","modify integrations","alter Peppin XP systems","discontinue features","temporarily suspend the service","change availability"]),
      ("p","We are not obligated to continue providing every feature indefinitely."),
    ]),
    ("suspension-and-termination","Suspension and Termination",[
      ("p","We may suspend or terminate access to Peppin if reasonably necessary because of:"),
      ("ul",["violation of these Terms","fraud","abuse","security risks","legal requirements","technical threats","misuse of the service"]),
      ("p","You may stop using Peppin at any time."),
      ("p","Where account deletion functionality is available, you may request deletion through Peppin or contact: " + MAIL),
    ]),
    ("disclaimers","Disclaimers",[
      ("p","TO THE MAXIMUM EXTENT PERMITTED BY LAW, PEPPIN IS PROVIDED “AS IS” AND “AS AVAILABLE.”"),
      ("p","WE DISCLAIM WARRANTIES INCLUDING IMPLIED WARRANTIES OF:"),
      ("ul",["MERCHANTABILITY","FITNESS FOR A PARTICULAR PURPOSE","NON-INFRINGEMENT","ACCURACY","RELIABILITY","AVAILABILITY"]),
      ("p","We do not guarantee that:"),
      ("ul",["Peppin will always be available","Peppin will be error-free","every health record will be accurate","AI responses will be correct","reminders will always be delivered","integrations will always synchronize","use of Peppin will produce a particular health outcome"]),
      ("p","Some jurisdictions do not allow certain warranty disclaimers, so some of these provisions may not apply to you."),
    ]),
    ("limitation-of-liability","Limitation of Liability",[
      ("p","TO THE MAXIMUM EXTENT PERMITTED BY LAW, PEPPIN AND ITS AFFILIATES, OFFICERS, EMPLOYEES, CONTRACTORS, AGENTS, AND LICENSORS WILL NOT BE LIABLE FOR INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, EXEMPLARY, OR PUNITIVE DAMAGES ARISING FROM OR RELATED TO YOUR USE OF PEPPIN."),
      ("p","THIS MAY INCLUDE:"),
      ("ul",["LOST PROFITS","LOST DATA","LOST BUSINESS","PERSONAL INJURY ARISING FROM RELIANCE ON NON-MEDICAL INFORMATION","DAMAGES RESULTING FROM THIRD-PARTY INTEGRATIONS"]),
      ("p","TO THE MAXIMUM EXTENT PERMITTED BY LAW, OUR TOTAL LIABILITY ARISING OUT OF OR RELATING TO PEPPIN WILL NOT EXCEED THE GREATER OF:"),
      ("ol",["THE AMOUNT YOU PAID US FOR PEPPIN DURING THE 12 MONTHS BEFORE THE EVENT GIVING RISE TO THE CLAIM; OR","US$100"]),
      ("p","Some jurisdictions do not permit certain liability limitations, so these limits may not fully apply to you."),
    ]),
    ("indemnification","Indemnification",[
      ("p","To the extent permitted by law, you agree to indemnify and hold harmless Peppin and its affiliates, officers, employees, contractors, and agents from claims arising from:"),
      ("ul",["your unlawful use of Peppin","your material violation of these Terms","content you submit that violates the rights of another person"]),
      ("p","This includes reasonable attorneys’ fees, costs, and expenses. We may assume the exclusive defense and control of any matter otherwise subject to indemnification by you, in which case you agree to cooperate with our defense of that claim. You will not settle any such matter in a way that imposes any obligation or admission on us without our prior written consent."),
      ("p","This section does not require indemnification where prohibited by applicable law."),
    ]),
    ("dispute-resolution","Dispute Resolution, Arbitration, and Class Action Waiver",[
      ("p","<strong>PLEASE READ THIS SECTION CAREFULLY. IT AFFECTS YOUR LEGAL RIGHTS, INCLUDING YOUR RIGHT TO FILE A LAWSUIT IN COURT AND TO HAVE A JURY HEAR YOUR CLAIMS. IT CONTAINS AN OPT-OUT YOU MAY EXERCISE WITHIN 30 DAYS.</strong>"),
      ("h3","Informal resolution first"),
      ("p","Most concerns can be resolved quickly. Before starting a formal proceeding, you agree to contact us at " + MAIL + " with a short written description of the dispute and the relief you seek, and to allow 60 days for us to resolve it informally. This step is a condition precedent to commencing arbitration."),
      ("h3","Agreement to arbitrate"),
      ("p","If the dispute is not resolved informally, you and Peppin agree that any dispute, claim, or controversy arising out of or relating to Peppin, these Terms, or their breach, termination, enforcement, interpretation, or validity will be resolved by binding individual arbitration administered by a recognized arbitration provider under its consumer arbitration rules, rather than in court, except as set out below."),
      ("p","The arbitrator has exclusive authority to resolve any dispute about the interpretation, applicability, enforceability, or formation of this section, except that a court decides whether the class action waiver below is enforceable."),
      ("h3","Class action waiver"),
      ("p","<strong>YOU AND PEPPIN AGREE THAT EACH MAY BRING CLAIMS AGAINST THE OTHER ONLY IN AN INDIVIDUAL CAPACITY, AND NOT AS A PLAINTIFF OR CLASS MEMBER IN ANY PURPORTED CLASS, COLLECTIVE, CONSOLIDATED, OR REPRESENTATIVE PROCEEDING.</strong> The arbitrator may not consolidate more than one person’s claims and may not preside over any form of representative or class proceeding. If this paragraph is found unenforceable as to a particular claim or request for relief, that claim or request will be severed and heard in court, and the remainder will proceed in arbitration."),
      ("h3","Exceptions"),
      ("p","Either party may bring an individual claim in small claims court if it qualifies, and either party may seek injunctive or other equitable relief in court to protect intellectual property or to address unauthorized access to or misuse of the service. Nothing here prevents you from reporting a matter to a government agency."),
      ("h3","Your right to opt out"),
      ("p","You may opt out of this Dispute Resolution section by emailing " + MAIL + " with your name, the email or phone number associated with your use of Peppin, and a clear statement that you are opting out of arbitration, within 30 days of first accepting these Terms. Opting out does not affect any other part of these Terms, and we will not treat it as a reason to restrict your access to Peppin."),
    ]),
    ("time-limit","Time Limit for Claims",[
      ("p","To the extent permitted by applicable law, any claim arising out of or relating to Peppin or these Terms must be filed within one (1) year after the claim arose. Otherwise, that claim is permanently barred."),
      ("p","Some jurisdictions do not permit contractual limitation periods, so this may not apply to you."),
    ]),
    ("availability-and-beta",u"Availability, Beta, and No Service Level",[
      ("p","Peppin may be offered on a limited, early access, beta, or trial basis, and parts of the service may be identified as experimental."),
      ("p","We do not commit to any particular uptime, response time, delivery time, or service level unless we have agreed to one with you in a separate written agreement. Reminders, messages, summaries, and integrations may be delayed, duplicated, or missed."),
      ("p","We may impose or change reasonable usage limits, including limits on message volume, storage, photo uploads, or integration frequency."),
    ]),
    ("force-majeure","Events Outside Our Control",[
      ("p","We are not liable for any failure or delay in performance caused by circumstances beyond our reasonable control, including acts of God, natural disasters, epidemics, war, terrorism, civil unrest, labor conditions, governmental action, internet or network failures, power outages, carrier or messaging platform outages, or the failure, suspension, or modification of any third-party service or provider on which Peppin depends."),
    ]),
    ("assignment","Assignment",[
      ("p","You may not assign or transfer these Terms, or any rights or obligations under them, without our prior written consent, and any attempted assignment without that consent is void."),
      ("p","We may assign or transfer these Terms, in whole or in part, without restriction and without notice, including to an affiliate or in connection with a merger, acquisition, financing, reorganization, or sale of assets."),
    ]),
    ("governing-law","Governing Law",[
      ("p","These Terms are governed by the laws of the State of California, without regard to conflict-of-law principles, except where applicable law requires otherwise."),
      ("p",'Subject to the <a href="#dispute-resolution">Dispute Resolution</a> section above, any dispute that is not otherwise resolved must be brought exclusively in the state or federal courts located in California, and you and Peppin each consent to personal jurisdiction and venue there and waive any objection based on inconvenient forum, unless applicable consumer law provides otherwise.'),
      ("p","TO THE EXTENT PERMITTED BY LAW, AND EXCEPT WHERE A CLAIM PROCEEDS IN ARBITRATION, YOU AND PEPPIN EACH WAIVE ANY RIGHT TO A TRIAL BY JURY."),
    ]),
    ("changes","Changes to These Terms",[
      ("p","We may update these Terms from time to time."),
      ("p","If changes are material, we may provide notice through:"),
      ("ul",["the Peppin service","our website","email","another reasonable method"]),
      ("p","Your continued use of Peppin after updated Terms take effect constitutes acceptance where permitted by law."),
    ]),
    ("survival","Survival",[("p","Provisions that by their nature should survive termination will survive, including Your Content, Acceptable Use, Peppin Intellectual Property, Feedback, Disclaimers, Limitation of Liability, Indemnification, Dispute Resolution, Time Limit for Claims, Governing Law, and this section.")]),
    ("severability","Severability",[("p","If any provision of these Terms is found unenforceable, that provision will be limited or severed to the minimum extent necessary and the remaining provisions remain in full force and effect.")]),
    ("no-waiver","No Waiver",[("p","Our failure to enforce a provision of these Terms does not waive our right to enforce it later.")]),
    ("entire-agreement","Entire Agreement",[("p",'These Terms, together with the <a href="/privacy">Privacy Policy</a> and any additional terms presented for specific features, constitute the agreement governing your use of Peppin.')]),
    ("contact","Contact",[
      ("p","Questions about these Terms may be sent to:"),
      ("p",ENTITY + "<br>Peppin<br>Phone: " + TEL + "<br>Email: " + MAIL + '<br>Website: <a href="/">peppin.ai</a>'),
    ]),
  ],
}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for page in (PRIVACY, TERMS):
        path = os.path.join(here, "public", "%s.html" % page["slug"])
        io.open(path, "w", encoding="utf-8").write(build(page))
        print("wrote public/%s.html  (%d sections)" % (page["slug"], len(page["sections"])))
