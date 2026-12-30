#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Makes anytone-rdt-d578uv-read-letters.json: what each letter looks like, and where the fields are.

    anytone-rdt-d578uv-read-letters-make.py BUNDLE

BUNDLE is the folder with first-main, first-second, first-control, hot-key-main and wanted3-main.

What a letter is called (LETTERS) and which box belongs to which field (P) was looked up by eye and stands here.
The pixels of the letters, the size and kind of the boxes, the titles and the labels are taken from the pictures.
"""
import collections
import importlib.util
import json
import multiprocessing
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('read', os.path.join(HERE, 'anytone-rdt-d578uv-read.py'))
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)

# ---------------------------------------------------------------- letters
# letter: (picture, x of the pen, y of the base line, ground, width of the letter, first column seen from the pen,
#          number of columns, first row seen from the base line, number of rows)
LETTERS = {
    '#': ('first-main/edited-02-11', 512, 338, 'white', 6, -1, 8, -8, 9),
    '&': ('first-main/edited-06-5', 263, 154, 'white', 7, 0, 7, -8, 9),
    "'": ('first-main/random-16-78', 266, 586, 'white', 2, 0, 2, -8, 3),
    '(': ('first-main/edited-01-3', 302, 198, 'white', 3, 0, 3, -8, 11),
    ')': ('first-main/edited-01-3', 312, 198, 'white', 3, 0, 3, -8, 11),
    '*': ('first-main/edited-01-1', 229, 130, 'white', 4, 0, 4, -8, 4),
    '+': ('first-main/edited-01-7', 546, 58, 'white', 6, 0, 6, -5, 5),
    ',': ('first-main/edited-02-11', 482, 454, 'face', 3, 0, 3, 0, 3),
    '-': ('first-main/random-06-69', 257, 290, 'white', 3, -1, 5, -3, 1),
    '.': ('first-main/edited-01-0', 372, 562, 'white', 3, 0, 3, 0, 1),
    '/': ('first-main/edited-09-4', 265, 562, 'white', 3, -1, 5, -8, 9),
    '0': ('first-main/edited-01-0', 367, 586, 'white', 5, 0, 5, -9, 10),
    '1': ('first-main/edited-01-0', 367, 562, 'white', 5, 0, 4, -9, 10),
    '2': ('first-main/edited-01-0', 352, 50, 'white', 5, 0, 5, -9, 10),
    '3': ('first-main/edited-01-0', 372, 682, 'white', 5, 0, 5, -9, 10),
    '4': ('first-main/edited-01-3', 280, 534, 'white', 5, -1, 6, -9, 10),
    '5': ('first-main/edited-01-1', 215, 82, 'white', 5, 0, 5, -9, 10),
    '6': ('first-main/edited-01-0', 375, 610, 'white', 5, 0, 5, -9, 10),
    '7': ('first-main/edited-01-1', 210, 82, 'white', 5, 0, 5, -9, 10),
    '8': ('first-main/edited-01-0', 375, 586, 'white', 5, 0, 5, -9, 10),
    '9': ('first-main/edited-01-2', 388, 194, 'white', 5, 0, 5, -9, 10),
    ':': ('first-main/edited-02-8', 422, 198, 'white', 3, 0, 3, -5, 6),
    '<': ('first-main/edited-01-0', 313, 242, 'face', 6, 0, 6, -5, 5),
    '>': ('first-main/random-15-78', 264, 586, 'white', 6, 0, 6, -5, 5),
    'A': ('first-main/edited-01-3', 273, 150, 'white', 7, 0, 7, -8, 9),
    'B': ('first-main/edited-01-3', 592, 294, 'white', 7, 0, 7, -8, 9),
    'C': ('first-main/edited-01-0', 400, 466, 'white', 8, 0, 8, -8, 9),
    'D': ('first-main/edited-01-3', 291, 222, 'white', 7, 0, 7, -8, 9),
    'E': ('first-main/edited-01-10', 263, 66, 'white', 7, 0, 7, -8, 9),
    'F': ('first-main/edited-01-11', 148, 66, 'white', 6, 0, 6, -8, 9),
    'G': ('first-main/edited-01-0', 408, 50, 'white', 8, 0, 8, -8, 9),
    'H': ('first-main/edited-01-0', 388, 50, 'white', 8, 0, 8, -8, 9),
    'I': ('first-main/edited-01-9', 472, 242, 'white', 3, 0, 3, -8, 9),
    'J': ('first-main/edited-01-0', 347, 50, 'white', 5, 0, 5, -8, 9),
    'K': ('first-main/edited-01-3', 622, 222, 'white', 7, 0, 7, -8, 9),
    'L': ('first-main/edited-02-12', 169, 266, 'white', 5, 0, 6, -8, 9),
    'M': ('first-main/edited-01-3', 640, 294, 'white', 9, 0, 9, -8, 9),
    'N': ('first-main/edited-01-10', 255, 66, 'white', 8, 0, 8, -8, 9),
    'O': ('first-main/edited-01-3', 276, 486, 'white', 8, 0, 8, -8, 9),
    'P': ('first-main/edited-01-0', 367, 466, 'white', 7, 0, 7, -8, 9),
    'Q': ('first-main/edited-01-2', 278, 98, 'white', 8, 0, 8, -8, 10),
    'R': ('first-main/edited-01-1', 249, 130, 'white', 7, 0, 7, -8, 9),
    'S': ('first-main/edited-01-0', 438, 466, 'white', 7, 0, 7, -8, 9),
    'T': ('first-main/edited-06-2', 256, 290, 'white', 5, -1, 7, -8, 9),
    'U': ('first-main/edited-01-7', 498, 82, 'white', 8, 0, 8, -8, 9),
    'V': ('first-main/random-07-24', 402, 294, 'white', 7, -1, 9, -8, 9),
    'W': ('first-main/random-22-26', 278, 462, 'white', 9, -1, 11, -8, 9),
    'X': ('first-main/edited-11-10', 403, 334, 'white', 6, 0, 7, -8, 9),
    'Y': ('first-main/edited-02-3', 236, 66, 'white', 7, 0, 7, -8, 9),
    'Z': ('first-main/random-13-70', 275, 242, 'white', 5, -1, 7, -8, 9),
    '[': ('first-main/edited-05-3', 555, 202, 'face', 3, 0, 3, -8, 11),
    '\\': ('first-main/random-07-78', 265, 562, 'white', 3, -1, 5, -8, 9),
    ']': ('first-main/edited-05-3', 571, 202, 'face', 3, -1, 4, -8, 11),
    'a': ('first-main/edited-01-0', 421, 50, 'white', 5, 0, 5, -5, 6),
    'b': ('first-main/edited-01-7', 493, 82, 'white', 5, 0, 5, -8, 9),
    'c': ('first-main/edited-01-3', 297, 198, 'white', 5, 0, 5, -5, 6),
    'd': ('first-main/edited-01-0', 398, 538, 'white', 5, 0, 5, -8, 9),
    'e': ('first-main/edited-01-0', 428, 466, 'white', 5, 0, 5, -5, 6),
    'f': ('first-main/random-05-71', 298, 66, 'white', 2, -1, 5, -8, 9),
    'g': ('first-main/edited-05-8', 381, 334, 'white', 5, -1, 6, -5, 8),
    'h': ('first-main/edited-01-0', 416, 50, 'white', 5, 0, 5, -8, 9),
    'i': ('first-main/edited-01-3', 263, 198, 'white', 2, 0, 2, -8, 9),
    'j': ('first-main/edited-02-0', 258, 266, 'white', 2, -1, 3, -8, 11),
    'k': ('first-main/edited-01-6', 517, 58, 'white', 5, 0, 5, -8, 9),
    'l': ('first-main/edited-01-0', 433, 466, 'white', 2, 0, 2, -8, 9),
    'm': ('first-main/edited-01-3', 281, 414, 'white', 8, 0, 8, -5, 6),
    'n': ('first-main/edited-01-0', 418, 466, 'white', 5, 0, 5, -5, 6),
    'o': ('first-main/edited-01-0', 379, 466, 'white', 5, 0, 5, -5, 6),
    'p': ('first-main/edited-01-3', 276, 174, 'white', 5, 0, 5, -5, 8),
    'q': ('first-main/edited-01-6', 510, 58, 'white', 5, 0, 5, -5, 8),
    'r': ('first-main/edited-01-3', 298, 174, 'white', 3, 0, 4, -5, 6),
    's': ('first-main/edited-01-0', 377, 658, 'white', 5, 0, 5, -5, 6),
    't': ('first-main/random-09-63', 258, 66, 'white', 2, -1, 4, -7, 8),
    'u': ('first-main/edited-01-0', 375, 514, 'white', 5, 0, 5, -5, 6),
    'v': ('first-main/edited-01-3', 276, 390, 'white', 6, 0, 6, -5, 6),
    'w': ('first-main/edited-01-9', 465, 418, 'white', 8, 0, 9, -5, 6),
    'x': ('first-main/edited-01-1', 243, 130, 'white', 6, 0, 6, -5, 6),
    'y': ('first-main/edited-01-3', 634, 222, 'white', 6, 0, 6, -5, 8),
    'z': ('first-main/edited-04-11', 239, 242, 'white', 5, 0, 5, -5, 6),
    '|': ('first-main/edited-06-1', 213, 578, 'white', 3, 0, 3, -8, 11),
    '~': ('first-main/edited-02-11', 471, 454, 'face', 6, 0, 6, -5, 2),
}
SPACE = 3       # how far the pen goes on for a space

# red, green, blue: the 7 values from the ground (darkness 0) to the full letter (6)
def three(*v): return [list(v)] * 3
COLOURS = {
    'black': three(255, 219, 182, 144, 102, 58, 0),
    'grey': three(255, 240, 225, 209, 193, 177, 160),
    'marked': [[0, 58, 102, 144, 182, 219, 255], [120, 144, 168, 190, 212, 234, 255], [212, 219, 226, 234, 241, 247, 255]],
    'face': three(240, 206, 171, 135, 96, 54, 0),
    'greyface': three(240, 219, 199, 177, 155, 132, 109),
    'blueface': [[240, 206, 171, 135, 96, 54, 0]] * 2 + [[240, 242, 245, 247, 250, 252, 255]],
}

# ---------------------------------------------------------------- places
# Where the box of each field is: the upper left corner of its inside.
# window: ((width, height) of the picture, title, {field: (x, y)})
def col(x,ys,names): return {n:(x,y) for y,n in zip(ys,names)}
def R(a,n,s=24): return [a+s*i for i in range(n)]
P={}
def w(name,size,title,*parts):
    d={}
    for p in parts:
        for k,v in p.items():
            assert k not in d,(name,k); d[k]=v
    P[name]=(size,title,d)
w('Channel',(677,765),'Channel Information Edit',{'Channel Name':(157,36)},
  col(165,[76,100,124],['Receive Frequency','Transmit Frequency','Correct Frequency[Hz]']),
  col(165,R(156,9),['Channel Type','Transmit Power','Band Width','Busy Lock/TX Permit','Scan List','APRS Report Type','Analog APRS PTT Mode','Digital APRS PTT Mode','Digital APRS Report Channel']),
  {'Exclude Channel From Roaming':(181,372),'DMR MODE':(165,396),'Analog APRS Report Freq':(165,420)},
  {'PTT Prohibit':(326,78),'Talk Around(Simplex)':(438,78),'Auto Scan':(574,78),'APRS RX':(326,102),'Work Alone':(438,102),'DataACK Disable':(526,102)},
  col(453,R(156,9),['Radio ID','Color Code','Slot','Receive Group List','Digital Encryption','Extend Encryption Type','ARC4 Encryption Code','AES Digital Encryption','Random key']),
  {'Multiple key':(453,377),'TX Interrupt':(453,404),'SMS Forbid':(453,428)},
  {'Send Talker Alias':(318,458),'Call Confirmation':(430,458),'Ranging':(550,458),'TDMA Adaptive':(318,482),'SMS Confirmation':(430,482),'BT Hands Free':(550,482)},
  col(165,R(516,8),['CTCSS/DCS Decode','CTCSS/DCS Encode','Squelch Mode','Optional Signal','DTMF ID','2Tone ID','5Tone ID','PTT ID']),
  {'Decode Tone':(309,516),'Encode Tone':(309,540)},
  {'Scrambler Set':(509,516),'Custom Scrambler':(509,540),'Compander':(462,570),'Reverse':(542,570),'2TONE Decode':(541,588),'Custom CTCSS':(541,612),'R5toneBot':(501,636),'R5ToneEot':(501,660)})
w('Scan List',(791,729),'Scan Edit',{'Scan List Name':(245,36)},
  col(357,[452,476,500,524,548,572,596,620,644,668],['Priority Channel Select','Priority Channel 1','Priority Channel 2','Revert Channel','Look Back Time A[s]','Look Back Time B[s]','Dropout Delay Time[s]','Dwell Time[s]','Digi Group Hold Times','Digi Pri Hold Times']))
w('2Tone Setting',(648,420),'2Tone',col(247,R(78,5,32),['1st Tone Duration[s]','2nd Tone Duration[s]','Long Tone Duration[s]','Gap Time[ms]','Auto Reset Time[s]']),{'Side Tone':(144,260)})
w('2Tone decode',(648,420),'2Tone')
w('5Tone Setting',(931,696),'5Tone',{'Information ID NO.':(514,49)},
  col(210,[65,89,113,137,161],['Self ID','Decode Standard','Decoding Response','Time Of Decode Tone[ms]','Decode Time[ms]']),
  col(546,[113,137,161,185],['Information Function Option','Information Decoding Response','Information ID','Information Function Name']),
  {'5TONE Dec Units %d'%(i+1):(211+16*i,187) for i in range(7)},{'Disp AnyId':(131,208),'Side Tone':(627,287)},
  col(210,R(249,4),['Pretime[ms]','Auto Reset Time[s]','Time-Lapse After Encode[ms]','PTT ID Pause Time[s]']),
  col(498,R(249,4),['First Tone Length[ms]','Stop Code','Stop Time Length[ms]','First Tone Length After Stop[ms]']),
  {'BOT Encode ID':(162,609),'EOT Encode ID':(522,609),'BOT Standard':(50,649),'BOT Time Of Tone[ms]':(146,649),'EOT Standard':(410,649),'EOT Time Of Tone[ms]':(506,649)})
w('APRS',(1125,697),'APRS',
  col(197,R(44,4),['Manual TX Interval[s]','APRS Auto TX Interval[s]','Support For Roaming','Fixed Location Beacon']),
  {'Aprs Alt Data unit':(197,140),'Aprs Alt Data':(261,140),'AprsDisTime':(197,164)},
  *[{'Report Channel %d'%k:(445,44+24*k),'Report Slot %d'%k:(581,44+24*k),'APRS TG %d'%k:(717,44+24*k),'Call Type %d'%k:(829,44+24*k)} for k in range(1,9)],
  {'Repeater Activation Delay[ms]':(645,260),'Latitude':(205,244),'North or South':(205,268),'Longitude':(205,308),'East or West Hemisphere':(205,332)},
  {'Transmission Frequency%d[MHz]'%k:([501,757,1005][(k-1)%3],316+24*((k-1)//3)) for k in range(1,9)},{'PASS ALL':(973,364)},
  col(197,[428,452,476,500,524,548,572,596,623],['APRS TX Tone','TOCALL','TOCALL SSID','Your Call Sign','Your SSID','APRS Symbol Table','APRS Map Icon','Digipeater Path','Enter Your Sending Text']),
  col(501,R(452,6),['Transmit Delay[ms]','Send Sub Tone','CTCSS','DCS','Prewave Time[ms]','Transmit Power']),{'Ana AprsTx':(557,620)},
  col(957,R(434,9),['POSITION','MIC-E','OBJECT','ITEM','MESSAGE','WX REPORT','NMEA REPORT','STATUS REPORT','OTHER']))
w('AM Air',(260,202),'AM Channel Edit',{'Frequency[MHz]':(93,36),'Scan':(93,60),'Name':(93,84)})
w('Analog Address Book',(253,222),'Analog Address Book Edit',{'Number':(93,52),'Name':(93,76)})
w('Auto Repeater Offset Frequencys',(413,200),'Auto Repeater Offset Frequency',{'Offset Frequency[MHz]':(125,92)})
w('ARC4 Encryption Code',(541,288),'ARC4 Encryption Code',{'No.':(114,73)})
w('Alarm Setting',(832,435),'Emergency Information',
  col(189,R(60,9),['Analog '+n for n in ('Emergency Alarm','ENI Type Select','Emergency ID','Alarm Time[s]','Duration of TX[s]','Duration of RX[s]','Emergency ENI Send Select','Emergency Channel','Emergency Cycle')]),
  col(597,R(60,9),['Digital '+n for n in ('Emergency Alarm','Alarm Time[s]','Duration of TX[s]','Duration of RX[s]','Emergency ENI Send Select','Emergency Channel','Emergency Cycle','TG/DMR ID','Call Type')]),
  {'Receive Alarm':(478,282)},col(189,R(340,3),['Work Alone Response Time','Work Alone Warning Time','Work Alone Response']))
w('Contact/Talk Groups',(392,335),'Contact/Talk Groups Edit',col(141,R(52,4),['Name','Call Type','TG/DMR ID','Call Alert']))
w('Digital Contact List 1',(392,335),'Digital Contact Edit',col(141,R(52,4),['Name','Call Type','TG/DMR ID','Call Alert']),col(141,R(204,5),['City','Repeater Number','State/Prov','Country','Remarks']))
w('Encryption Code',(425,172),'Encryption Code',{'Encryption Id':(117,52)})
w('AES Encryption Code',(485,172),'Encryption Code',{'Encryption Id':(109,47)})
w('FM',(260,202),'FM Channel Edit',{'Frequency[MHz]':(101,44),'Scan':(101,68)})
w('GPS Roaming',(548,461),'ZONE_BARS',{'OnOff':(253,52),'Zone':(253,84),'Radius':(253,348)},
  col(317,R(156,6),['Latitude Degree','Latitude Minute','North or South','Longtitude Degree','Longtitude Minute','East or West']))
w('GPS Roaming, tab ddd.ddddd',(548,461),'ZONE_BARS',{'OnOff':(253,52),'Zone':(253,84),'Radius':(253,348)},
  col(277,[156,180,220,244],['Latitude Degree','North or South','Longtitude Degree','East or West']))
w('Prefabricated SMS',(495,342),'Prefabricated SMS Edit',{'Content':(101,113)})
w('Radio ID List',(416,164),'Radio ID Edit',{'Radio ID':(101,52),'Radio ID Name':(101,76)})
w('Roaming Channel',(364,298),'Roaming Channel Edit',col(133,R(44,6),['fast select','Receive Frequency','Transmit Frequency','Name','Color Code','Slot']))
w('Receive Group Call List',(639,437),'Receive Group Call List Edit',{'Receive Group Name':(213,44)})
w('Roaming Zone',(696,569),'Roaming Zone Edit',{'Roaming Zone Name':(237,36)})
w('Zone',(697,596),'Zone Edit',{'Zone Name':(117,60),'A Channel':(477,44),'B Channel':(477,68),'Zone Hide':(117,94)})
w('Talk Alias Settings',(419,184),'Talk Alias Settings',{'Alias Display Priority':(181,84),'Alias Data Format':(181,108)})
w('DTMF Setting',(643,566),'DTMF',
  col(181,R(44,11),['DTMF Transmitting Time','DTMF Self ID','DTMF Interval Character','Group Code','Decoding Response','First Digit Time[ms]','Pretime[ms]','Auto Reset Time[s]','Time-Lapse After Encode[ms]','PTT ID Pause Time[s]','D Code Pause']),
  {'Side Tone':(102,330),'PTT ID':(102,354)},col(61,[404,444,492,532],['PTT ID Starting(BOT)','PTT ID Ending(EOT)','Remotely Kill','Remotely Stun']),
  col(413,R(60,16),['M%d'%i for i in range(1,17)]))
w('Friend List',(786,528),'Friend List Edit')
w('Hot Key',(810,628),'Hot Key Set')
O=(752,583);T='Optional Setting'
w('Work Mode',O,T,col(333,R(136,8),['Display mode','VF/MR(A)','MEM Zone(A)','VF/MR(B)','MEM Zone(B)','Main Channel Set','Sub-Channel Mode','Choose Working Mode']))
w('BT',O,T,col(165,R(160,9),['BT On/Off','BT + int mic','BT + int spk','BT MIC Gain','BT Spk Gain','BT Hold Time','BT RX Delay','BT Ptt Hold','Ptt Sleep Time']),
  col(165,[403,427,456,480],['VoxLevel','VoxDelay','Bt Vol A','Bt Vol B']),
  col(525,R(144,10),['Handset '+n for n in ('Short Key P1','Short Key P2','Short Key P3','Long Key1 P1','Long Key1 P2','Long Key1 P3','Long Key2 P1','Long Key2 P2','Long Key2 P3','Mic Gain')]),
  col(525,R(408,5),['Backlight Duration','UpDn Kind','Rx Noise Reduction Level','Tx Noise Reduction Level','Bt Synchronization ShutDown Host']))
w('STE',O,T,col(333,R(136,3),['STE Type Of CTCSS','STE When No Signal','Ste Time']))
w('AM/FM',O,T,col(333,R(136,4),['AM/FM Function','FM VFO/MEM','FM Work Channel','FM Monitor']),col(341,[272,312,352,384],['AM VFO/MEM','AM Work Channel','AmOffset','Am SqLevel']))
w('Power Save',O,T,col(333,R(136,2),['Auto Shutdown','Auto Shutdown Type']))
KEYS=['P1','P2','P3','P4','P5','P6','PA','PB','PC','PD','Push(CH selector)']
w('Key Function',O,T,{'Key Lock':(205,136)},col(205,R(160,11),['Short Key '+k for k in KEYS]),col(549,R(160,11),['Long Key '+k for k in KEYS]),
  col(205,R(424,5),['Knob Lock','Keyboard Lock','Side Key Lock','Forced Lock Key','Long Key Time[s]']))
w('Other',O,T,col(229,R(136,10),['Address Book Is Sent With Its Own Code','TOT','TOT rekey time[s]','TOT Predict','Language','Frequency Step','SQL Level(A)','SQL Level(B)','TBST','Analog Call Hold Time[s]']),
  {'Priority Zone A':(229,400),'Priority Zone B':(229,424),'Weather Alarm':(229,496)},
  col(549,R(136,6),['Microphone Speaker Path','Fan Open','Speaker Mode','Encryption Type','Weather Channel','HandOpMode']))
w('Digital Func',O,T,col(333,[136,160,189]+R(216,11),['Group Call Hold Time','Private Call Hold Time','Manual Dial -Group TG Hold Time','Manual Dial -Private TG Hold Time','Voice header repetitions','TX preamble duration','Filter Own ID In MissCall','Digital Remote Stun&Kill','Digital Monitor','Digital Monitor CC','Digital Monitor ID','Monitor Slot Hold','Remote Monitor','SMS Format']))
w('Power-on',O,T,{'Power-on Interface':(325,128),'Power-on Password':(325,208),'Power-on Password Char':(325,232)},
  col(325,R(272,5),['Default Startup Channel','Startup Zone A','Startup Channel A','Startup Zone B','Startup Channel B']))
TN=['First Tone','Second Tone','Third Tone','Fourth Tone','Fifth Tone']
def tone(g,x,x2,y): return {'%s, %s %s'%(g,t,c):(xx,y+24*i) for i,t in enumerate(TN) for c,xx in (('Frequency[Hz]',x),('Period[10ms]',x2))}
w('Alert Tone',O,T,col(197,R(136,8),['SMS Alert','Call Alert','Digi Call ResetTone','Talk Permit','Key Tone','Digi Idle Channel Tone','Startup Sound','Ana Idle Channel Tone']),{'plug-in recording tone':(541,136)},
  tone('Idle Channel Tone',509,597,216),tone('Call Permit Tone',157,245,400),tone('Call Reset Tone',509,597,400))
w('Alert Tone 1',O,T,tone('Call End Tone',157,245,180),tone('Call All Tone',493,581,180))
w('Display',O,T,{'Brightness':(205,136)},col(205,R(184,14),['Backlight Delay of TX[s]','Menu Exit Time[s]','Time Display','Last Caller','Call Display Mode','Call Sign Display Color','Call End Prompt Box','Display Channel Number','Display Current Contact','Standby Char Color','Standby BK Picture','Show Last Call On Launch','Separate display','CH Switching Keeps Last Caller']),
  col(541,R(136,9),['A Channel Name Color','B Channel Name Color','A Zone Name Colour','B Zone Name Colour','Display channel type','Display time slot','Display color code','Date Display Format','Volume Bar']))
w('GPS/Ranging',O,T,col(333,R(136,6),['GPS','Get GPS Positioning','Time Zone','Ranging Interval[s]','Distance Unit','GPS Template Information']),{'GPS Template Text':(213,280),'GPS Mode':(333,336),'GPS Roaming':(333,360)})
w('VFO Scan',O,T,col(333,R(136,5),['VFO Scan Type','VFO Scan Start Freq(UHF)','VFO Scan End Freq(UHF)','VFO Scan Start Freq(VHF)','VFO Scan End Freq(VHF)']))
w('Auto repeater',O,T,col(205,R(136,14),['Auto Repeater A','Auto Repeater B','Auto Repeater(UHF)','Auto Repeater(VHF)','Repeater Check','Repeater check Interval Set','Repeater Check Reconnections','Repeater Out of Range Notify','Out of Range Notify(Times)','Auto Roaming','Auto Roaming Start Condition','Auto Roaming at Fixed Time[m]','Roaming Effect Wait[s]','Roaming Zone']),
  col(549,R(136,6),['Min Freq Of Auto Repeater(VHF)','Max Freq Of Auto Repeater(VHF)','Min Freq Of Auto Repeater(UHF)','Max Freq Of Auto Repeater(UHF)','Repeater mode','Rep Cc Limit']),{'Rep Slot PathA':(549,304),'Rep Slot PathB':(549,328)})
w('Record',O,T,{'Record Function':(333,136)})
w('Volume/Audio',O,T,col(333,R(136,4),['Maximum Volume','Digi Mic Gain','Enhanced Sound Quality','Ana Mic Gain']))

# what tells two tabs of a window apart: a piece of the picture that is always the same
CAPTION = (36, 107, 130, 135)
MARK = {'2Tone Setting': (14, 36, 432, 60), '2Tone decode': (14, 36, 432, 60),
        'GPS Roaming': (132, 114, 358, 140), 'GPS Roaming, tab ddd.ddddd': (132, 114, 358, 140)}
KEYNAMES = ['Hot Key %d' % i for i in range(1, 7)] + ['Fun Key+' + c for c in '0123456789*#'] + ['P%d' % i for i in range(1, 7)]
CELL = ('black', 'face', 'greyface', 'grey', 'marked')


def pictures(bundle):
    """{window: [pictures]} of every picture in the forms, each one once, at most about 160 for a window"""
    by, same = collections.defaultdict(list), set()
    for d in sorted(os.listdir(bundle)):
        form = os.path.join(bundle, d, 'form.tsv')
        if not os.path.isfile(form):
            continue
        with open(form, encoding='utf-8') as f:
            for line in f.read().split('\n')[1:]:
                if not line or line[0] == '#':
                    continue
                p, field, _, digest = line.split('\t')
                window, name = rd.split(field)
                if name.endswith('State Information'):
                    window += ', state'
                if (window, digest) not in same:    # the same picture can be in two folders
                    same.add((window, digest))
                    by[window].append(d + '/' + p)
    return {w: q[::len(q) // 130] if len(q) > 160 else q for w, q in by.items()}


class Pictures:
    def __init__(s, bundle):
        s.bundle, s.have = bundle, {}

    def __call__(s, name):
        if name not in s.have:
            d, p = name.split('/')
            with open(os.path.join(s.bundle, d, 'pictures', p + '.png'), 'rb') as f:
                s.have[name] = rd.Picture(f.read())
        return s.have[name]


def boxsize(pic, x0, y0):
    """goes along the frame of a box; (x1, y1)"""
    x, y = x0, y0
    while pic.px(x, y0 - 1) == rd.DARK:
        x += 1
    while pic.px(x0 - 1, y) == rd.DARK:
        y += 1
    return x, y


def ink(pic, xs, y0, y1, gap):
    """the columns that aren't plain, until there are gap plain ones behind each other"""
    a = b = None
    blank = 0
    for x in xs:
        if pic.plain(x, y0, x + 1, y1, rd.FACE):
            blank += 1
            if a is not None and blank > gap:
                break
        else:
            a = x if a is None else a
            b = x
            blank = 0
    return a, b


TICK = {(7, 1), (6, 2), (7, 2), (1, 3), (5, 3), (6, 3), (7, 3), (1, 4), (2, 4), (4, 4), (5, 4), (6, 4),
        (1, 5), (2, 5), (3, 5), (4, 5), (5, 5), (2, 6), (3, 6), (4, 6), (3, 7)}


def tick(pic, x0, y0):
    """a tick, looked up by its shape"""
    grey = [[pic.px(x0 + x, y0 + y) for x in range(9)] for y in range(9)]
    colours = {c for r in grey for c in r}
    ground = max(colours)
    dark = {(x, y) for y in range(9) for x in range(9) if grey[y][x] != ground}
    if ground in (rd.WHITE, rd.FACE) and not dark:
        return '[ ]'
    if ground in (rd.WHITE, rd.FACE) and dark == TICK and len(colours) == 2:
        return '[x]'


def arrow(pic, x0, y0, x1, y1):
    middle = {pic.px(x, y) for x in range(x1 - 13, x1 - 4) for y in range(y0 + 7, y1 - 6)}
    if middle == {rd.BLACK, rd.FACE}:
        return 'black'
    if middle == {rd.GREY, rd.FACE, rd.WHITE}:
        return 'grey'


def window_places(job):
    """the places of one window: (window, what goes into the data, ticks, arrows, report)"""
    bundle, window, names, letters, tables = job
    size, title, fields = P[window]
    get = Pictures(bundle)
    names = [q for q in names if [get(q).w, get(q).h] == list(size)]
    report, ticks, arrows = [], {}, {}
    v = {'size': list(size), 'title': title, 'fields': {}, 'marks': []}
    # title: as far as it is the same everywhere; behind it there may be --- and a number
    full = min(size[0] - 60, 300)
    end = 20
    while end < full and len({get(q).cut(end, 4, end + 1, 26) for q in names}) == 1:
        end += 1
    if end < full:
        end -= 7                        # not the first strokes of the number
    rects = [(20, 4, end, 26)]
    if size == (752, 583):
        rects.append(CAPTION)
    elif window in MARK:
        rects.append(MARK[window])
    for r in rects:
        c = collections.Counter(get(q).digest(r) for q in names)
        if len(c) > 1:                  # the same with the dotted frame of the focus round it is nothing new
            for q in names:
                k = get(q).digest(r)
                if k in c and get(q).same({'rect': r, 'is': [n for n in c if n != k]}):
                    report.append((window, 'mark with the focus', r, c.pop(k)))
        v['marks'].append({'rect': list(r), 'is': sorted(c)})
        report.append((window, 'mark', r, len(names), sorted(c.values())))
    for field, (x0, y0) in fields.items():
        have = [n for n in names if get(n).px(x0 - 1, y0 - 1) == rd.DARK]
        pic = get(have[0])
        x1, y1 = boxsize(pic, x0, y0)
        f = v['fields'][field] = {'box': [x0, y0, x1, y1]}
        if x1 - x0 == 9 and y1 - y0 == 9:
            f['kind'] = 'tick'
        elif pic.px(x1 - 17, y0 + 3) == rd.LIGHT and pic.px(x1 - 1, y0 + 3) == rd.DARK:
            f['kind'] = 'combo'
        else:
            f['kind'] = 'edit'
        c = collections.Counter(rd.Reader.frame(None, get(n), x0, y0, x1, y1) for n in have)
        f['frame'] = sorted(c)
        if len(c) > 1:
            report.append((window, field, 'FRAMES', dict(c)))
        # the label beside it
        if f['kind'] == 'tick':
            a, b = ink(pic, range(x1 + 3, min(size[0] - 8, x1 + 130)), y0 - 3, y1 + 4, 9)
            lab = a and [a, y0 - 3, b + 1, y1 + 4]
        else:
            a, b = ink(pic, range(x0 - 4, max(8, x0 - 230), -1), y0 + 1, min(y1, y0 + 18), 9)
            lab = a and [b, y0 + 1, a + 1, min(y1, y0 + 18)]
        if lab and any(lab[0] < x + 8 and x < lab[2] and lab[1] < y + 8 and y < lab[3]
                       for n, (x, y) in fields.items() if n != field):
            report.append((window, field, 'NO LABEL, there is another box beside it'))
        elif lab:
            c = collections.Counter(get(n).digest(lab) for n in have)
            if len(c) <= 3 and min(c.values()) > 1:
                f['label'] = {'rect': lab, 'is': sorted(c)}
            report.append((window, field, f['box'], f['kind'], 'label', lab, 'used' if 'label' in f else 'NOT USED', len(c)))
        else:
            report.append((window, field, f['box'], f['kind'], 'no label'))
        for n in have:
            for kind, look, store, rect in (('tick', lambda: tick(get(n), x0, y0), ticks, f['box']),
                                            ('combo', lambda: arrow(get(n), x0, y0, x1, y1), arrows, [x1 - 17, y0, x1, y1])):
                if f['kind'] == kind and get(n).digest(rect) not in store:
                    r = look()
                    if r:
                        store[get(n).digest(rect)] = r
                    else:
                        report.append(('NOT KNOWN', kind, n, field))
    if window == 'Power-on':
        v['letters'] = {'Power-on Display, line %d' % (i + 1): {'base': 14, 'align': {'free': 1}, 'boxes': [
            [325 + 16 * k, 152 + 24 * i, 338 + 16 * k, 173 + 24 * i] for k in range(14)]} for i in range(2)}
    if window == 'Prefabricated SMS':
        v['fields']['Content'].update(kind='lines', base=14, step=16)
    vs = [v]
    # tables
    if window == 'Hot Key':
        state = tables['state']
        base = {'size': v['size'], 'title': title, 'fields': {}}
        vs = [dict(base, marks=v['marks'] + [head(get, names, (22, 61, 786, 92), report)], tables=[tables['key']]),
              dict(base, marks=v['marks'] + [head(get, state[0], (22, 61, 394, 92), report)], tables=[state[1]])]
        names = names + state[0]
    if window == '2Tone decode':
        v['tables'] = [tables['2tone']]
        v['marks'].append(head(get, names, (24, 63, 608, 94), report))
    if window == 'Friend List':
        v['tables'] = [tables['friends']]
        small = [q for q in job[2] if get(q).w == 430]
        vs.append({'size': [430, 380], 'title': '', 'fields': {}, 'tables': [tables['alone']],
                   'marks': [head(get, small, (0, 0, 2, 380), report)]})
        names = names + small

    # base line of each box and where whole texts stand in it
    data = {'space': SPACE, 'colours': COLOURS, 'letters': letters, 'ticks': ticks, 'arrows': arrows, 'windows': {window: vs}}
    reader = rd.Reader(data)
    L = reader.letters
    for v in vs:
        here = [n for n in names if reader.shows(get(n), v)]
        report.append((window, 'pictures shown', len(here), 'of', len(names)))
        starts = {}
        for field, f in v['fields'].items():
            if f['kind'] == 'tick':
                continue
            if f['kind'] == 'lines':        # the box breaks its lines by itself, so none is cut at the right
                x0, y0, x1, y1 = f['box']
                y = y0 + f['base'] - 12
                have = sorted({get(n).cut(x0, y, x1, y + f['step']) for n in here})
                f['align'], n, s = learn(L, have, x1 - x0, f['step'], (2, 0, x1 - x0 - 2, f['step']), 12, rd.BOX)
                f['align']['wraps'] = 1
                report.append((window, field, f['align'], 'starts', s, 'texts', n))
                continue
            x0, y0, x1, y1 = f['box']
            x1 -= 17 if f['kind'] == 'combo' else 0
            have = sorted({get(n).cut(x0, y0, x1, y1) for n in here if reader.frame(get(n), *f['box']) in f['frame']})
            best = None
            for edge, base in ((2, 14), (2, 13), (1, 13), (1, 14)):
                r = learn(L, have, x1 - x0, y1 - y0, (edge, edge, x1 - x0 - edge, y1 - y0 - edge), base, rd.BOX)
                if best is None or r[1] > best[1]:
                    best = r + (edge, base)
            f['align'], n, starts[field], f['edge'], f['base'] = best
            report.append((window, field, 'edge', f['edge'], 'base', f['base'], f['align'], 'starts', starts[field][:4], 'texts', n))
        # boxes that showed too few different texts: like the other boxes of their kind in this window
        for kind in ('edit', 'combo'):
            of = {n: f for n, f in v['fields'].items() if f['kind'] == kind}
            c = {f['align'].get('start') for f in of.values() if f['align']}
            for name, f in of.items():
                if not f['align'] and len(c) == 1 and None not in c and all(a in c for a in starts[name]):
                    f['align'] = {'start': min(c)}
                elif not f['align'] and len(starts[name]) == 1 and starts[name][0] < 6:
                    f['align'] = {'start': starts[name][0]}
        for t in v.get('tables', []):
            for c, (x0, x1) in t['columns'].items():
                cells = set()
                for n in here:
                    for q in range(t['rows']):
                        y = t['top'] + q * t['step']
                        if y + t['height'] <= get(n).h:
                            cells.add(get(n).cut(x0, y, x1, y + t['height']))
                cl = t['clip']
                clip = (cl[0], cl[1], x1 - x0 - cl[2], t['height'] - cl[3])
                t['align'][c], n, s = learn(L, sorted(cells), x1 - x0, t['height'], clip, t['base'], t['colours'], True)
                report.append((window, c, 'base', t['base'], t['align'][c], 'starts', s[:4], 'texts', n))
    return window, vs, ticks, arrows, report


def head(get, names, rect, report):
    """the headings of a table"""
    c = collections.Counter(get(q).digest(rect) for q in names)
    report.append(('headings', rect, len(names), sorted(c.values())))
    return {'rect': list(rect), 'is': sorted(c)}


def learn(L, cuts, w, h, clip, base, colours, cell=False):
    """(align, number of texts, where they begin) from all contents of a box"""
    got = []
    keep = L.text
    for c in cuts:
        rows = [c[3 * w * y:3 * w * (y + 1)] for y in range(h)]
        spans = []
        L.text = lambda font, seen, m, n, align: spans.extend(rd.decode(font, seen, m, n, False)) or ''
        try:
            L.line(rows, base, clip, colours, {'learn': 1}, cell)
            if len(spans) == 1 and spans[0][3] is not None and spans[0][4] is not None:
                got.append((spans[0][3], spans[0][4]))
        except rd.Unsure:
            pass
        finally:
            L.text = keep
            L.known.clear()
    align = {}
    starts, sums = {a for a, b in got}, [a + b for a, b in got]
    widths = {b - a for a, b in got}
    if widths and max(widths) - min(widths) >= 2:
        if len(starts) == 1:
            align = {'start': min(starts)}
        elif max(sums) - min(sums) <= 1:
            align = {'centre': [min(sums), max(sums)], 'room': ROOM}
        else:
            align = {'mixed': [min(starts), max(starts), min(sums), max(sums)]}
    return align, len(got), sorted(starts)


ROOM = 1


def main(bundle):
    get = Pictures(bundle)
    letters = {}
    scale = {'white': 'black', 'face': 'face'}
    for ch, (name, x, base, ground, adv, left, w, top, h) in LETTERS.items():
        pic, t = get(name), COLOURS[scale[ground]]
        rows = []
        for y in range(base + top, base + top + h):
            rows.append(' '.join(''.join(str(t[i].index(v)) if v != t[i][0] else '.' for i, v in enumerate(pic.px(q, y)))
                                 for q in range(x + left, x + left + w)))
        letters[ch] = {'adv': adv, 'left': left, 'top': top, 'rows': rows}
    del get
    by = pictures(bundle)
    grid = dict(step=19, height=18, base=13, clip=[3, 1, 2, 1], colours=list(CELL), align={})
    friends = dict(top=54, step=17, height=16, rows=22, base=12, clip=[0, 0, 0, 0], rule=[344, 760, 'f0f0f0'], align={},
                   colours=['black', 'face', 'marked', 'grey'],
                   columns={'No.': [344, 395], 'Name': [396, 595], 'TG/DMR ID': [596, 675], 'Call Sign': [676, 770]})
    tables = {
        'Hot Key': {
            'key': dict(grid, top=93, rows=24, rule=[22, 460, '000000'], number=[22, 80], names=KEYNAMES, columns={
                'Mode': [81, 156], 'Menu': [157, 232], 'Call Type': [233, 308], 'Call Object': [309, 384],
                'Digi Call Type': [385, 460], 'Content': [461, 786]}, **{'number colours': ['face']}),
            'state': (by.get('Hot Key, state', []), dict(grid, top=93, rows=24, rule=[22, 393, '000000'], number=[22, 60],
                      align={}, columns={'State Information': [61, 393]}, **{'number colours': ['face']}))},
        '2Tone decode': {'2tone': dict(grid, top=95, rows=12, rule=[24, 607, '000000'], number=[24, 55], columns={
            '1st Tone Frequency[Hz]': [56, 138], '2nd Tone Frequency[Hz]': [139, 221], 'Response': [222, 368], 'Name': [369, 607]},
            **{'number colours': ['blueface']})},
        # the list of the friends in its window, and the picture of only this list, which is moved by (340, 52)
        'Friend List': {'friends': friends, 'alone': dict(friends, top=2, rule=[4, 420, 'f0f0f0'], align={}, columns={
            k: [a - 340, min(b - 340, 430)] for k, (a, b) in friends['columns'].items()})}}
    jobs = sorted(((bundle, w, by[w], letters, tables.get(w)) for w in P), key=lambda j: -len(j[2]) * len(P[j[1]][2]))
    data = {'space': SPACE, 'colours': COLOURS, 'letters': letters, 'ticks': {}, 'arrows': {}, 'windows': {}}
    with multiprocessing.Pool(3, maxtasksperchild=1) as pool:
        done = {r[0]: r for r in pool.imap_unordered(window_places, jobs, 1)}
    with open(os.path.join(HERE, 'anytone-rdt-d578uv-read-letters-make.log'), 'w', encoding='utf-8') as f:
        for w in P:
            _, data['windows'][w], ticks, arrows, report = done[w]
            data['ticks'].update(ticks)
            data['arrows'].update(arrows)
            for r in report:
                f.write(' '.join(map(str, r)) + '\n')
    with open(os.path.join(HERE, rd.DATA), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')
    print(len(letters), 'letters,', len(data['windows']), 'windows,', len(data['ticks']), 'ticks,', len(data['arrows']), 'arrows')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
