from pathlib import Path
import math,json,subprocess,sys,html
P=Path(__file__).resolve().parent
RED='#A72821'; CREAM='#F8ECCA'; GOLD='#DDB776'; DARK='#81251F'
def pa(d,c='I'):return f'<path fill="{c}" d="{d}"/>'
def ln(d,c='I',w=3):return f'<path fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'
def el(x,y,rx,ry=None,c='I'):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry if ry else rx}" fill="{c}"/>'
def group(*parts):return ''.join(parts)
A=[]
# Rat, extended whiskers and curled tail
A.append(group(ln('M63 104 C33 124 8 107 11 80 C13 58 39 57 38 71 C38 80 25 82 23 75',w=6),pa('M40 108 Q36 84 54 69 Q67 55 94 57 Q106 58 119 64 Q139 55 150 67 Q163 77 180 81 Q181 89 169 93 L154 97 Q143 112 118 114 L103 116 L101 123 L80 123 L83 116 Q56 119 40 108Z'),el(120,61,15,19),el(136,63,11,15),el(120,60,8,11,'C'),el(135,61,5,8,'C'),el(155,78,3,3,'C'),el(178,83,5,4),ln('M167 91 L192 92 M165 94 L185 101','I',1.6),ln('M76 95 Q91 83 100 96 M75 103 Q89 96 95 100','C',3),ln('M103 110 Q115 104 117 96','C',3),pa('M118 112 L127 115 L134 120 L116 120Z')))
# Ox, broad swept horns and nose ring
A.append(group(pa('M72 58 Q44 63 29 48 Q13 33 17 17 Q24 34 46 36 Q65 37 76 46Z'),pa('M127 58 Q156 63 171 48 Q187 33 183 17 Q176 34 154 36 Q135 37 124 46Z'),pa('M69 60 Q46 47 35 58 Q47 79 71 77Z'),pa('M131 60 Q154 47 165 58 Q153 79 129 77Z'),pa('M60 59 Q66 36 100 38 Q135 36 140 59 Q140 80 129 98 Q126 120 114 126 Q98 134 85 126 Q73 120 70 102 Q58 86 60 59Z'),pa('M75 62 Q86 57 91 69 Q85 68 76 72Z','C'),pa('M125 62 Q114 57 109 69 Q115 68 124 72Z','C'),el(79,76,5,2.7,'C'),el(121,76,5,2.7,'C'),el(100,107,24,13,'C'),el(89,106,4,3),el(111,106,4,3),ln('M92 113 C91 127 108 127 108 113','I',3.5),pa('M97 44 L104 44 L100 62Z','C')))
# Tiger, face with bold cheek stripes
A.append(group(el(62,47,18,17),el(138,47,18,17),el(62,47,10,9,'C'),el(138,47,10,9,'C'),pa('M50 69 Q52 41 78 37 Q101 27 122 37 Q149 42 150 67 L159 78 L149 79 L154 91 L144 90 L145 104 L133 100 Q123 123 101 127 Q79 123 64 104 L55 108 L57 93 L46 96 L52 82 L42 82Z'),pa('M90 38 L95 55 L100 64 L105 53 L110 37Z M68 44 L73 59 L86 68 L83 54Z M132 44 L127 59 L114 68 L117 54Z M53 74 L75 81 L59 86Z M55 91 L77 94 L67 103Z M147 74 L125 81 L141 86Z M145 91 L123 94 L133 103Z','C'),pa('M68 69 Q82 65 92 76 Q79 75 72 78Z M132 69 Q118 65 108 76 Q121 75 128 78Z','C'),pa('M76 95 Q81 85 93 87 L100 91 L107 87 Q120 85 125 95 Q128 106 118 110 Q106 113 100 104 Q94 113 83 110 Q73 106 76 95Z','C'),pa('M91 89 Q100 85 109 89 L100 97Z'),ln('M100 96 L100 104','I',2.4),ln('M90 115 Q100 121 110 115','C',2.6)))
# Rabbit seated, long raised ears
A.append(group(el(52,99,13),pa('M48 110 Q45 89 58 73 Q68 59 89 62 Q103 62 109 57 L116 48 Q105 30 105 11 Q106 4 110 7 Q124 17 129 44 Q132 24 145 11 Q153 3 153 12 Q152 33 141 52 Q156 59 162 74 L169 78 L162 84 Q150 91 135 84 Q126 95 122 109 Q119 119 141 119 L147 126 L116 126 L107 121 Q93 124 65 124 Q48 123 48 110Z'),ln('M111 17 Q122 30 123 43 M147 18 Q139 29 137 42','C',2.8),el(150,68,3.2,3.2,'C'),ln('M66 103 Q66 83 85 82 Q105 82 104 101 Q100 116 83 117','C',3.8),ln('M119 92 L114 110','C',3),ln('M158 83 L182 85 M157 86 L177 92','I',1.6)))
# Dragon profile, coiled body, antlers, whiskers and scales
A.append(group(pa('M40 131 Q8 112 29 87 Q49 66 84 80 Q116 91 123 72 Q130 59 119 48 L147 43 Q164 76 140 97 Q120 118 84 103 Q55 91 45 105 Q38 116 55 125 Q65 128 77 121 Q67 138 40 131Z'),pa('M30 89 L22 80 L38 81 L36 68 L50 75 L55 62 L64 76 L76 68 L80 80Z'),pa('M112 56 L101 56 L107 48 L92 46 L105 37 L94 31 L112 29 L108 18 L125 25 Q135 18 148 25 L149 35 L177 40 L174 52 L160 54 L155 61 L142 58 L135 68 L122 65Z'),ln('M126 29 Q123 10 116 7 M122 18 L112 14 M136 29 Q143 13 153 9 M145 17 L146 8','I',3.8),el(143,36,3,2.5,'C'),el(168,44,2.4,2,'C'),ln('M162 52 Q183 53 183 66 Q182 73 175 73 M160 54 Q176 58 169 70','I',2),ln('M124 62 Q141 76 122 89 Q108 99 88 94 M53 112 Q54 126 66 125','C',3),ln('M60 80 l4 6 5 -3 M72 83 l4 7 5 -3 M86 86 l4 7 5 -3 M105 88 l3 5 5 -4 M121 83 l5 2 4 -6','C',2),pa('M91 99 L94 113 L86 124 L96 120 L98 128 L102 120 L111 124 L105 114 L106 102Z')))
# Snake, rounded raised head and coiling body
A.append(group(ln('M44 113 Q19 108 31 95 Q39 87 58 89 Q33 96 43 104','I',5),pa('M35 108 Q43 90 78 95 Q103 99 118 91 Q129 85 123 74 Q118 64 123 47 Q126 33 139 27 Q146 22 156 27 L170 34 Q176 42 164 47 Q153 52 144 45 Q133 59 142 77 Q158 103 135 117 Q121 125 98 126 Q55 133 38 120 Q32 116 35 108Z'),ln('M46 108 Q58 102 77 105 Q104 109 117 103 M49 117 Q78 125 105 119','C',3),ln('M129 60 L135 62 M128 68 L136 70 M132 77 L139 79 M135 86 L143 87','C',2.6),el(155,35,3,2.8,'C'),ln('M168 42 Q178 47 185 42 M183 43 L189 45 M183 43 L187 38','I',1.8),pa('M46 112 Q64 111 76 114 Q59 116 45 115Z','C')))
# Horse head with carved mane
A.append(group(pa('M47 123 Q66 105 73 88 Q79 68 76 56 L67 44 L81 45 L74 33 L88 36 L82 23 L98 31 L99 15 L111 29 L119 12 L124 31 Q141 35 145 51 L153 66 L169 82 Q177 93 166 100 L154 106 L140 98 L125 89 Q120 110 131 125 L132 129 L49 129Z'),pa('M86 36 L67 41 L79 47 L58 55 L69 61 L48 73 L61 78 L42 94 L54 97 L34 115 L60 111 Q89 81 86 36Z'),ln('M94 45 Q105 52 97 66 Q88 89 72 106 M111 74 Q109 93 96 110','C',3.4),ln('M80 56 L67 63 M75 70 L60 79 M68 83 L53 94','C',2.2),el(129,50,3.8,3,'C'),el(160,87,3.5,2.5,'C'),ln('M149 93 Q157 99 165 95','C',2.3),pa('M94 121 L109 106 L105 124Z','C')))
# Goat with two curled horn spirals and beard
A.append(group(ln('M78 61 Q62 16 38 29 Q16 40 30 61 Q40 77 54 65 Q60 55 51 48 Q45 44 42 48','I',10),ln('M122 61 Q138 16 162 29 Q184 40 170 61 Q160 77 146 65 Q140 55 149 48 Q155 44 158 48','I',10),pa('M65 66 Q74 39 99 42 Q125 38 135 65 Q153 59 166 68 Q158 81 140 82 Q131 97 120 110 L111 118 L103 134 L99 127 L91 136 L88 120 Q76 115 68 96 L60 82 Q42 80 34 68 Q48 61 65 66Z'),pa('M75 74 Q84 73 91 80 Q80 84 75 80Z M125 74 Q116 73 109 80 Q120 84 125 80Z','C'),pa('M92 95 Q100 92 108 95 L100 103Z','C'),ln('M100 102 L100 108 M89 109 Q99 116 111 108','C',2.7),ln('M84 52 Q88 56 89 66 M116 52 Q112 56 111 66','C',2.5),ln('M39 32 L42 38 M30 43 L36 45 M161 32 L158 38 M170 43 L164 45','C',2)))
# Monkey, round ears and characteristic face mask with curled tail
A.append(group(ln('M118 117 Q146 135 168 111 Q183 92 168 83 Q156 77 151 88 Q149 95 157 97','I',7),pa('M63 124 Q60 107 80 99 Q89 93 106 95 Q131 101 132 127 L60 127Z'),el(58,71,17,16),el(139,71,17,16),el(56,71,8,8,'C'),el(141,71,8,8,'C'),pa('M57 66 Q56 38 83 34 L80 27 L92 31 L96 20 L103 31 Q127 30 139 52 Q149 79 132 98 Q120 111 101 112 Q75 114 61 93 Q56 83 57 66Z'),pa('M67 66 Q68 47 83 48 Q94 48 100 59 Q106 48 117 48 Q132 48 133 64 Q135 78 122 85 Q127 96 111 100 Q94 105 82 96 Q76 92 79 85 Q64 80 67 66Z','C'),el(83,65,3.5,4),el(117,65,3.5,4),pa('M95 79 Q100 75 105 79 L100 84Z'),ln('M88 88 Q100 96 111 87','I',2.6),ln('M79 112 Q87 118 88 124 M117 111 Q112 118 112 124','C',3)))
# Rooster, fan of tail feathers, shaped comb and legs
A.append(group(pa('M64 94 Q35 90 27 69 Q20 54 29 45 Q31 65 47 65 Q28 48 37 27 Q39 49 57 59 Q42 36 55 19 Q57 42 72 52 Q66 31 78 27 Q79 51 86 67 Q76 77 64 94Z'),pa('M56 77 Q71 65 94 66 Q112 65 120 49 Q121 29 136 28 Q153 25 157 45 Q160 59 149 71 Q138 86 124 99 Q111 112 87 109 Q69 108 56 97 Q48 88 56 77Z'),pa('M124 34 Q111 24 119 16 Q126 19 128 24 Q126 10 134 8 Q141 13 139 22 Q144 12 150 16 Q154 23 147 30Z'),pa('M155 43 L175 47 L155 54Z'),pa('M150 55 Q166 62 157 70 Q151 76 145 69Z'),el(146,40,3,3,'C'),ln('M65 81 Q80 68 101 73 Q108 80 92 90 Q80 99 67 96 M76 85 L90 78 M78 91 L97 81','C',3),ln('M91 108 L85 124 L75 128 M85 124 L93 127 M111 107 L111 124 L103 128 M111 124 L121 127','I',3.6),ln('M121 58 L126 65 L131 55 M131 54 L136 59 L140 52','C',2.6)))
# Dog, sitting hound in profile with drooped ear, curled tail
A.append(group(ln('M79 111 Q60 128 42 118 Q25 106 34 89 Q35 104 50 106 Q61 107 71 100','I',6),pa('M54 118 Q51 99 66 84 Q80 70 96 66 Q91 44 100 35 Q108 23 128 26 Q146 28 150 42 L166 47 Q178 49 173 58 Q169 68 148 68 L138 66 Q133 84 135 98 L145 117 Q161 118 161 127 L137 127 L125 117 L123 127 L57 127Z'),pa('M105 36 Q96 40 93 59 Q90 77 99 78 Q110 78 116 61 Q120 46 115 37Z','C'),ln('M105 36 Q100 50 99 63','I',2.6),el(138,42,3.1,3.1,'C'),el(171,52,3,3,'C'),ln('M131 72 Q119 79 110 75 M72 108 Q72 94 86 93 Q98 94 99 106 Q99 117 90 120 M124 93 L123 115','C',3.2),pa('M149 68 Q154 78 159 72 L162 66Z')))
# Pig, plump profile, snout, curly tail and hooves
A.append(group(ln('M50 85 Q21 80 28 65 Q32 57 39 61 Q48 69 39 74 Q29 77 18 65','I',4),pa('M42 88 Q40 63 61 53 Q87 40 113 49 L125 53 L140 39 Q151 32 153 36 L150 57 Q162 64 165 75 L178 76 Q187 75 188 85 L186 98 Q185 104 174 102 L160 102 Q149 112 133 113 L131 124 L118 124 L115 116 L77 115 L73 125 L60 125 L58 111 Q45 105 42 88Z'),pa('M126 55 L146 40 L143 59Z','C'),el(154,71,3,3,'C'),el(177,88,2.5,4,'C'),el(184,88,1.5,3.4,'C'),ln('M59 74 Q70 60 84 60 M57 83 Q62 75 70 72 M145 97 Q150 99 154 95','C',3),ln('M62 118 L71 118 M119 118 L129 118','C',2.3)))
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="4800" height="2400" viewBox="0 0 2000 1000"><title>2027 新年邮局 · 十二生肖邮票打卡墙</title><desc>概念墙面平面图，为 4.8 米宽、2.4 米高的展示墙设计。十二枚原创生肖邮票由左至右、由上至下依次为鼠、牛、虎、兔、龙、蛇、马、羊、猴、鸡、狗、猪。</desc><rect width="2000" height="1000" fill="{RED}"/>']
spec=[]
def tx(txt,x,y,size,color=CREAM,font='Microsoft YaHei',bold=False,ital=False,anchor='',wide=1):
 k=len(spec);spec.append(dict(id=str(k),txt=txt,font=font,size=size,bold=bold,ital=ital))
 parts.append((k,x,y,color,anchor,wide))
def add(s):parts.append(s)
def rule(x1,y1,x2,y2,c,w=1):add(ln(f'M{x1} {y1} L{x2} {y2}',c,w))
def scallop(w,h,step=14):
 # Inward semicircular cuts run around all four edges
 def cuts(n):
  n=int(n); half=3.2; count=math.floor((n-12)/step);span=(n-count*step)/2
  return [(span+(i+0.5)*step-half,span+(i+0.5)*step+half) for i in range(count)]
 xx=cuts(w);yy=cuts(h)
 d='M0 0 '
 for a,b in xx:d+=f'H{a} Q{(a+b)/2} 8 {b} 0 '
 d+=f'H{w} V0 '
 for a,b in yy:d+=f'V{a} Q{w-8} {(a+b)/2} {w} {b} '
 d+=f'V{h} '
 for a,b in reversed(xx):d+=f'H{b} Q{(a+b)/2} {h-8} {a} {h} '
 d+='H0 '
 for a,b in reversed(yy):d+=f'V{b} Q8 {(a+b)/2} 0 {a} '
 return d+'V0 Z'
# Left masthead and unobstructed standing area
rule(68,66,712,66,GOLD,2)
tx('西岸梦中心',67,78,22,CREAM,bold=True)
tx('WEST BUND DREAM CENTER',710,80,16,GOLD,'Bahnschrift',anchor='end')
tx('2027',57,76,199,CREAM,'Georgia',bold=True,ital=True,wide=1.12)
tx('新年邮局',65,306,151,CREAM,'SimSun',bold=True,wide=1.02)
rule(70,511,709,511,GOLD,2)
tx('NEW YEAR POST OFFICE',70,523,27,GOLD,'Bahnschrift',bold=True)
# A large cancellation wave starts behind a postmark like an archival envelope
for j in range(5):
 y=704+j*19
 add(ln(f'M-30 {y} C55 {y-28} 106 {y+33} 199 {y} S352 {y-25} 436 {y+1} S554 {y+12} 612 {y-8}', '#C45E46',2.5))
add(f'<g transform="translate(617 736) rotate(-11)"><circle r="84" fill="{RED}" stroke="{GOLD}" stroke-width="3"/><circle r="76" fill="none" stroke="{GOLD}" stroke-width="1.5"/></g>')
tx('西 岸',617,674,29,GOLD,'SimSun',bold=True,anchor='mid')
rule(553,723,681,723,GOLD,1)
tx('2027',617,720,37,GOLD,'Georgia',bold=True,anchor='mid')
rule(553,767,681,767,GOLD,1)
tx('SHANGHAI',617,772,16,GOLD,'Bahnschrift',anchor='mid')
tx('2026.12  —  2027.01',72,905,24,GOLD,'Georgia',ital=True)
rule(70,948,711,948,GOLD,2)
names='子鼠 丑牛 寅虎 卯兔 辰龙 巳蛇 午马 未羊 申猴 酉鸡 戌狗 亥猪'.split()
eng='RAT OX TIGER RABBIT DRAGON SNAKE HORSE GOAT MONKEY ROOSTER DOG PIG'.split()
w=277;h=274;xs=[761,1063,1365,1667];ys=[62,363,664]
for n,name in enumerate(names):
 x=xs[n%4];y=ys[n//4];paper=[CREAM,'#F2DDB1','#F9ECCB','#ECD3A3'][(n//4+n%4)%4];ink=[DARK,'#9A3227','#815135','#9B2F23'][(n//4+n%4)%4]
 add(f'<g transform="translate({x} {y})">'+pa(scallop(w,h),paper)+f'<rect x="13" y="13" width="{w-26}" height="{h-26}" fill="none" stroke="{ink}" stroke-width="1.5"/>')
 # Blank borders and numeric references mimic postal engraving
 add(ln('M24 49 H253 M24 214 H253',ink,1.15))
 add('</g>')
 tx(f'{n+1:02d}',x+25,y+16,23,ink,'Georgia',bold=True)
 tx('新年邮局',x+w-24,y+20,15,ink,'SimSun',bold=True,anchor='end')
 art=A[n].replace('"I"',f'"{ink}"').replace('"C"',f'"{paper}"')
 add(f'<g transform="translate({x+19} {y+48}) scale(1.18 1.18)">{art}</g>')
 tx(name,x+23,y+215,36,ink,'SimSun',bold=True)
 tx(eng[n],x+106,y+237,13,ink,'Bahnschrift')
 tx('2027',x+w-23,y+220,26,ink,'Georgia',ital=True,anchor='end')
(P/'text.json').write_text(json.dumps(spec,ensure_ascii=False),encoding='utf-8-sig')
subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(P/'outline.ps1'),str(P)],check=True)
paths=json.loads((P/'outlines.json').read_text(encoding='utf-8-sig'))
final=[]
for piece in parts:
 if isinstance(piece,str):final.append(piece);continue
 k,x,y,color,anchor,wide=piece; data=paths[str(k)]; w=data['w']*wide
 if anchor=='end':x-=w
 if anchor=='mid':x-=w/2
 final.append(f'<g aria-label="{html.escape(spec[k]["txt"])}" transform="translate({x:.4f} {y}) scale({wide} 1)"><path d="{data["d"]}" fill="{color}" fill-rule="nonzero"/></g>')
final.append('</svg>')
(P/'zodiac-wall.svg').write_text('\n'.join(final),encoding='utf-8')
