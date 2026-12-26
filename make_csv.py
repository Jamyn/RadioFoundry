# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Made-up input: each row changes one field of its baseline row. Headers come from the CPS's own blank export.
import csv,sys,os,shutil
src,dst,sample,manifest=sys.argv[1:]; os.makedirs(dst,exist_ok=True)
hdr=next(csv.reader(open(f"{src}/Channels.csv",encoding='utf-8-sig',newline='')))
dig=dict(zip(hdr,"0,X,Digital,145.00000,145.00000,,1,1,None,None,None,Off,Off,,,,Master,No,No,No,0,Off,No,No,None,0,0,No".split(',')))
ana=dict(dig,**{'Channel Type':'Analogue','Bandwidth (kHz)':'12.5','Colour Code':'','Timeslot':'','Contact':'','TG List':'','DMR ID':'','TS1_TA_Tx':'','TS2_TA_Tx ID':'','RX Tone':'None','TX Tone':'None','Squelch':'Disabled'})
rows=[]; tests=[]
TEST={'Rx Frequency':'B1','Tx Frequency':'B1','Bandwidth (kHz)':'B2','Timeslot':'B2','Colour Code':'B2','Contact':'B3','TG List':'B3','DMR ID':'B4','TS1_TA_Tx':'B5','TS2_TA_Tx ID':'B5','RX Tone':'B6','TX Tone':'B6','Squelch':'B7','Power':'B7','TOT':'B8','Latitude':'B10','Longitude':'B10','Use Location':'B10'}
def add(name,base,**_): 
    r=dict(base); r.update(_.get('c',{})); r['Channel Number']=str(len(rows)+1); r['Channel Name']=name; rows.append(r)
    for f,v in _.get('c',{}).items(): tests.append([sample,'Channels.csv',len(rows),name,TEST.get(f,'B9'),f,base[f],v])
add('DBASE',dig); add('ABASE',ana)
for f,vs in {'Rx Frequency':['145.01250','433.50000'],'Tx Frequency':['145.60000','438.50000'],'Colour Code':['0','2','15'],'Timeslot':['2'],'Contact':['TG 9','Parrot 9990'],'TG List':['Brandmeister','DMR MARC'],'DMR ID':['1234567'],'TS1_TA_Tx':['Text','APRS'],'TS2_TA_Tx ID':['Text','APRS'],'Power':['P1','P5','P9','-W+'],'Rx Only':['Yes'],'Zone Skip':['Yes'],'All Skip':['Yes'],'TOT':['15','495'],'VOX':['On'],'No Beep':['Yes'],'No Eco':['Yes'],'Latitude':['10.5','-10.5'],'Longitude':['20.25','-20.25'],'Use Location':['Yes']}.items():
    for i,v in enumerate(vs): add(f"D{hdr.index(f):02d}-{i}",dig,c={f:v})
for f,vs in {'Bandwidth (kHz)':['25'],'RX Tone':['67','250.3','D023N','D023I'],'TX Tone':['67','250.3','D023N','D023I'],'Squelch':['Open','5%','50%','95%','Closed'],'TOT':['15'],'Rx Only':['Yes']}.items():
    for i,v in enumerate(vs): add(f"A{hdr.index(f):02d}-{i}",ana,c={f:v})
add('ABCDEFGHIJKLMNOP',dig); tests.append([sample,'Channels.csv',len(rows),'ABCDEFGHIJKLMNOP','B12','Channel Name','DBASE','ABCDEFGHIJKLMNOP']); add('DEND',dig); add('AEND',ana)
with open(f"{dst}/Channels.csv",'w',newline='') as o:
    w=csv.DictWriter(o,hdr,lineterminator='\r\n'); w.writeheader(); w.writerows(rows)
for f in ('APRS','Contacts','DTMF','TG_Lists'): shutil.copyfile(f"{src}/{f}.csv",f"{dst}/{f}.csv")
zh=next(csv.reader(open(f"{src}/Zones.csv",encoding='utf-8-sig',newline='')))
with open(f"{dst}/Zones.csv",'w',newline='') as o:
    w=csv.writer(o,lineterminator='\r\n'); w.writerow(zh)
    for n,m in (('ZTWO',['DBASE','ABASE']),('ZALL',[r['Channel Name'] for r in rows][:80])): w.writerow([n]+m+['']*(80-len(m)))
with open(manifest,'w',newline='') as o:
    w=csv.writer(o,lineterminator='\r\n'); w.writerow('Sample,File,Row,Name,Test,Field,Baseline,Entered'.split(',')); w.writerows(tests)
print(len(rows),'channels,',len(tests),'tested values')
