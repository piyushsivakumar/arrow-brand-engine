"""Card-style reel: spec + voice lines -> HyperFrames project (index.html). Brand strings come from config."""
import json, html, os, subprocess
from brand import BRAND, CONFIG_DIR
from motion.sparky import sparky, setface

P_ = BRAND['palette']
NAVY, NAVY2, TEAL, TEAL2, MINT, SKY, SUN, RED = (P_[k] for k in ('navy','navy2','teal','teal2','mint','sky','sun','red'))


def build(C, L, P):
    """C = reel spec (pill, cards, cta...), L = [{who,text,dur}], P = project folder with assets/."""
    EXTRA={int(k):v for k,v in C.get("extra",{}).items()}
    GAP=0.25; S=[]; t=0.3
    for i,l in enumerate(L):
        t+=EXTRA.get(i,0); S.append(round(t,2)); t+=l['dur']+GAP
    ENDCARD=round(S[-1]+L[-1]['dur']+0.4,2); TOTAL=round(ENDCARD+2.4,2)
    # captions
    caps_html,caps_js='',[]
    for i,(l,s) in enumerate(zip(L,S)):
        words=l['text'].split(); tot=sum(len(w)+1 for w in words); chunks,cur=[],[]
        for w in words:
            cur.append(w)
            if len(cur)==3 or w.endswith(('.','?','!',':')): chunks.append(cur); cur=[]
        if cur: chunks.append(cur)
        tt=s;k=0
        for c,ch in enumerate(chunks):
            cd=l['dur']*sum(len(w)+1 for w in ch)/tot; cls='cap spk' if l['who']=='s' else 'cap'; spans='';wt=tt
            for w in ch:
                wd=l['dur']*(len(w)+1)/tot; spans+=f'<span class="w" id="w{i}_{k}">{html.escape(w)}</span> '
                hi='#ffffff' if l['who']=='s' else TEAL2; base=SUN if l['who']=='s' else NAVY
                caps_js.append(f'tl.fromTo("#w{i}_{k}",{{scale:.8,opacity:.35}},{{scale:1.14,opacity:1,color:"{hi}",duration:.07}},{wt:.2f});tl.to("#w{i}_{k}",{{scale:1,color:"{base}",duration:.1}},{wt+wd:.2f});')
                wt+=wd;k+=1
            dur=cd+(0.25 if c==len(chunks)-1 else 0)
            caps_html+=f'<div class="{cls} clip" data-start="{tt:.2f}" data-duration="{dur:.2f}">{spans}</div>\n'; tt+=cd
    ICON=json.load(open(os.path.join(CONFIG_DIR,'icons.json')))
    cards='';js=[]
    cards_list=C['cards']  # index-> card or "sparky"
    sp_lines=[i for i,l in enumerate(L) if l['who']=='s']
    for i,cd in enumerate(cards_list):
        st=S[i]-0.05; en=(S[i+1]-0.05) if i+1<len(L) else ENDCARD
        if cd.get('hold'): en=S[i+cd['hold']]-0.05 if i+cd['hold']<len(L) else ENDCARD
        if cd['type']=='sparky':
            continue
        bg=cd.get('bg','#fff'); fg=cd.get('fg',NAVY)
        icon=ICON.get(cd.get('icon',''),'')
        num=f'<div class="num" style="color:{cd.get("numc",TEAL2)}">{cd["num"]}</div>' if cd.get('num') else ''
        kick=f'<div class="kick" style="background:{cd.get("kickbg",RED)}">{cd["kick"]}</div>' if cd.get('kick') else ''
        sub=f'<div class="sub">{cd["sub"]}</div>' if cd.get('sub') else ''
        cards+=f'<div id="c{i}" class="card clip" data-start="{st:.2f}" data-duration="{en-st:.2f}" style="background:{bg};color:{fg}">{kick}{num}<div class="ic">{icon}</div><div class="hd">{cd["head"]}</div>{sub}</div>\n'
        js.append(f'tl.fromTo("#c{i}",{{scale:.6,opacity:0,rotation:{cd.get("rot",-4)}}},{{scale:1,opacity:1,rotation:0,duration:.35,ease:"back.out(1.8)"}},{st:.2f});')
        if cd.get('shake'): js.append(f'tl.fromTo("#c{i}",{{x:0}},{{x:16,duration:.04,yoyo:true,repeat:7}},{st+0.35:.2f});')
        for j,mk in enumerate(cd.get('marks',[])):
            pass
    # sparky segments
    spk=''
    for n,i in enumerate(sp_lines):
        cd=cards_list[i]; st=S[i]-0.75; en=S[i]+L[i]['dur']+0.6
        spk+=f'<div id="sp{n}" class="spk clip" data-start="{st:.2f}" data-duration="{en-st:.2f}">{sparky(f"s{n}")}</div><div id="st{n}" class="stamp" style="color:{cd.get("stampc",RED)};border-color:{cd.get("stampc",RED)}">{cd["stamp"]}</div>\n'
        js.append(f'tl.set("#flash",{{opacity:.85}},{st:.2f});tl.to("#flash",{{opacity:0,duration:.35}},{st+0.01:.2f});')
        js.append(f'tl.fromTo("#sp{n}",{{y:-1500,rotation:-20}},{{y:0,rotation:0,duration:.5,ease:"bounce.out"}},{st:.2f});')
        js.append(setface(f's{n}',cd.get('face','rage'),S[i]-0.1))
        if cd.get('face','rage')=='rage': js.append(f'tl.to("#s{n}-tint",{{opacity:.4,duration:.2,yoyo:true,repeat:1}},{S[i]:.2f});')
        js.append(f'tl.fromTo("#st{n}",{{scale:3,opacity:0}},{{scale:1,opacity:1,duration:.2,ease:"power4.in"}},{S[i]+0.1:.2f});tl.to("#st{n}",{{opacity:0,duration:.15}},{en-0.15:.2f});')
        js.append(f'tl.fromTo("#sp{n}",{{scale:1}},{{scale:1.12,duration:.12,yoyo:true,repeat:1,transformOrigin:"50% 60%"}},{S[i]:.2f});')
    # sfx
    sfx=[('whoosh',0.05)]
    for i,cd in enumerate(cards_list):
        if cd['type']=='sparky': sfx+= [('ding2',S[i]-0.75),('thud',S[i]-0.3),('stamp',S[i]+0.15)]
        else: sfx.append((cd.get('sfx','pop'),S[i]-0.03))
    sfx.append(('ding2',ENDCARD+0.2))
    audio=''.join(f'<audio id="vo{i}" class="clip" src="assets/l{i}.wav" data-start="{s}" data-duration="{l["dur"]}" data-volume="1"></audio>\n' for i,(l,s) in enumerate(zip(L,S)))
    audio+=''.join(f'<audio id="fx{k}" class="clip" src="assets/{n}.wav" data-start="{t:.2f}" data-duration="0.9" data-volume="0.7"></audio>\n' for k,(n,t) in enumerate(sfx))
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f"aevalsrc='0.5*sin(2*PI*(55+60*exp(-30*mod(t\\,0.5)))*t)*exp(-10*mod(t\\,0.5))+0.08*sin(2*PI*880*t)*exp(-30*mod(t+0.25\\,0.5))':d={ENDCARD:.2f}",f'{P}/assets/bed.wav'],check=True)
    audio+=f'<audio id="bedA" class="clip" src="assets/bed.wav" data-start="0" data-duration="{ENDCARD:.2f}" data-volume="0.3"></audio>\n'
    src=f'<div class="src">{C["source"]}</div>' if C.get('source') else ''
    page=f'''<!doctype html>
<html lang="en" data-resolution="portrait"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face{{font-family:J;src:url(assets/font.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:{SKY};font-family:J,sans-serif;color:{NAVY}}}
#root{{position:relative;width:1080px;height:1920px}}
.clip{{position:absolute;inset:0}}
.bg{{position:absolute;inset:0;background:radial-gradient(circle at 50% 40%,#ffffff 0,{SKY} 55%,#dbe8f5 100%)}}
.bug{{position:absolute;left:70px;top:240px;width:84px;height:84px;right:auto;bottom:auto;z-index:40;border-radius:20px}}
.pill{{position:absolute;left:174px;top:248px;right:auto;bottom:auto;height:auto;background:{NAVY};color:#fff;font-weight:800;font-size:38px;padding:14px 34px;border-radius:60px;letter-spacing:.05em;z-index:40}}
.pill b{{color:{SUN}}}
.card{{left:110px;top:400px;width:860px;height:820px;right:auto;bottom:auto;border-radius:48px;box-shadow:0 30px 60px -24px rgba(11,37,69,.45);text-align:center;padding:50px 50px;z-index:20;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px}}
.card .kick{{color:#fff;font-weight:800;font-size:44px;letter-spacing:.12em;padding:10px 34px;border-radius:20px;transform:rotate(-3deg)}}
.card .num{{font-size:170px;font-weight:800;line-height:.9}}
.card .ic svg{{width:300px;height:260px}}
.card .hd{{font-size:68px;font-weight:800;line-height:1.05}}
.card .sub{{font-size:44px;font-weight:700;line-height:1.2;opacity:.85}}
.spk{{left:270px;top:470px;width:540px;height:560px;right:auto;bottom:auto;z-index:33}}
.stamp{{position:absolute;left:0;width:100%;top:1080px;text-align:center;font-size:92px;font-weight:800;opacity:0;z-index:45;white-space:nowrap}}
.stamp{{border:none}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0;z-index:60}}
.src{{position:absolute;left:0;width:100%;top:1810px;text-align:center;font-size:28px;font-weight:600;color:#6b7789;z-index:40}}
.cap{{top:1330px;left:80px;right:80px;bottom:auto;height:auto;text-align:center;font-weight:800;font-size:70px;line-height:1.16;z-index:50;color:{NAVY};text-shadow:4px 4px 0 #fff,-4px -4px 0 #fff,4px -4px 0 #fff,-4px 4px 0 #fff}}
.cap.spk2{{}}
.cap.spk{{left:80px;width:auto;height:auto;top:1330px;color:{SUN};text-shadow:4px 4px 0 {NAVY},-4px -4px 0 {NAVY},4px -4px 0 {NAVY},-4px 4px 0 {NAVY}}}
.w{{display:inline-block;margin:0 8px}}
.big{{position:absolute;left:0;width:100%;text-align:center;font-weight:800}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div class="clip" data-start="0" data-duration="{ENDCARD}"><div class="bg"></div></div>
{cards}{spk}
<img class="bug clip" src="assets/logo.png" data-start="0" data-duration="{ENDCARD}"/>
<div class="pill clip" data-start="0" data-duration="{ENDCARD}">{C["pill"]}</div>
<div class="clip" data-start="0" data-duration="{ENDCARD}">{src}</div>
<div class="clip" data-start="{ENDCARD}" data-duration="{TOTAL-ENDCARD:.2f}" style="background:linear-gradient(160deg,{TEAL},{NAVY})">
  <img id="logoE" src="assets/logo.png" style="position:absolute;left:410px;top:430px;width:260px;height:260px;border-radius:50px"/>
  <div class="big" style="top:740px;font-size:78px;color:#fff">{BRAND["name"]}</div>
  <div class="big" style="top:845px;font-size:40px;font-weight:600;color:{MINT}">{C["endsub"]}</div>
  <div class="big" style="top:900px;font-size:40px;font-weight:600;color:{MINT}">{BRAND["area_line"]}</div>
  <div class="big" style="top:1000px;font-size:54px;color:{SUN}">{BRAND["website"]}</div>
  <div class="big" id="cta" style="top:1150px;font-size:44px;color:#fff;padding:0 120px;line-height:1.2">{C["cta"]}</div>
  <div id="spE" style="position:absolute;left:420px;top:1290px;width:240px;height:250px">{sparky('e', props=False)}</div>
</div>
<div id="flash" class="clip" data-start="0" data-duration="{ENDCARD}"></div>
{caps_html}
{audio}
</div>
<script>
const tl=gsap.timeline({{paused:true}});tl.set("#flash",{{opacity:0}},0);
'''
    js.append(f'tl.from("#logoE",{{scale:0,rotation:-90,duration:.45,ease:"back.out(1.8)"}},{ENDCARD:.2f});')
    js.append(setface('e','wink',ENDCARD+0.6))
    js.append(f'tl.from("#spE",{{y:400,duration:.45,ease:"back.out(1.6)"}},{ENDCARD+0.3:.2f});')
    js.append(f'tl.from("#cta",{{opacity:0,y:30,duration:.3}},{ENDCARD+0.7:.2f});')
    page+='\n'.join(js)+'\n'+''.join(caps_js)+'''
    window.__timelines=window.__timelines||{};window.__timelines["main"]=tl;tl.seek(0);
    </script></body></html>'''
    open(f'{P}/index.html','w').write(page)
    return TOTAL
