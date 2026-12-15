"""Pixel-square GitHub profile card renderer.

Uses SVG rectangles, text and simple SMIL opacity reveals only. No JavaScript,
external fonts, filters, or remotely hosted images.
"""
from __future__ import annotations

from datetime import date, timedelta
from html import escape
from pathlib import Path
from typing import Any

PALETTES = {
    "dark": {
        "bg":"#080C15","panel":"#101827","panel2":"#152238","grid":"#24344D",
        "text":"#EEF4FF","muted":"#91A2BE","cyan":"#37D8F2","violet":"#A78BFA",
        "mint":"#5BE3BD","blue":"#5A9BFF","amber":"#F4C66A","red":"#FB7185",
        "cell0":"#172338","cell1":"#17445A","cell2":"#167B91","cell3":"#27B7C9",
        "cell4":"#A4F2ED","border":"#263750","terminal":"#07111D"
    },
    "light": {
        "bg":"#F5F7FB","panel":"#FFFFFF","panel2":"#EDF2F8","grid":"#DCE4EF",
        "text":"#142238","muted":"#65758F","cyan":"#087F98","violet":"#7654C8",
        "mint":"#12866B","blue":"#306FC2","amber":"#A56A10","red":"#C64B62",
        "cell0":"#E8EDF4","cell1":"#C7E4EB","cell2":"#87CBD4","cell3":"#329DAF",
        "cell4":"#116779","border":"#D8E0EB","terminal":"#F0F4F9"
    }
}
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
GLYPHS = {
"A":["01110","10001","10001","11111","10001","10001","10001"],
"M":["10001","11011","10101","10101","10001","10001","10001"],
"I":["11111","00100","00100","00100","00100","00100","11111"],
"R":["11110","10001","10001","11110","10100","10010","10001"],
"N":["10001","11001","10101","10011","10001","10001","10001"],
"Z":["11111","00001","00010","00100","01000","10000","11111"],
"E":["11111","10000","10000","11110","10000","10000","11111"],
"H":["10001","10001","10001","11111","10001","10001","10001"],
"D":["11110","10001","10001","10001","10001","10001","11110"],
"O":["01110","10001","10001","10001","10001","10001","01110"],
"T":["11111","00100","00100","00100","00100","00100","00100"],
"C":["01111","10000","10000","10000","10000","10000","01111"],
"G":["01111","10000","10000","10111","10001","10001","01110"],
"S":["01111","10000","10000","01110","00001","00001","11110"],
"U":["10001","10001","10001","10001","10001","10001","01110"],
"L":["10000","10000","10000","10000","10000","10000","11111"],
"B":["11110","10001","10001","11110","10001","10001","11110"],
"F":["11111","10000","10000","11110","10000","10000","10000"],
"P":["11110","10001","10001","11110","10000","10000","10000"],
"V":["10001","10001","10001","10001","01010","01010","00100"],
"Y":["10001","10001","01010","00100","00100","00100","00100"],
"W":["10001","10001","10001","10101","10101","10101","01010"],
"K":["10001","10010","10100","11000","10100","10010","10001"],
"X":["10001","10001","01010","00100","01010","10001","10001"],
"0":["01110","10001","10011","10101","11001","10001","01110"],
"1":["00100","01100","00100","00100","00100","00100","01110"],
"2":["01110","10001","00001","00010","00100","01000","11111"],
"3":["11110","00001","00001","01110","00001","00001","11110"]
}

def text(x: float, y: float, value: Any, size: float, color: str, *,
         weight: int = 400, anchor: str = "start", letter: float = 0) -> str:
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" letter-spacing="{letter}" text-anchor="{anchor}" '
            f'fill="{color}">{escape(str(value))}</text>')

def rect(x: float, y: float, w: float, h: float, fill: str, *, rx: float = 0,
         stroke: str | None = None, delay: float | None = None, opacity: float = 1) -> str:
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" opacity="{opacity}"'
    if stroke: s += f' stroke="{stroke}" stroke-width="1"'
    if delay is None: return s + '/>'
    return (s + f'><animate attributeName="opacity" values="0.08;1" '
            f'begin="{delay:.3f}s" dur="0.42s" fill="freeze"/></rect>')

def base(theme: str, width: int, height: int, title: str):
    p = PALETTES[theme]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">',
           f'<title>{escape(title)}</title>',
           rect(0,0,width,height,p["bg"],rx=18),
           rect(1,1,width-2,height-2,"none",rx=17,stroke=p["border"])]
    for x in range(28,width-15,24): out.append(rect(x,18,1,height-36,p["grid"],opacity=.24))
    for y in range(30,height-15,24): out.append(rect(18,y,width-36,1,p["grid"],opacity=.24))
    return out,p

def finish(parts): return "".join(parts) + "</svg>"

def label(x,y,s,p):
    return rect(x,y-9,8,8,p["cyan"],rx=1) + text(x+18,y,s,11,p["muted"],weight=700,letter=2)

def pixel_text(x,y,word,cell,color,offset=0):
    out=[]; cursor=x; n=0
    for ch in word.upper():
        if ch==" ": cursor += cell*4; continue
        glyph=GLYPHS.get(ch)
        if not glyph: cursor += cell*6; continue
        for ry,row in enumerate(glyph):
            for rx,bit in enumerate(row):
                if bit=="1":
                    out.append(rect(cursor+rx*cell,y+ry*cell,cell-1.2,cell-1.2,color,rx=.8,
                                    delay=.03+(offset+n)*.004))
                    n+=1
        cursor += cell*6
    return "".join(out)

def render_header(cfg,theme):
    p=PALETTES[theme]; out,_=base(theme,1100,340,"Amir Mahdi Nazemi — pixel-grid profile")
    out += [label(36,42,"PERSONAL NODE  /  AION TECHNOLOGIES",p),
            rect(34,66,255,238,p["panel"],rx=12,stroke=p["border"]),
            rect(52,84,219,202,p["panel2"],rx=8)]
    pattern=["000001111100000","000111111111000","001110000011100","011100000001110",
             "111000000000111","111111111111111","110000000000011","110000000000011",
             "110000000000011","110000000000011","110000000000011","110000000000011",
             "110000000000011","110000000000011","000000000000000"]
    n=0
    for ry,row in enumerate(pattern):
        for rx,bit in enumerate(row):
            if bit=="1":
                out.append(rect(85+rx*10,104+ry*10,8,8,p["cyan"] if rx<7 else p["violet"],
                                rx=1,delay=.04+n*.0025)); n+=1
    out += [text(161,270,"AION",13,p["text"],weight=700,anchor="middle",letter=4),
            text(161,287,"TECHNOLOGIES",7.5,p["muted"],anchor="middle",letter=2.1),
            text(340,83,"IDENTITY / 001",11,p["muted"],weight=700,letter=2.2),
            pixel_text(338,108,"AMIR MAHDI",5.4,p["cyan"]),
            pixel_text(338,158,"NAZEMI",5.4,p["violet"],200),
            text(340,218,"COMPUTER ENGINEERING  ·  SOFTWARE BUILDER",13,p["text"],weight=700),
            text(340,247,"Building thoughtful tools, local-first products and reliable systems.",13,p["muted"]),
            text(340,279,"AION TECHNOLOGIES  /  SHAPING A NEW ERA",10,p["cyan"],weight=700,letter=1.1),
            rect(340,298,720,1,p["border"]),
            text(340,320,"NODE 01  ·  STATUS ACTIVE",9,p["muted"],letter=1.7),
            text(1060,320,"AMIRMAHDINAZEMI",9,p["muted"],anchor="end",letter=1.7)]
    return finish(out)

def render_about(cfg,theme):
    p=PALETTES[theme]; out,_=base(theme,1100,310,"About — a git-log style introduction")
    out += [label(34,38,"ABOUT",p),text(117,38,"git log --graph --oneline",10,p["muted"]),
            rect(62,82,2,190,p["border"])]
    for i,row in enumerate(cfg.get("timeline",[])[:4]):
        y=82+i*48
        out += [rect(58,y-5,10,10,p["cyan"] if i==0 else p["violet"],rx=1,delay=.08+i*.16),
                text(94,y+2,row.get("tag","BUILD"),9,p["cyan"],weight=700,letter=1.2),
                text(205,y+2,row.get("title",""),12,p["text"],weight=700),
                text(205,y+20,row.get("detail",""),10,p["muted"]),
                text(1050,y+2,row.get("when","NOW"),9,p["muted"],anchor="end")]
    return finish(out)

def render_stack(cfg,theme):
    p=PALETTES[theme]; out,_=base(theme,1100,250,"Technology stack — pixel tiles")
    out += [label(34,38,"STACK",p),text(117,38,"tools I use to build and ship",10,p["muted"])]
    for i,item in enumerate(cfg.get("stack",[])[:5]):
        x=34+i*207; y=68; color=[p["cyan"],p["violet"],p["mint"],p["blue"],p["amber"]][i]
        symbol=(item.get("short") or item.get("name","?")[:2]).upper()[:2]
        out += [rect(x,y,190,142,p["panel"],rx=9,stroke=p["border"]),
                pixel_text(x+38,y+27,symbol,8,color,i*40),
                text(x+95,y+119,item.get("name",""),11,p["text"],weight=700,anchor="middle",letter=.7),
                text(x+95,y+134,symbol,8,p["muted"],anchor="middle",letter=1.5)]
    return finish(out)

def render_stats(report,theme):
    p=PALETTES[theme]; out,_=base(theme,1100,330,"Live GitHub statistics")
    out += [label(34,38,"LIVE STATISTICS",p),text(220,38,"real GitHub contribution data",10,p["muted"]),
            rect(34,60,290,230,p["panel"],rx=10,stroke=p["border"])]
    center=report.get("center",{}); value=center.get("value",0)
    out += [text(60,93,"TOTAL CONTRIBUTIONS",10,p["muted"],weight=700,letter=1.5),
            text(60,170,f"{int(value):,}",48,p["cyan"],weight=700),
            text(60,198,"LAST 12 MONTHS",10,p["muted"],letter=1.5)]
    meta=[v.strip() for v in str(report.get("meta","")).split("·") if v.strip()]
    for i,v in enumerate(meta[:3]): out.append(text(60,232+i*15,v,8.5,p["muted"]))
    tiles=report.get("tiles",[])[:6] or [["CURRENT STREAK","0","DAYS",""],["LONGEST STREAK","0","DAYS",""]]
    pos=[(350,60),(590,60),(830,60),(350,178),(590,178),(830,178)]
    for i,(tile,(x,y)) in enumerate(zip(tiles,pos)):
        title,val=str(tile[0]),str(tile[1]); unit=str(tile[2]) if len(tile)>2 else ""; sub=str(tile[3]) if len(tile)>3 else ""
        color=[p["violet"],p["mint"],p["blue"],p["cyan"],p["amber"],p["violet"]][i]
        out += [rect(x,y,216,102,p["panel"],rx=9,stroke=p["border"]),
                text(x+16,y+24,title,8.5,p["muted"],weight=700,letter=1),
                text(x+16,y+68,val[:12],29,color,weight=700),
                text(x+198,y+68,unit[:12],8,p["muted"],anchor="end"),
                text(x+16,y+89,sub[:28],7.5,p["muted"])]
    out.append(text(1070,312,f"SYNCED {report.get('synced','AFTER FIRST ACTION')}",8,p["muted"],anchor="end",letter=.8))
    return finish(out)

def render_languages(report,theme):
    p=PALETTES[theme]; out,_=base(theme,1100,250,"Language distribution made from 100 squares")
    out += [label(34,38,"LANGUAGE MIX",p),text(205,38,"100 squares / repository byte share",10,p["muted"])]
    langs=report.get("languages",[])[:6] or [["NO DATA",1.0]]
    raw=[max(0.0,float(v[1])) for v in langs]; total=sum(raw) or 1.0
    exact=[v*100/total for v in raw]; counts=[int(v) for v in exact]
    for i in sorted(range(len(langs)),key=lambda k: exact[k]-counts[k],reverse=True)[:100-sum(counts)]: counts[i]+=1
    colors=[p["cyan"],p["violet"],p["mint"],p["blue"],p["amber"],p["red"]]
    cells=[idx for idx,count in enumerate(counts) for _ in range(count)]
    for i,idx in enumerate(cells[:100]):
        out.append(rect(36+(i%20)*19,66+(i//20)*19,14,14,colors[idx%len(colors)],rx=1.5,delay=.04+i*.004))
    for i,item in enumerate(langs):
        col,row=i//3,i%3; x,y=460+col*300,91+row*52
        out += [rect(x,y-10,12,12,colors[i%len(colors)],rx=1),
                text(x+24,y,str(item[0]),11,p["text"],weight=700),
                text(x+280,y,f"{raw[i]/total*100:.1f}%",10,p["muted"],anchor="end")]
    out.append(text(36,225,"Calculated from language bytes returned for up to 100 owned repositories.",8.5,p["muted"]))
    return finish(out)

def render_contributions(report,theme):
    p=PALETTES[theme]; out,_=base(theme,1100,245,"GitHub contribution calendar — last 12 months")
    out += [label(34,38,"CONTRIBUTION GRID",p),text(246,38,"last 12 months / one day per square",10,p["muted"])]
    parsed={}
    for k,v in report.get("counts",{}).items():
        try: parsed[date.fromisoformat(k)]=int(v)
        except (ValueError,TypeError): continue
    if parsed:
        today=date.fromisoformat(report.get("today",max(parsed).isoformat())); first=min(parsed)
        start=first-timedelta(days=(first.weekday()+1)%7)
    else:
        today=date.today(); start=today-timedelta(days=364+(today.weekday()+1)%7)
    th=report.get("thresholds",[1,2,4]); th=[int(v or 0) for v in th[:3]]
    colors=[p["cell0"],p["cell1"],p["cell2"],p["cell3"],p["cell4"]]
    for i in range(371):
        d=start+timedelta(days=i)
        if d>today: continue
        n=parsed.get(d,0); level=0 if n<=0 else 1
        if n>th[0]: level=2
        if n>th[1]: level=3
        if n>th[2]: level=4
        out.append(rect(38+(i//7)*17,74+(i%7)*17,12,12,colors[level],rx=2,delay=.04+i*.003))
    seen=None
    for i in range(371):
        d=start+timedelta(days=i)
        if d>today: break
        if d.month!=seen and d.weekday()==6:
            out.append(text(38+(i//7)*17,65,d.strftime("%b").upper(),8,p["muted"],letter=.6)); seen=d.month
    out.append(text(38,218,f"{report.get('center',{}).get('value',0):,} contributions",10,p["text"],weight=700))
    for i,c in enumerate(colors): out.append(rect(920+i*17,207,10,10,c,rx=1.5))
    out += [text(910,218,"LESS",7.5,p["muted"],anchor="end",letter=.8),text(1015,218,"MORE",7.5,p["muted"],letter=.8)]
    return finish(out)

def render_projects(cfg,theme):
    p=PALETTES[theme]; out,_=base(theme,1100,360,"Selected projects")
    out += [label(34,38,"PROJECTS",p),text(160,38,"selected work / public and private builds",10,p["muted"])]
    pos=[(34,65),(565,65),(34,208),(565,208)]
    for i,(item,(x,y)) in enumerate(zip(cfg.get("projects",[])[:4],pos)):
        color=[p["cyan"],p["violet"],p["mint"],p["blue"]][i]
        out.append(rect(x,y,500,124,p["panel"],rx=9,stroke=p["border"]))
        for ry in range(4):
            for rx in range(4):
                if (rx+ry+i)%3:
                    out.append(rect(x+18+rx*11,y+20+ry*11,7,7,color,rx=1,delay=.05+(i*16+ry*4+rx)*.004))
        out += [text(x+86,y+35,item.get("name","PROJECT"),14,p["text"],weight=700,letter=.4),
                text(x+86,y+58,item.get("description","")[:70],9,p["muted"]),
                text(x+86,y+88,item.get("stack",""),8,color,weight=700,letter=1),
                text(x+480,y+108,item.get("status","BUILDING").upper(),7.5,p["muted"],anchor="end",letter=1)]
    return finish(out)

def render_footer(theme):
    p=PALETTES[theme]; out,_=base(theme,1100,132,"Profile footer — everything up-to-date")
    out.append(rect(30,20,1040,90,p["terminal"],rx=8,stroke=p["border"]))
    out.append(text(55,49,"$ git push origin main",12,p["text"],weight=700))
    for i in range(40): out.append(rect(55+i*11,65,8,8,p["cyan"],rx=1,delay=.04+i*.012))
    out += [text(510,74,"100%",8.5,p["muted"],letter=.6),
            text(1045,49,"EVERYTHING UP-TO-DATE",9,p["mint"],weight=700,anchor="end",letter=1.2),
            text(1045,75,"AMN  /  AION TECHNOLOGIES",8,p["muted"],anchor="end",letter=1)]
    return finish(out)

def render_pixel_pack(report: dict,cfg: dict,out_dir: str | Path):
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    builders={"header":lambda t:render_header(cfg,t),"about":lambda t:render_about(cfg,t),
              "stack":lambda t:render_stack(cfg,t),"stats":lambda t:render_stats(report,t),
              "languages":lambda t:render_languages(report,t),"contributions":lambda t:render_contributions(report,t),
              "projects":lambda t:render_projects(cfg,t),"footer":lambda t:render_footer(t)}
    for name,builder in builders.items():
        for theme in ("dark","light"):
            (out/f"pixel-{name}.{theme}.svg").write_text(builder(theme),encoding="utf-8")
