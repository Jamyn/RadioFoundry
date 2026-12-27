#!/usr/bin/env python3
"""Reads a .g77 file and writes the CSV files that the CPS exports, and windows.json with the values that only its windows show.

    python3 decoder.py FILE.g77 OUT

Made by make_decoder.py from layout.json (SHA-256 b557acf804b28be94b5f16e8189f84f86ae0f6e2aab8c135fadceda1d6364e8e). Don't edit it.
It stops with exit code 2, and writes nothing, when the file holds something that the samples behind the layout never showed.
"""
import hashlib
import json
import os
import re
import sys
from fractions import Fraction

LAYOUT = json.loads((
    '{"file_size":131072,"lists":[{"file":"Channels.csv","header":["Channel Number","Channel Name","Channel Type","Rx Frequency","Tx Frequency","Bandwidth '
    '(kHz)","Colour Code","Timeslot","Contact","TG List","DMR ID","TS1_TA_Tx","TS2_TA_Tx ID","RX Tone","TX Tone","Squelch","Power","Rx Only","Zone Skip","A'
    'll Skip","TOT","VOX","No Beep","No Eco","APRS","Latitude","Longitude","Use Location"],"record_size":56,"blocks":[{"first":1,"count":128,"position":142'
    '24},{"first":129,"count":128,"position":45504},{"first":257,"count":128,"position":52688},{"first":385,"count":128,"position":59872},{"first":513,"cou'
    'nt":128,"position":67056},{"first":641,"count":128,"position":74240},{"first":769,"count":128,"position":81424},{"first":897,"count":128,"position":88'
    '608}],"records":1024,"number_column":"Channel Number","empty_cells_behind":0,"used_mark":{"kind":"bit","bits_from":[{"first":1,"count":128,"position":'
    '14208,"bit":0},{"first":129,"count":128,"position":45488,"bit":0},{"first":257,"count":128,"position":52672,"bit":0},{"first":385,"count":128,"positio'
    'n":59856,"bit":0},{"first":513,"count":128,"position":67040,"bit":0},{"first":641,"count":128,"position":74224,"bit":0},{"first":769,"count":128,"posi'
    'tion":81408,"bit":0},{"first":897,"count":128,"position":88592,"bit":0}],"bit_step":1,"high_bit_first":false,"used":1,"grade":"Shown"},"fields":[{"nam'
    'e":"Channel Name","columns":["Channel Name"],"offset":0,"position":14224,"encoding":"text","size":16,"end_marks":[255],"control_characters_seen":[22],'
    '"shown_as":[{"code":44,"value":"."}],"grade":"Partly shown","tab":"numbers","code_page":"gb2312","code_pages_to_agree":["gb2312","gbk","gb18030"]},{"n'
    'ame":"Channel Type","columns":["Channel Type"],"offset":24,"position":14248,"encoding":"table","size":1,"mask":3,"codes":[{"code":0,"value":"Analogue"'
    '},{"code":1,"value":"Digital"},{"code":2,"value":"Analogue"},{"code":3,"value":"Analogue"}],"grade":"Shown","tab":"never"},{"name":"Rx Frequency","col'
    'umns":["Rx Frequency"],"offset":16,"position":14240,"encoding":"bcd","size":4,"order":"little","classes":[{"shape":"#","raw_min":8000000,"raw_max":564'
    '00000,"scale":"1/100000","offset":"0","write":{"min_digits":1,"decimals":5,"fixed_decimals":true}}],"grade":"Shown","tab":"always"},{"name":"Tx Freque'
    'ncy","columns":["Tx Frequency"],"offset":20,"position":14244,"encoding":"bcd","size":4,"order":"little","classes":[{"shape":"#","raw_min":8000000,"raw'
    '_max":56400000,"scale":"1/100000","offset":"0","write":{"min_digits":1,"decimals":5,"fixed_decimals":true}}],"grade":"Shown","tab":"always"},{"name":"'
    'Bandwidth (kHz)","columns":["Bandwidth (kHz)"],"offset":51,"position":14275,"encoding":"table","size":1,"mask":2,"codes":[{"code":0,"value":"12.5"},{"'
    'code":2,"value":"25"}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Digital"}},{"name":"Colour Code","columns":["Colou'
    'r Code"],"offset":44,"position":14268,"encoding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw_min":0,"raw_max":15,"scale":"1","offset'
    '":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Analo'
    'gue"}},{"name":"Timeslot","columns":["Timeslot"],"offset":49,"position":14273,"encoding":"table","size":1,"mask":64,"codes":[{"code":0,"value":"1"},{"'
    'code":64,"value":"2"}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Analogue"}},{"name":"Contact","columns":["Contact"'
    '],"offset":46,"position":14270,"encoding":"uint","size":2,"order":"little","ref":"Contacts.csv","classes":[{"shape":"None","raw":0},{"shape":"@ref","r'
    'aw_min":1,"raw_max":1024,"scale":"1","offset":"0"}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Analogue"}},{"name":"'
    'TG List","columns":["TG List"],"offset":43,"position":14267,"encoding":"uint","size":1,"order":"little","ref":"TG_Lists.csv","classes":[{"shape":"None'
    '","raw":0},{"shape":"@ref","raw_min":1,"raw_max":76,"scale":"1","offset":"0"}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","va'
    'lue":"Analogue"}},{"name":"DMR ID","columns":["DMR ID"],"offset":39,"position":14263,"encoding":"uint","size":3,"order":"big","switch":{"offset":38,"b'
    'it":7},"classes":[{"shape":"#","raw_min":1,"raw_max":16777215,"scale":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}},{"'
    'shape":"None","switch":0}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Analogue"}},{"name":"TS1_TA_Tx","columns":["TS'
    '1_TA_Tx"],"offset":48,"position":14272,"encoding":"table","size":1,"mask":3,"codes":[{"code":0,"value":"Off"},{"code":1,"value":"APRS"},{"code":2,"val'
    'ue":"Text"},{"code":3,"value":"APRS+Text"}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Analogue"}},{"name":"TS2_TA_T'
    'x ID","columns":["TS2_TA_Tx ID"],"offset":48,"position":14272,"encoding":"table","size":1,"mask":12,"codes":[{"code":0,"value":"Off"},{"code":4,"value'
    '":"APRS"},{"code":8,"value":"Text"},{"code":12,"value":"APRS+Text"}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Anal'
    'ogue"}},{"name":"RX Tone","columns":["RX Tone"],"offset":32,"position":14256,"encoding":"bcd","size":2,"order":"little","top_bits_apart":2,"classes":['
    '{"shape":"None","raw":65535},{"shape":"D#N","raw_min":23,"raw_max":754,"top_bits":2,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fix'
    'ed_decimals":true}},{"shape":"D#I","raw_min":23,"raw_max":754,"top_bits":3,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fixed_decima'
    'ls":true}},{"shape":"#","raw_min":670,"raw_max":2541,"top_bits":0,"scale":"1/10","offset":"0","write":{"min_digits":1,"decimals":1,"fixed_decimals":tr'
    'ue}}],"grade":"Shown","tab":"never","blank_when":{"column":"Channel Type","value":"Digital"}},{"name":"TX Tone","columns":["TX Tone"],"offset":34,"pos'
    'ition":14258,"encoding":"bcd","size":2,"order":"little","top_bits_apart":2,"classes":[{"shape":"None","raw":65535},{"shape":"#","raw_min":670,"raw_max'
    '":2541,"top_bits":0,"scale":"1/10","offset":"0","write":{"min_digits":1,"decimals":1,"fixed_decimals":true}},{"shape":"D#N","raw_min":23,"raw_max":754'
    ',"top_bits":2,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fixed_decimals":true}},{"shape":"D#I","raw_min":23,"raw_max":754,"top_bit'
    's":3,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fixed_decimals":true}}],"grade":"Shown","tab":"never","blank_when":{"column":"Chan'
    'nel Type","value":"Digital"}},{"name":"Squelch","columns":["Squelch"],"offset":55,"position":14279,"encoding":"table","size":1,"mask":31,"codes":[{"co'
    'de":0,"value":"Disabled"},{"code":1,"value":"Open"},{"code":2,"value":"5%"},{"code":3,"value":"10%"},{"code":4,"value":"15%"},{"code":5,"value":"20%"}'
    ',{"code":6,"value":"25%"},{"code":7,"value":"30%"},{"code":8,"value":"35%"},{"code":9,"value":"40%"},{"code":10,"value":"45%"},{"code":11,"value":"50%'
    '"},{"code":12,"value":"55%"},{"code":13,"value":"60%"},{"code":14,"value":"65%"},{"code":15,"value":"70%"},{"code":16,"value":"75%"},{"code":17,"value'
    '":"80%"},{"code":18,"value":"85%"},{"code":19,"value":"90%"},{"code":20,"value":"95%"},{"code":21,"value":"Closed"}],"grade":"Shown","tab":"never","bl'
    'ank_when":{"column":"Channel Type","value":"Digital"}},{"name":"Power","columns":["Power"],"offset":25,"position":14249,"encoding":"table","size":1,"m'
    'ask":15,"codes":[{"code":0,"value":"Master"},{"code":1,"value":"P1"},{"code":2,"value":"P2"},{"code":3,"value":"P3"},{"code":4,"value":"P4"},{"code":5'
    ',"value":"P5"},{"code":6,"value":"P6"},{"code":7,"value":"P7"},{"code":8,"value":"P8"},{"code":9,"value":"P9"},{"code":10,"value":"-W+"}],"grade":"Sho'
    'wn","tab":"never"},{"name":"Rx Only","columns":["Rx Only"],"offset":51,"position":14275,"encoding":"table","size":1,"mask":4,"codes":[{"code":0,"value'
    '":"No"},{"code":4,"value":"Yes"}],"grade":"Shown","tab":"never"},{"name":"Zone Skip","columns":["Zone Skip"],"offset":51,"position":14275,"encoding":"'
    'table","size":1,"mask":32,"codes":[{"code":0,"value":"No"},{"code":32,"value":"Yes"}],"grade":"Shown","tab":"never"},{"name":"All Skip","columns":["Al'
    'l Skip"],"offset":51,"position":14275,"encoding":"table","size":1,"mask":16,"codes":[{"code":0,"value":"No"},{"code":16,"value":"Yes"}],"grade":"Shown'
    '","tab":"never"},{"name":"TOT","columns":["TOT"],"offset":27,"position":14251,"encoding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw'
    '_min":0,"raw_max":33,"scale":"15","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Shown","tab":"never"},{"name":"V'
    'OX","columns":["VOX"],"offset":51,"position":14275,"encoding":"table","size":1,"mask":64,"codes":[{"code":0,"value":"Off"},{"code":64,"value":"On"}],"'
    'grade":"Shown","tab":"never"},{"name":"No Beep","columns":["No Beep"],"offset":38,"position":14262,"encoding":"table","size":1,"mask":64,"codes":[{"co'
    'de":0,"value":"No"},{"code":64,"value":"Yes"}],"grade":"Shown","tab":"never"},{"name":"No Eco","columns":["No Eco"],"offset":38,"position":14262,"enco'
    'ding":"table","size":1,"mask":32,"codes":[{"code":0,"value":"No"},{"code":32,"value":"Yes"}],"grade":"Shown","tab":"never"},{"name":"APRS","columns":['
    '"APRS"],"offset":45,"position":14269,"encoding":"uint","size":1,"order":"little","ref":"APRS.csv","classes":[{"shape":"None","raw":0},{"shape":"@ref",'
    '"raw_min":1,"raw_max":8,"scale":"1","offset":"0"}],"grade":"Shown","tab":"never"},{"name":"Latitude","columns":["Latitude"],"offset":26,"position":142'
    '50,"encoding":"bits","limit":900001,"weights":[{"offset":26,"bit":0,"weight":1},{"offset":26,"bit":1,"weight":2},{"offset":26,"bit":2,"weight":4},{"of'
    'fset":26,"bit":3,"weight":8},{"offset":26,"bit":4,"weight":16},{"offset":26,"bit":5,"weight":32},{"offset":26,"bit":6,"weight":64},{"offset":26,"bit":'
    '7,"weight":128},{"offset":28,"bit":0,"weight":256},{"offset":28,"bit":1,"weight":512},{"offset":28,"bit":2,"weight":1024},{"offset":28,"bit":3,"weight'
    '":2048},{"offset":28,"bit":4,"weight":4096},{"offset":28,"bit":5,"weight":8192},{"offset":28,"bit":7,"weight":10000},{"offset":29,"bit":0,"weight":200'
    '00},{"offset":29,"bit":1,"weight":40000},{"offset":29,"bit":2,"weight":80000},{"offset":29,"bit":3,"weight":160000},{"offset":29,"bit":4,"weight":3200'
    '00},{"offset":29,"bit":5,"weight":640000}],"unit":"1/10000","sign":{"offset":29,"bit":7},"write":{"min_digits":1,"decimals":4,"fixed_decimals":false},'
    '"grade":"Shown","tab":"never"},{"name":"Longitude","columns":["Longitude"],"offset":30,"position":14254,"encoding":"bits","limit":1800001,"weights":[{'
    '"offset":30,"bit":0,"weight":1},{"offset":30,"bit":1,"weight":2},{"offset":30,"bit":2,"weight":4},{"offset":30,"bit":3,"weight":8},{"offset":30,"bit":'
    '4,"weight":16},{"offset":30,"bit":5,"weight":32},{"offset":30,"bit":6,"weight":64},{"offset":30,"bit":7,"weight":128},{"offset":31,"bit":0,"weight":25'
    '6},{"offset":31,"bit":1,"weight":512},{"offset":31,"bit":2,"weight":1024},{"offset":31,"bit":3,"weight":2048},{"offset":31,"bit":4,"weight":4096},{"of'
    'fset":31,"bit":5,"weight":8192},{"offset":31,"bit":7,"weight":10000},{"offset":36,"bit":0,"weight":20000},{"offset":36,"bit":1,"weight":40000},{"offse'
    't":36,"bit":2,"weight":80000},{"offset":36,"bit":3,"weight":160000},{"offset":36,"bit":4,"weight":320000},{"offset":36,"bit":5,"weight":640000},{"offs'
    'et":36,"bit":6,"weight":1280000}],"unit":"1/10000","sign":{"offset":36,"bit":7},"write":{"min_digits":1,"decimals":4,"fixed_decimals":false},"grade":"'
    'Shown","tab":"never"},{"name":"Use Location","columns":["Use Location"],"offset":38,"position":14262,"encoding":"table","size":1,"mask":8,"codes":[{"c'
    'ode":0,"value":"No"},{"code":8,"value":"Yes"}],"grade":"Shown","tab":"never"},{"name":"Mode","window":"Channel window","offset":24,"position":14248,"e'
    'ncoding":"table","size":1,"mask":3,"codes":[{"code":0,"value":"Analog"},{"code":1,"value":"Digital"},{"code":2,"value":"FM Broadcast"},{"code":3,"valu'
    'e":"AM"}],"grade":"Shown"},{"name":"Force DMO","window":"Channel window","offset":38,"position":14262,"encoding":"table","size":1,"mask":4,"codes":[{"'
    'code":0,"value":"off"},{"code":4,"value":"on"}],"only_in_modes":["Digital"],"grade":"Partly shown"}],"not_explained":[{"offset":24,"mask":252,"values_'
    'in_used_records":[0],"other_values":"refused"},{"offset":25,"mask":240,"values_in_used_records":[0],"other_values":"refused"},{"offset":28,"mask":64,"'
    'values_in_used_records":[0],"other_values":"refused"},{"offset":29,"mask":64,"values_in_used_records":[0],"other_values":"refused"},{"offset":31,"mask'
    '":64,"values_in_used_records":[0],"other_values":"refused"},{"offset":37,"mask":255,"values_in_used_records":[0],"other_values":"refused"},{"offset":3'
    '8,"mask":19,"values_in_used_records":[0],"other_values":"refused"},{"offset":42,"mask":255,"values_in_used_records":[0,1],"other_values":"accepted"},{'
    '"offset":48,"mask":240,"values_in_used_records":[0],"other_values":"refused"},{"offset":49,"mask":191,"values_in_used_records":[0],"other_values":"ref'
    'used"},{"offset":50,"mask":255,"values_in_used_records":[0],"other_values":"refused"},{"offset":51,"mask":137,"values_in_used_records":[0,129],"other_'
    'values":"refused"},{"offset":52,"mask":255,"values_in_used_records":[0],"other_values":"refused"},{"offset":53,"mask":255,"values_in_used_records":[0]'
    ',"other_values":"refused"},{"offset":54,"mask":255,"values_in_used_records":[0],"other_values":"refused"},{"offset":55,"mask":224,"values_in_used_reco'
    'rds":[0],"other_values":"refused"}]},{"file":"Contacts.csv","header":["Contact Name","ID","ID Type","TS Override"],"record_size":24,"blocks":[{"first"'
    ':1,"count":1024,"position":95776}],"records":1024,"number_column":null,"empty_cells_behind":0,"used_mark":{"kind":"byte","position":95776,"step":24,"u'
    'nused_value":255,"grade":"Shown"},"fields":[{"name":"Contact Name","columns":["Contact Name"],"offset":0,"position":95776,"encoding":"text","size":16,'
    '"end_marks":[255],"control_characters_seen":[22],"shown_as":[{"code":44,"value":"."}],"grade":"Partly shown","tab":"numbers","code_page":"latin-1","co'
    'de_pages_to_agree":["latin-1","cp1250","cp1252"]},{"name":"ID","columns":["ID"],"offset":16,"position":95792,"encoding":"bcd","size":4,"order":"big","'
    'classes":[{"shape":"#","raw_min":1,"raw_max":99999999,"scale":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"'
    'Partly shown","tab":"never"},{"name":"ID Type","columns":["ID Type"],"offset":20,"position":95796,"encoding":"table","size":1,"mask":3,"codes":[{"code'
    '":0,"value":"Group"},{"code":1,"value":"Private"},{"code":2,"value":"AllCall"}],"grade":"Shown","tab":"never"},{"name":"TS Override","columns":["TS Ov'
    'erride"],"offset":23,"position":95799,"encoding":"table","size":1,"mask":3,"codes":[{"code":0,"value":"1"},{"code":1,"value":"Disabled"},{"code":2,"va'
    'lue":"2"}],"grade":"Shown","tab":"never"}],"not_explained":[{"offset":20,"mask":252,"values_in_used_records":[0],"other_values":"refused"},{"offset":2'
    '1,"mask":255,"values_in_used_records":[0,1],"other_values":"accepted"},{"offset":22,"mask":255,"values_in_used_records":[0],"other_values":"accepted"}'
    ',{"offset":23,"mask":252,"values_in_used_records":[0],"other_values":"refused"}]},{"file":"TG_Lists.csv","header":["TG List Name","Contact1","Contact2'
    '","Contact3","Contact4","Contact5","Contact6","Contact7","Contact8","Contact9","Contact10","Contact11","Contact12","Contact13","Contact14","Contact15"'
    ',"Contact16","Contact17","Contact18","Contact19","Contact20","Contact21","Contact22","Contact23","Contact24","Contact25","Contact26","Contact27","Cont'
    'act28","Contact29","Contact30","Contact31","Contact32"],"record_size":80,"blocks":[{"first":1,"count":76,"position":120480}],"records":76,"number_colu'
    'mn":null,"empty_cells_behind":0,"used_mark":{"kind":"byte","position":120352,"step":1,"unused_value":0,"members":{"value":"1 * mark -1","factor":1,"of'
    'fset":-1,"seen":"0-32"},"grade":"Shown"},"fields":[{"name":"TG List Name","columns":["TG List Name"],"offset":0,"position":120480,"encoding":"text","s'
    'ize":16,"end_marks":[0,255],"control_characters_seen":[22],"shown_as":[{"code":44,"value":"."}],"grade":"Partly shown","tab":"numbers","code_page":"la'
    'tin-1","code_pages_to_agree":["latin-1","cp1250","cp1252"]},{"name":"Contact1-32","columns":["Contact1","Contact2","Contact3","Contact4","Contact5","C'
    'ontact6","Contact7","Contact8","Contact9","Contact10","Contact11","Contact12","Contact13","Contact14","Contact15","Contact16","Contact17","Contact18",'
    '"Contact19","Contact20","Contact21","Contact22","Contact23","Contact24","Contact25","Contact26","Contact27","Contact28","Contact29","Contact30","Conta'
    'ct31","Contact32"],"offset":16,"position":120496,"encoding":"array","size":2,"order":"little","step":2,"count":32,"empty":0,"ref":"Contacts.csv","raw_'
    'max":1024,"grade":"Shown","tab":"never"}],"not_explained":[]},{"file":"Zones.csv","header":["Zone Name","Channel1","Channel2","Channel3","Channel4","C'
    'hannel5","Channel6","Channel7","Channel8","Channel9","Channel10","Channel11","Channel12","Channel13","Channel14","Channel15","Channel16","Channel17","'
    'Channel18","Channel19","Channel20","Channel21","Channel22","Channel23","Channel24","Channel25","Channel26","Channel27","Channel28","Channel29","Channe'
    'l30","Channel31","Channel32","Channel33","Channel34","Channel35","Channel36","Channel37","Channel38","Channel39","Channel40","Channel41","Channel42","'
    'Channel43","Channel44","Channel45","Channel46","Channel47","Channel48","Channel49","Channel50","Channel51","Channel52","Channel53","Channel54","Channe'
    'l55","Channel56","Channel57","Channel58","Channel59","Channel60","Channel61","Channel62","Channel63","Channel64","Channel65","Channel66","Channel67","'
    'Channel68","Channel69","Channel70","Channel71","Channel72","Channel73","Channel74","Channel75","Channel76","Channel77","Channel78","Channel79","Channe'
    'l80"],"record_size":176,"blocks":[{"first":1,"count":68,"position":32816}],"records":68,"number_column":null,"empty_cells_behind":0,"used_mark":{"kind'
    '":"bit","bits_from":[{"first":1,"count":68,"position":32784,"bit":0}],"bit_step":1,"high_bit_first":false,"used":1,"grade":"Partly shown"},"fields":[{'
    '"name":"Zone Name","columns":["Zone Name"],"offset":0,"position":32816,"encoding":"text","size":16,"end_marks":[255],"control_characters_seen":[22],"s'
    'hown_as":[{"code":44,"value":"."}],"grade":"Partly shown","tab":"numbers","code_page":"latin-1","code_pages_to_agree":["latin-1","cp1250","cp1252"]},{'
    '"name":"Channel1-80","columns":["Channel1","Channel2","Channel3","Channel4","Channel5","Channel6","Channel7","Channel8","Channel9","Channel10","Channe'
    'l11","Channel12","Channel13","Channel14","Channel15","Channel16","Channel17","Channel18","Channel19","Channel20","Channel21","Channel22","Channel23","'
    'Channel24","Channel25","Channel26","Channel27","Channel28","Channel29","Channel30","Channel31","Channel32","Channel33","Channel34","Channel35","Channe'
    'l36","Channel37","Channel38","Channel39","Channel40","Channel41","Channel42","Channel43","Channel44","Channel45","Channel46","Channel47","Channel48","'
    'Channel49","Channel50","Channel51","Channel52","Channel53","Channel54","Channel55","Channel56","Channel57","Channel58","Channel59","Channel60","Channe'
    'l61","Channel62","Channel63","Channel64","Channel65","Channel66","Channel67","Channel68","Channel69","Channel70","Channel71","Channel72","Channel73","'
    'Channel74","Channel75","Channel76","Channel77","Channel78","Channel79","Channel80"],"offset":16,"position":32832,"encoding":"array","size":2,"order":"'
    'little","step":2,"count":80,"empty":0,"ref":"Channels.csv","raw_max":1024,"grade":"Shown","tab":"never"}],"not_explained":[]},{"file":"DTMF.csv","head'
    'er":["Contact Name","Code"],"record_size":32,"blocks":[{"first":1,"count":63,"position":12168}],"records":63,"number_column":null,"empty_cells_behind"'
    ':0,"used_mark":{"kind":"byte","position":12168,"step":32,"unused_value":255,"grade":"Shown"},"fields":[{"name":"Contact Name","columns":["Contact Name'
    '"],"offset":0,"position":12168,"encoding":"text","size":16,"end_marks":[255],"control_characters_seen":[22],"shown_as":[{"code":44,"value":"."}],"grad'
    'e":"Partly shown","tab":"numbers","code_page":"latin-1","code_pages_to_agree":["latin-1","cp1250","cp1252"]},{"name":"Code","columns":["Code"],"offset'
    '":16,"position":12184,"encoding":"text","size":16,"end_marks":[255],"characters":[{"code":0,"value":"0"},{"code":1,"value":"1"},{"code":2,"value":"2"}'
    ',{"code":3,"value":"3"},{"code":4,"value":"4"},{"code":5,"value":"5"},{"code":6,"value":"6"},{"code":7,"value":"7"},{"code":8,"value":"8"},{"code":9,"'
    'value":"9"},{"code":10,"value":"A"},{"code":11,"value":"B"},{"code":12,"value":"C"},{"code":13,"value":"D"},{"code":14,"value":"*"},{"code":15,"value"'
    ':"#"}],"grade":"Shown","tab":"numbers"}],"not_explained":[]},{"file":"APRS.csv","header":["APRS config Name","SSID","Via1","Via1 SSID","Via2","Via2 SS'
    'ID","Icon table","Icon","Comment text","Ambiguity","Use position","Latitude","Longitude","TX Frequency","Transmit QSY","Baud rate setting"],"record_si'
    'ze":64,"blocks":[{"first":1,"count":8,"position":5512}],"records":8,"number_column":null,"empty_cells_behind":1,"used_mark":{"kind":"byte","position":'
    '5512,"step":64,"unused_value":255,"grade":"Shown"},"fields":[{"name":"APRS config Name","columns":["APRS config Name"],"offset":0,"position":5512,"enc'
    'oding":"text","size":8,"end_marks":[255],"grade":"Partly shown","tab":"never","code_page":"gb2312","code_page_extra":[{"code":128,"value":"\\u20ac"}],"'
    'code_pages_to_agree":["gb2312","gbk","gb18030"]},{"name":"SSID","columns":["SSID"],"offset":8,"position":5520,"encoding":"uint","size":1,"order":"litt'
    'le","classes":[{"shape":"#","raw_min":0,"raw_max":15,"scale":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"S'
    'hown","tab":"never"},{"name":"Via1","columns":["Via1"],"offset":15,"position":5527,"encoding":"text","size":6,"end_marks":[0],"grade":"Partly shown","'
    'tab":"never","code_page":"gb2312","code_page_extra":[{"code":128,"value":"\\u20ac"}],"code_pages_to_agree":["gb2312","gbk","gb18030"]},{"name":"Via2","'
    'columns":["Via2"],"offset":22,"position":5534,"encoding":"text","size":6,"end_marks":[0],"grade":"Partly shown","tab":"never","code_page":"gb2312","co'
    'de_page_extra":[{"code":128,"value":"\\u20ac"}],"code_pages_to_agree":["gb2312","gbk","gb18030"]},{"name":"Via1 SSID","columns":["Via1 SSID"],"offset":'
    '21,"position":5533,"encoding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw_min":0,"raw_max":15,"scale":"1","offset":"0","write":{"min'
    '_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Shown","tab":"never"},{"name":"Via2 SSID","columns":["Via2 SSID"],"offset":28,"position":554'
    '0,"encoding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw_min":0,"raw_max":15,"scale":"1","offset":"0","write":{"min_digits":1,"decim'
    'als":0,"fixed_decimals":true}}],"grade":"Shown","tab":"never"},{"name":"Icon table","columns":["Icon table"],"offset":29,"position":5541,"encoding":"t'
    'able","size":1,"mask":1,"codes":[{"code":0,"value":"0"},{"code":1,"value":"1"}],"grade":"Partly shown","tab":"never"},{"name":"Icon","columns":["Icon"'
    '],"offset":30,"position":5542,"encoding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw_min":0,"raw_max":93,"scale":"1","offset":"0","w'
    'rite":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Shown","tab":"never"},{"name":"Comment text","columns":["Comment text"],"offset":'
    '31,"position":5543,"encoding":"text","size":24,"end_marks":[0],"grade":"Partly shown","tab":"never","code_page":"gb2312","code_page_extra":[{"code":12'
    '8,"value":"\\u20ac"}],"code_pages_to_agree":["gb2312","gbk","gb18030"]},{"name":"Ambiguity","columns":["Ambiguity"],"offset":61,"position":5573,"encodi'
    'ng":"bits","limit":7,"weights":[{"offset":61,"bit":5,"weight":1},{"offset":61,"bit":6,"weight":2},{"offset":61,"bit":7,"weight":4}],"unit":"1","write"'
    ':{"min_digits":1,"decimals":0,"fixed_decimals":true},"grade":"Shown","tab":"never"},{"name":"Use position","columns":["Use position"],"offset":61,"pos'
    'ition":5573,"encoding":"table","size":1,"mask":2,"codes":[{"code":0,"value":"False"},{"code":2,"value":"True"}],"grade":"Partly shown","tab":"never"},'
    '{"name":"Latitude","columns":["Latitude"],"offset":9,"position":5521,"encoding":"bits","limit":900000,"weights":[{"offset":9,"bit":0,"weight":1},{"off'
    'set":9,"bit":1,"weight":2},{"offset":9,"bit":2,"weight":4},{"offset":9,"bit":3,"weight":8},{"offset":9,"bit":4,"weight":16},{"offset":9,"bit":5,"weigh'
    't":32},{"offset":9,"bit":6,"weight":64},{"offset":9,"bit":7,"weight":128},{"offset":10,"bit":0,"weight":256},{"offset":10,"bit":1,"weight":512},{"offs'
    'et":10,"bit":2,"weight":1024},{"offset":10,"bit":3,"weight":2048},{"offset":10,"bit":4,"weight":4096},{"offset":10,"bit":5,"weight":8192},{"offset":10'
    ',"bit":7,"weight":10000},{"offset":11,"bit":0,"weight":20000},{"offset":11,"bit":1,"weight":40000},{"offset":11,"bit":2,"weight":80000},{"offset":11,"'
    'bit":3,"weight":160000},{"offset":11,"bit":4,"weight":320000},{"offset":11,"bit":5,"weight":640000}],"unit":"1/10000","sign":{"offset":11,"bit":7},"wr'
    'ite":{"min_digits":1,"decimals":4,"fixed_decimals":false},"grade":"Shown","tab":"never"},{"name":"Longitude","columns":["Longitude"],"offset":12,"posi'
    'tion":5524,"encoding":"bits","limit":1800000,"weights":[{"offset":12,"bit":0,"weight":1},{"offset":12,"bit":1,"weight":2},{"offset":12,"bit":2,"weight'
    '":4},{"offset":12,"bit":3,"weight":8},{"offset":12,"bit":4,"weight":16},{"offset":12,"bit":5,"weight":32},{"offset":12,"bit":6,"weight":64},{"offset":'
    '12,"bit":7,"weight":128},{"offset":13,"bit":0,"weight":256},{"offset":13,"bit":1,"weight":512},{"offset":13,"bit":2,"weight":1024},{"offset":13,"bit":'
    '3,"weight":2048},{"offset":13,"bit":4,"weight":4096},{"offset":13,"bit":5,"weight":8192},{"offset":13,"bit":7,"weight":10000},{"offset":14,"bit":0,"we'
    'ight":20000},{"offset":14,"bit":1,"weight":40000},{"offset":14,"bit":2,"weight":80000},{"offset":14,"bit":3,"weight":160000},{"offset":14,"bit":4,"wei'
    'ght":320000},{"offset":14,"bit":5,"weight":640000},{"offset":14,"bit":6,"weight":1280000}],"unit":"1/10000","sign":{"offset":14,"bit":7},"write":{"min'
    '_digits":1,"decimals":4,"fixed_decimals":false},"grade":"Shown","tab":"never"},{"name":"TX Frequency","columns":["TX Frequency"],"offset":55,"position'
    '":5567,"encoding":"uint","size":4,"order":"little","classes":[{"shape":"","raw":0},{"shape":"#","raw_min":8000000,"raw_max":56400000,"scale":"1/100000'
    '","offset":"0","write":{"min_digits":1,"decimals":5,"fixed_decimals":true}}],"grade":"Shown","tab":"never"},{"name":"Transmit QSY","columns":["Transmi'
    't QSY"],"offset":61,"position":5573,"encoding":"table","size":1,"mask":4,"codes":[{"code":0,"value":"False"},{"code":4,"value":"True"}],"grade":"Shown'
    '","tab":"never"},{"name":"Baud rate setting","columns":["Baud rate setting"],"offset":61,"position":5573,"encoding":"table","size":1,"mask":1,"codes":'
    '[{"code":0,"value":"0"},{"code":1,"value":"1"}],"grade":"Shown","tab":"never"},{"name":"Beaconing Silently","window":"APRS>","offset":61,"position":55'
    '73,"encoding":"table","size":1,"mask":8,"codes":[{"code":0,"value":"off"},{"code":8,"value":"on"}],"grade":"Partly shown"}],"not_explained":[{"offset"'
    ':10,"mask":64,"values_in_used_records":[0],"other_values":"refused"},{"offset":11,"mask":64,"values_in_used_records":[0],"other_values":"refused"},{"o'
    'ffset":13,"mask":64,"values_in_used_records":[0],"other_values":"refused"},{"offset":29,"mask":254,"values_in_used_records":[0],"other_values":"refuse'
    'd"},{"offset":59,"mask":255,"values_in_used_records":[0],"other_values":"refused"},{"offset":60,"mask":255,"values_in_used_records":[0],"other_values"'
    ':"refused"},{"offset":61,"mask":16,"values_in_used_records":[0],"other_values":"refused"},{"offset":62,"mask":255,"values_in_used_records":[83],"other'
    '_values":"accepted"},{"offset":63,"mask":255,"values_in_used_records":[65],"other_values":"accepted"}]}],"windows":[{"window":"Setting>DMR ID and call'
    'sign","name":"DMR ID","position":232,"encoding":"bcd","size":4,"order":"big","classes":[{"shape":"#","raw_min":1,"raw_max":99999999,"scale":"1","offse'
    't":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>DMR ID and callsign","name":"Callsign"'
    ',"position":224,"encoding":"text","size":8,"end_marks":[255],"grade":"Partly shown"},{"window":"Setting>Boot screen","name":"Display mode","position":'
    '29976,"encoding":"table","size":1,"mask":1,"codes":[{"code":0,"value":"Picture"},{"code":1,"value":"Text"}],"grade":"Shown"},{"window":"Setting>Boot s'
    'creen","name":"Line 1","position":30016,"encoding":"text","size":16,"end_marks":[255],"grade":"Partly shown"},{"window":"Setting>Boot screen","name":"'
    'Line 2","position":30032,"encoding":"text","size":16,"end_marks":[255],"grade":"Partly shown"},{"window":"Setting>Boot screen","name":"Power On Passwo'
    'rd Enable","position":29977,"encoding":"table","size":1,"mask":1,"codes":[{"code":0,"value":"off"},{"code":1,"value":"on"}],"grade":"Shown"},{"window"'
    ':"Setting>Boot screen","name":"Power On Password","position":29980,"encoding":"bcd","size":3,"order":"big","classes":[{"shape":"#","raw_min":0,"raw_ma'
    'x":999999,"scale":"1","offset":"0","write":{"min_digits":6,"decimals":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>Band limit'
    's","name":"VHF band limits [MHz]","position":132,"encoding":"bcd","size":2,"order":"little","classes":[{"shape":"#","raw_min":136,"raw_max":144,"scale'
    '":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>Band limits","name":"VHF b'
    'and limits [MHz] (2)","position":134,"encoding":"bcd","size":2,"order":"little","classes":[{"shape":"#","raw_min":148,"raw_max":174,"scale":"1","offse'
    't":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>Band limits","name":"UHF band limits ['
    'MHz]","position":128,"encoding":"bcd","size":2,"order":"little","classes":[{"shape":"#","raw_min":400,"raw_max":430,"scale":"1","offset":"0","write":{'
    '"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>Band limits","name":"UHF band limits [MHz] (2)","posit'
    'ion":130,"encoding":"bcd","size":2,"order":"little","classes":[{"shape":"#","raw_min":440,"raw_max":470,"scale":"1","offset":"0","write":{"min_digits"'
    ':1,"decimals":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>DTMF Settings","name":"First Digit Delay [ms]","position":5234,"en'
    'coding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw_min":1,"raw_max":10,"scale":"100","offset":"0","write":{"min_digits":1,"decimals'
    '":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>DTMF Settings","name":"First Digit Duration [ms]","position":5235,"encoding":"'
    'uint","size":1,"order":"little","classes":[{"shape":"#","raw_min":0,"raw_max":10,"scale":"100","offset":"0","write":{"min_digits":1,"decimals":0,"fixe'
    'd_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>DTMF Settings","name":"*# Duration [ms]","position":5236,"encoding":"uint","size":1,"or'
    'der":"little","classes":[{"shape":"#","raw_min":0,"raw_max":10,"scale":"100","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}'
    '],"grade":"Partly shown"},{"window":"Setting>DTMF Settings","name":"DTMF Tail [ms]","position":5238,"encoding":"uint","size":1,"order":"little","class'
    'es":[{"shape":"#","raw_min":0,"raw_max":10,"scale":"100","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Partly sh'
    'own"},{"window":"Setting>DTMF Settings","name":"DTMF Rate","position":5237,"encoding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw_mi'
    'n":1,"raw_max":10,"scale":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"grade":"Partly shown"},{"window":"Setting>VF'
    'Os>VFO A","name":"Rx Freq [MHz]","position":30112,"encoding":"bcd","size":4,"order":"little","classes":[{"shape":"#","raw_min":8000000,"raw_max":56400'
    '000,"scale":"1/100000","offset":"0","write":{"min_digits":1,"decimals":5,"fixed_decimals":true}}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","nam'
    'e":"Tx Freq [MHz]","position":30116,"encoding":"bcd","size":4,"order":"little","classes":[{"shape":"#","raw_min":8000000,"raw_max":56400000,"scale":"1'
    '/100000","offset":"0","write":{"min_digits":1,"decimals":5,"fixed_decimals":true}}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","name":"Offset Ste'
    'p","position":30150,"encoding":"table","size":1,"mask":112,"codes":[{"code":0,"value":"2.5"},{"code":16,"value":"5"},{"code":32,"value":"6.25"},{"code'
    '":48,"value":"10"},{"code":64,"value":"12.5"},{"code":80,"value":"25"},{"code":96,"value":"30"},{"code":112,"value":"50"}],"grade":"Shown"},{"window":'
    '"Setting>VFOs>VFO A","name":"TOT [s]","position":30123,"encoding":"table","size":1,"mask":63,"codes":[{"code":0,"value":"\\u221e"},{"code":1,"value":"1'
    '5"},{"code":2,"value":"30"},{"code":3,"value":"45"},{"code":4,"value":"60"},{"code":5,"value":"75"},{"code":6,"value":"90"},{"code":7,"value":"105"},{'
    '"code":8,"value":"120"},{"code":9,"value":"135"},{"code":10,"value":"150"},{"code":11,"value":"165"},{"code":12,"value":"180"},{"code":13,"value":"195'
    '"},{"code":14,"value":"210"},{"code":15,"value":"225"},{"code":16,"value":"240"},{"code":17,"value":"255"},{"code":18,"value":"270"},{"code":19,"value'
    '":"285"},{"code":20,"value":"300"},{"code":21,"value":"315"},{"code":22,"value":"330"},{"code":23,"value":"345"},{"code":24,"value":"360"},{"code":25,'
    '"value":"375"},{"code":26,"value":"390"},{"code":27,"value":"405"},{"code":28,"value":"420"},{"code":29,"value":"435"},{"code":30,"value":"450"},{"cod'
    'e":31,"value":"465"},{"code":32,"value":"480"},{"code":33,"value":"495"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","name":"APRS","position":301'
    '41,"encoding":"uint","size":1,"order":"little","ref":"APRS.csv","classes":[{"shape":"None","raw":0},{"shape":"@ref","raw_min":1,"raw_max":8,"scale":"1'
    '","offset":"0"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","name":"Scan: Zone skip","position":30147,"encoding":"table","size":1,"mask":32,"code'
    's":[{"code":0,"value":"off"},{"code":32,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","name":"Scan: All skip","position":30147,"encod'
    'ing":"table","size":1,"mask":16,"codes":[{"code":0,"value":"off"},{"code":16,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","name":"Vo'
    'x","position":30147,"encoding":"table","size":1,"mask":64,"codes":[{"code":0,"value":"off"},{"code":64,"value":"on"}],"grade":"Shown"},{"window":"Sett'
    'ing>VFOs>VFO A","name":"Rx Only","position":30147,"encoding":"table","size":1,"mask":4,"codes":[{"code":0,"value":"off"},{"code":4,"value":"on"}],"gra'
    'de":"Shown"},{"window":"Setting>VFOs>VFO A","name":"No Beep","position":30134,"encoding":"table","size":1,"mask":64,"codes":[{"code":0,"value":"off"},'
    '{"code":64,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","name":"No Eco","position":30134,"encoding":"table","size":1,"mask":32,"code'
    's":[{"code":0,"value":"off"},{"code":32,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO A","name":"Bandwidth [KHz]","position":30147,"enco'
    'ding":"table","size":1,"mask":2,"codes":[{"code":0,"value":"12.5"},{"code":2,"value":"25"}],"grade":"Shown","only_in_modes":["Analog"]},{"window":"Set'
    'ting>VFOs>VFO A","name":"OpenGD77 Squelch Level","position":30151,"encoding":"table","size":1,"mask":31,"codes":[{"code":0,"value":"Master"},{"code":1'
    ',"value":"Open"},{"code":2,"value":"5%"},{"code":3,"value":"10%"},{"code":4,"value":"15%"},{"code":5,"value":"20%"},{"code":6,"value":"25%"},{"code":7'
    ',"value":"30%"},{"code":8,"value":"35%"},{"code":9,"value":"40%"},{"code":10,"value":"45%"},{"code":11,"value":"50%"},{"code":12,"value":"55%"},{"code'
    '":13,"value":"60%"},{"code":14,"value":"65%"},{"code":15,"value":"70%"},{"code":16,"value":"75%"},{"code":17,"value":"80%"},{"code":18,"value":"85%"},'
    '{"code":19,"value":"90%"},{"code":20,"value":"95%"},{"code":21,"value":"Closed"}],"grade":"Shown","only_in_modes":["Analog"]},{"window":"Setting>VFOs>'
    'VFO A","name":"Tx Tone [Hz]","position":30130,"encoding":"bcd","size":2,"order":"little","top_bits_apart":2,"classes":[{"shape":"None","raw":65535},{"'
    'shape":"#","raw_min":670,"raw_max":2541,"top_bits":0,"scale":"1/10","offset":"0","write":{"min_digits":1,"decimals":1,"fixed_decimals":true}},{"shape"'
    ':"D#N","raw_min":23,"raw_max":754,"top_bits":2,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fixed_decimals":true}},{"shape":"D#I","r'
    'aw_min":23,"raw_max":754,"top_bits":3,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fixed_decimals":true}}],"grade":"Shown","only_in_'
    'modes":["Analog"]},{"window":"Setting>VFOs>VFO A","name":"Rx Tone [Hz]","position":30128,"encoding":"bcd","size":2,"order":"little","top_bits_apart":2'
    ',"classes":[{"shape":"None","raw":65535},{"shape":"#","raw_min":670,"raw_max":2541,"top_bits":0,"scale":"1/10","offset":"0","write":{"min_digits":1,"d'
    'ecimals":1,"fixed_decimals":true}},{"shape":"D#N","raw_min":23,"raw_max":754,"top_bits":2,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":'
    '0,"fixed_decimals":true}},{"shape":"D#I","raw_min":23,"raw_max":754,"top_bits":3,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fixed_'
    'decimals":true}}],"grade":"Shown","only_in_modes":["Analog"]},{"window":"Setting>VFOs>VFO A","name":"TG List","position":30139,"encoding":"uint","size'
    '":1,"order":"little","ref":"TG_Lists.csv","classes":[{"shape":"None","raw":0},{"shape":"@ref","raw_min":1,"raw_max":76,"scale":"1","offset":"0"}],"gra'
    'de":"Partly shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"Color Code","position":30140,"encoding":"uint","size":1,"order"'
    ':"little","classes":[{"shape":"#","raw_min":0,"raw_max":15,"scale":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}}],"gra'
    'de":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"Contact","position":30142,"encoding":"uint","size":1,"order":"little",'
    '"ref":"Contacts.csv","classes":[{"shape":"N/A","raw":0},{"shape":"@ref","raw_min":1,"raw_max":255,"scale":"1","offset":"0"}],"grade":"Shown","only_in_'
    'modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"Repeater Slot","position":30145,"encoding":"table","size":1,"mask":64,"codes":[{"code":0,"v'
    'alue":"1"},{"code":64,"value":"2"}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"TS1 Talker Alias Tx","position'
    '":30144,"encoding":"table","size":1,"mask":3,"codes":[{"code":0,"value":"Off"},{"code":1,"value":"APRS"},{"code":2,"value":"Text"},{"code":3,"value":"'
    'APRS & Text"}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"TS2 Talker Alias Tx","position":30144,"encoding":"t'
    'able","size":1,"mask":12,"codes":[{"code":0,"value":"Off"},{"code":4,"value":"APRS"},{"code":8,"value":"Text"},{"code":12,"value":"APRS & Text"}],"gra'
    'de":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"Force DMO","position":30134,"encoding":"table","size":1,"mask":4,"code'
    's":[{"code":0,"value":"off"},{"code":4,"value":"on"}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"Override mas'
    'ter DMR ID","position":30135,"encoding":"uint","size":3,"order":"big","switch":{"position":30134,"bit":7},"classes":[{"shape":"#","raw_min":1,"raw_max'
    '":16777215,"scale":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}},{"shape":"","switch":0}],"grade":"Shown","only_in_mod'
    'es":["Digital"]},{"window":"Setting>VFOs>VFO B","name":"Rx Freq [MHz]","position":30168,"encoding":"bcd","size":4,"order":"little","classes":[{"shape"'
    ':"#","raw_min":8000000,"raw_max":56400000,"scale":"1/100000","offset":"0","write":{"min_digits":1,"decimals":5,"fixed_decimals":true}}],"grade":"Shown'
    '"},{"window":"Setting>VFOs>VFO B","name":"Tx Freq [MHz]","position":30172,"encoding":"bcd","size":4,"order":"little","classes":[{"shape":"#","raw_min"'
    ':8000000,"raw_max":56400000,"scale":"1/100000","offset":"0","write":{"min_digits":1,"decimals":5,"fixed_decimals":true}}],"grade":"Shown"},{"window":"'
    'Setting>VFOs>VFO B","name":"Offset Step","position":30206,"encoding":"table","size":1,"mask":112,"codes":[{"code":0,"value":"2.5"},{"code":16,"value":'
    '"5"},{"code":32,"value":"6.25"},{"code":48,"value":"10"},{"code":64,"value":"12.5"},{"code":80,"value":"25"},{"code":96,"value":"30"},{"code":112,"val'
    'ue":"50"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO B","name":"TOT [s]","position":30179,"encoding":"table","size":1,"mask":63,"codes":[{"code":0,'
    '"value":"\\u221e"},{"code":1,"value":"15"},{"code":2,"value":"30"},{"code":3,"value":"45"},{"code":4,"value":"60"},{"code":5,"value":"75"},{"code":6,"v'
    'alue":"90"},{"code":7,"value":"105"},{"code":8,"value":"120"},{"code":9,"value":"135"},{"code":10,"value":"150"},{"code":11,"value":"165"},{"code":12,'
    '"value":"180"},{"code":13,"value":"195"},{"code":14,"value":"210"},{"code":15,"value":"225"},{"code":16,"value":"240"},{"code":17,"value":"255"},{"cod'
    'e":18,"value":"270"},{"code":19,"value":"285"},{"code":20,"value":"300"},{"code":21,"value":"315"},{"code":22,"value":"330"},{"code":23,"value":"345"}'
    ',{"code":24,"value":"360"},{"code":25,"value":"375"},{"code":26,"value":"390"},{"code":27,"value":"405"},{"code":28,"value":"420"},{"code":29,"value":'
    '"435"},{"code":30,"value":"450"},{"code":31,"value":"465"},{"code":32,"value":"480"},{"code":33,"value":"495"}],"grade":"Shown"},{"window":"Setting>VF'
    'Os>VFO B","name":"APRS","position":30197,"encoding":"uint","size":1,"order":"little","ref":"APRS.csv","classes":[{"shape":"None","raw":0},{"shape":"@r'
    'ef","raw_min":1,"raw_max":8,"scale":"1","offset":"0"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO B","name":"Scan: Zone skip","position":30203,"enco'
    'ding":"table","size":1,"mask":32,"codes":[{"code":0,"value":"off"},{"code":32,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO B","name":"S'
    'can: All skip","position":30203,"encoding":"table","size":1,"mask":16,"codes":[{"code":0,"value":"off"},{"code":16,"value":"on"}],"grade":"Shown"},{"w'
    'indow":"Setting>VFOs>VFO B","name":"Vox","position":30203,"encoding":"table","size":1,"mask":64,"codes":[{"code":0,"value":"off"},{"code":64,"value":"'
    'on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO B","name":"Rx Only","position":30203,"encoding":"table","size":1,"mask":4,"codes":[{"code":0,"value'
    '":"off"},{"code":4,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO B","name":"No Beep","position":30190,"encoding":"table","size":1,"mask"'
    ':64,"codes":[{"code":0,"value":"off"},{"code":64,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO B","name":"No Eco","position":30190,"enco'
    'ding":"table","size":1,"mask":32,"codes":[{"code":0,"value":"off"},{"code":32,"value":"on"}],"grade":"Shown"},{"window":"Setting>VFOs>VFO B","name":"B'
    'andwidth [KHz]","position":30203,"encoding":"table","size":1,"mask":2,"codes":[{"code":0,"value":"12.5"},{"code":2,"value":"25"}],"grade":"Shown","onl'
    'y_in_modes":["Analog"]},{"window":"Setting>VFOs>VFO B","name":"OpenGD77 Squelch Level","position":30207,"encoding":"table","size":1,"mask":31,"codes":'
    '[{"code":0,"value":"Master"},{"code":1,"value":"Open"},{"code":2,"value":"5%"},{"code":3,"value":"10%"},{"code":4,"value":"15%"},{"code":5,"value":"20'
    '%"},{"code":6,"value":"25%"},{"code":7,"value":"30%"},{"code":8,"value":"35%"},{"code":9,"value":"40%"},{"code":10,"value":"45%"},{"code":11,"value":"'
    '50%"},{"code":12,"value":"55%"},{"code":13,"value":"60%"},{"code":14,"value":"65%"},{"code":15,"value":"70%"},{"code":16,"value":"75%"},{"code":17,"va'
    'lue":"80%"},{"code":18,"value":"85%"},{"code":19,"value":"90%"},{"code":20,"value":"95%"},{"code":21,"value":"Closed"}],"grade":"Shown","only_in_modes'
    '":["Analog"]},{"window":"Setting>VFOs>VFO B","name":"Tx Tone [Hz]","position":30186,"encoding":"bcd","size":2,"order":"little","top_bits_apart":2,"cla'
    'sses":[{"shape":"None","raw":65535},{"shape":"#","raw_min":670,"raw_max":2541,"top_bits":0,"scale":"1/10","offset":"0","write":{"min_digits":1,"decima'
    'ls":1,"fixed_decimals":true}},{"shape":"D#N","raw_min":23,"raw_max":754,"top_bits":2,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fi'
    'xed_decimals":true}},{"shape":"D#I","raw_min":23,"raw_max":754,"top_bits":3,"scale":"1","offset":"0","write":{"min_digits":3,"decimals":0,"fixed_decim'
    'als":true}}],"grade":"Shown","only_in_modes":["Analog"]},{"window":"Setting>VFOs>VFO B","name":"Rx Tone [Hz]","position":30184,"encoding":"bcd","size"'
    ':2,"order":"little","top_bits_apart":2,"classes":[{"shape":"None","raw":65535},{"shape":"#","raw_min":670,"raw_max":2541,"top_bits":0,"scale":"1/10","'
    'offset":"0","write":{"min_digits":1,"decimals":1,"fixed_decimals":true}},{"shape":"D#N","raw_min":23,"raw_max":754,"top_bits":2,"scale":"1","offset":"'
    '0","write":{"min_digits":3,"decimals":0,"fixed_decimals":true}},{"shape":"D#I","raw_min":23,"raw_max":754,"top_bits":3,"scale":"1","offset":"0","write'
    '":{"min_digits":3,"decimals":0,"fixed_decimals":true}}],"grade":"Shown","only_in_modes":["Analog"]},{"window":"Setting>VFOs>VFO B","name":"TG List","p'
    'osition":30195,"encoding":"uint","size":1,"order":"little","ref":"TG_Lists.csv","classes":[{"shape":"None","raw":0},{"shape":"@ref","raw_min":1,"raw_m'
    'ax":76,"scale":"1","offset":"0"}],"grade":"Partly shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO B","name":"Color Code","position":30'
    '196,"encoding":"uint","size":1,"order":"little","classes":[{"shape":"#","raw_min":0,"raw_max":15,"scale":"1","offset":"0","write":{"min_digits":1,"dec'
    'imals":0,"fixed_decimals":true}}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO B","name":"Contact","position":30198,"encod'
    'ing":"uint","size":1,"order":"little","ref":"Contacts.csv","classes":[{"shape":"N/A","raw":0},{"shape":"@ref","raw_min":1,"raw_max":255,"scale":"1","o'
    'ffset":"0"}],"grade":"Partly shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO B","name":"Repeater Slot","position":30201,"encoding":"ta'
    'ble","size":1,"mask":64,"codes":[{"code":0,"value":"1"},{"code":64,"value":"2"}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>'
    'VFO B","name":"TS1 Talker Alias Tx","position":30200,"encoding":"table","size":1,"mask":3,"codes":[{"code":0,"value":"Off"},{"code":1,"value":"APRS"},'
    '{"code":2,"value":"Text"},{"code":3,"value":"APRS & Text"}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO B","name":"TS2 Ta'
    'lker Alias Tx","position":30200,"encoding":"table","size":1,"mask":12,"codes":[{"code":0,"value":"Off"},{"code":4,"value":"APRS"},{"code":8,"value":"T'
    'ext"},{"code":12,"value":"APRS & Text"}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO B","name":"Force DMO","position":301'
    '90,"encoding":"table","size":1,"mask":4,"codes":[{"code":0,"value":"off"},{"code":4,"value":"on"}],"grade":"Shown","only_in_modes":["Digital"]},{"wind'
    'ow":"Setting>VFOs>VFO B","name":"Override master DMR ID","position":30191,"encoding":"uint","size":3,"order":"big","switch":{"position":30190,"bit":7}'
    ',"classes":[{"shape":"#","raw_min":1,"raw_max":16777215,"scale":"1","offset":"0","write":{"min_digits":1,"decimals":0,"fixed_decimals":true}},{"shape"'
    ':"","switch":0}],"grade":"Shown","only_in_modes":["Digital"]},{"window":"Setting>VFOs>VFO A","name":"Mode","position":30120,"encoding":"table","size":'
    '1,"mask":3,"codes":[{"code":0,"value":"Analog"},{"code":1,"value":"Digital"},{"code":2,"value":"FM Broadcast"},{"code":3,"value":"AM"}],"grade":"Shown'
    '"},{"window":"Setting>VFOs>VFO B","name":"Mode","position":30176,"encoding":"table","size":1,"mask":3,"codes":[{"code":0,"value":"Analog"},{"code":1,"'
    'value":"Digital"},{"code":2,"value":"FM Broadcast"},{"code":3,"value":"AM"}],"grade":"Shown"}],"constant":[{"position":0,"size":128,"sha256":"f338f5e0'
    'ca15ba9d3a0ca042a113dba73202ec90239fb86c6602ea710c1eb321"},{"position":136,"size":88,"sha256":"2028d0539861f19d24101619477095ee162b0b4ffcf528ffded0e55'
    '3b201459f"},{"position":236,"size":4998,"sha256":"787ae158ff3dad9bcb0808fdfa7e6eddc51630aaba5e7cb9403ed157e5328f0d"},{"position":5239,"size":273,"sha2'
    '56":"7eca6cc5da465fb58095b3bc3a53a5e90d151b70bc2b9084b0c4ad9e1c85b274"},{"position":6024,"size":6144,"sha256":"a988edb283595f1b49e388c4ef756a6d2104307'
    '592133b7cd9b6cdbffc5ca3f5"},{"position":14184,"size":24,"sha256":"44a5f7891570e5631e8c91c85186e6633f4ab5364f644040b2a00126a07985b6"},{"position":21392'
    ',"size":8584,"sha256":"1c268900358d6b31ecafb3e6b4a4d2ffb851360178b7af33a552f54c03fbac2b"},{"position":29978,"size":2,"sha256":"96a296d224f285c67bee93c'
    '30f8a309157f0daa35dc5b87e410b78630a09cfc7"},{"position":29983,"size":33,"sha256":"81f238c38538e1aecbae921620e139f38d632aff9d0b4ed9cbb9c688cbf397cd"},{'
    '"position":30048,"size":64,"sha256":"e0c448cb897f75db9a35072560d3db143bf5d77af68b41f0fccef335055efa8e"},{"position":30121,"size":2,"sha256":"96a296d22'
    '4f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7"},{"position":30125,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30'
    '617afa01d"},{"position":30127,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d"},{"position":30132,"size":2,"sha256'
    '":"96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7"},{"position":30143,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33'
    '738768511a30617afa01d"},{"position":30146,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d"},{"position":30152,"siz'
    'e":16,"sha256":"d7d77bf6cf9a94fea0a8dd6469eb12a177496236316486466795cdbdb9631972"},{"position":30177,"size":2,"sha256":"96a296d224f285c67bee93c30f8a30'
    '9157f0daa35dc5b87e410b78630a09cfc7"},{"position":30181,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d"},{"positio'
    'n":30183,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d"},{"position":30188,"size":2,"sha256":"96a296d224f285c67b'
    'ee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7"},{"position":30199,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d'
    '"},{"position":30202,"size":1,"sha256":"6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d"},{"position":30208,"size":2576,"sha256":"269'
    'f52ff1b246a6b45bb78101815763cb8cb05c06ebe54678c24fc0b2fd459cd"},{"position":32793,"size":23,"sha256":"015275e61fa0d0751c1d9f45541c7804c895404455470710'
    'ade3786f282f2da0"},{"position":44784,"size":704,"sha256":"85b23b5c64862b2d5ae8e98b970c2cdfcb95e3051a64d894b282791fe487337a"},{"position":120428,"size"'
    ':52,"sha256":"7955cb2de90dd9efc6df9fdbf5f5d10c114f4135a9a6b52db1003be749e32f7a"},{"position":126560,"size":4512,"sha256":"61a2e8094f0ea05ed4290c3f3a4d'
    '19b8092d180fb16572dfab335c2eb3ae2a4a"}],"constant_bits":[{"position":29976,"mask":254,"value":0},{"position":29977,"mask":254,"value":0},{"position":3'
    '0120,"mask":252,"value":0},{"position":30123,"mask":192,"value":0},{"position":30124,"mask":250,"value":0},{"position":30126,"mask":175,"value":0},{"p'
    'osition":30134,"mask":27,"value":0},{"position":30138,"mask":254,"value":0},{"position":30144,"mask":208,"value":0},{"position":30145,"mask":183,"valu'
    'e":166},{"position":30147,"mask":8,"value":0},{"position":30148,"mask":23,"value":0},{"position":30149,"mask":252,"value":0},{"position":30150,"mask":'
    '143,"value":0},{"position":30151,"mask":224,"value":0},{"position":30176,"mask":252,"value":0},{"position":30179,"mask":192,"value":0},{"position":301'
    '80,"mask":250,"value":0},{"position":30182,"mask":175,"value":0},{"position":30190,"mask":27,"value":0},{"position":30194,"mask":254,"value":0},{"posi'
    'tion":30200,"mask":208,"value":0},{"position":30201,"mask":183,"value":166},{"position":30203,"mask":8,"value":0},{"position":30204,"mask":23,"value":'
    '0},{"position":30205,"mask":252,"value":0},{"position":30206,"mask":143,"value":0},{"position":30207,"mask":224,"value":0},{"position":32792,"mask":24'
    '0,"value":0}],"tab_before_numbers":{"lowest_seen":-5,"highest_seen":1234567890,"with_decimals_seen":false}}'
))

NUMBER = re.compile(r'-?\d+(\.\d+)?$')
LIKE_A_NUMBER = re.compile(r'[-+(]?[\d.]*\d[\d.]*([eE][-+]?\d+)?[-)]?$')


SEEN = {}


class Refused(Exception):
    pass


class NotInUse(Refused):
    """A reference to a record that is not in use."""


def write_number(v, rule):
    """v as the CPS writes it: digits in front of the point, digits behind it, fixed or as many as needed."""
    scaled = v * 10 ** rule['decimals']
    if scaled.denominator != 1:
        raise Refused('%s has more decimals than the samples' % v)
    n = abs(scaled.numerator)
    s = str(n).rjust(rule['decimals'] + 1, '0')
    head, tail = (s[:-rule['decimals']], s[-rule['decimals']:]) if rule['decimals'] else (s, '')
    if not rule['fixed_decimals']:
        tail = tail.rstrip('0')
    return ('-' if v < 0 else '') + head.rjust(rule['min_digits'], '0') + ('.' + tail if tail else '')


def decode_page(raw, page, extra):
    out, i = '', 0
    while i < len(raw):
        if raw[i] in extra:
            out += extra[raw[i]]
            i += 1
            continue
        for n in (1, 2, 3, 4):
            try:
                out += raw[i:i + n].decode(page)
                i += n
                break
            except UnicodeDecodeError:
                pass
        else:
            out += '?'
            i += 1 if raw[i] < 0x80 else 2
    return out


class Decoder:
    def __init__(self, data):
        self.d = data
        self.warnings = []
        self.lists = {e['file']: e for e in LAYOUT['lists']}
        self.used = {}
        self.names = {}

    # ---- values

    def text(self, p, f, what):
        raw = self.d[p:p + f['size']]
        for i, x in enumerate(raw):
            if x in f['end_marks']:
                raw = raw[:i]
                break
        if 'characters' in f:
            m = {c['code']: c['value'] for c in f['characters']}
            if any(x not in m for x in raw):
                raise Refused('%s: a character with an unknown code' % what)
            return ''.join(m[x] for x in raw)
        if any((x < 32 or x == 127) and x not in f.get('control_characters_seen', []) for x in raw):
            raise Refused('%s: a control character that the samples do not show' % what)
        shown = {c['code']: c['value'] for c in f.get('shown_as', []) if c['code'] < 128}
        if raw.isascii():
            return ''.join(shown.get(x, chr(x)) for x in raw)
        if 'code_page' not in f:
            raise Refused('%s: a character outside ASCII' % what)
        extra = {c['code']: c['value'] for c in f.get('code_page_extra', [])}
        extra.update(shown)
        ways = {decode_page(raw, page, extra) for page in f['code_pages_to_agree']}
        if len(ways) != 1:
            raise Refused('%s: the code pages that fit the samples do not agree on %r' % (what, raw))
        return ways.pop()

    def reference(self, n, file, what):
        if n not in self.used[file]:
            raise NotInUse('%s: points to record %d of %s, which is not in use' % (what, n, file))
        name = self.names[file][n]
        if LIKE_A_NUMBER.match(name):
            self.warnings.append('%s: the name %r is a number; whether the CPS puts a tab in front of it here is not known' % (what, name))
        return name

    def value(self, start, f, what, strict=True):
        """start: where the record begins, 0 for fields with a position of their own."""
        d = self.d
        kind = f['encoding']
        p = start + (f['offset'] if start else f['position'])
        if kind != 'bits' and 'ref' not in f and 'switch' not in f:
            # the same bytes give the same text: worked out once
            key = id(f), strict, d[p:p + f['size']]
            if key not in SEEN:
                SEEN[key] = self.work_out(start, p, f, what, strict)
            return SEEN[key]
        return self.work_out(start, p, f, what, strict)

    def work_out(self, start, p, f, what, strict):
        d = self.d
        kind = f['encoding']

        def bit(x):
            return d[(start + x['offset']) if 'offset' in x else x['position']] >> x['bit'] & 1

        if kind == 'table':
            code = d[p] & f['mask']
            for c in f['codes']:
                if c['code'] == code:
                    return c['value']
            raise Refused('%s: value %d is not in the samples' % (what, code))
        if kind == 'text':
            return self.text(p, f, what)
        if kind == 'bits':
            n = sum(w['weight'] for w in f['weights'] if bit(w))
            if n > f['limit']:
                raise Refused('%s: %d is above the highest value in the samples' % (what, n))
            neg = 'sign' in f and bit(f['sign'])
            if neg and n == 0:
                raise Refused('%s: minus zero' % what)
            return write_number(Fraction(f['unit']) * (-n if neg else n), f['write'])
        if kind in ('uint', 'bcd'):
            raw = d[p:p + f['size']]
            if f['order'] == 'little':
                raw = raw[::-1]
            n = whole = int.from_bytes(raw, 'big')
            for c in f['classes']:
                if 'raw' in c and c['raw'] == whole:
                    return c['shape']
                if 'switch' in c and bit(f['switch']) == c['switch']:
                    return c['shape']
            top = f.get('top_bits_apart', 0)
            high = whole >> (8 * f['size'] - top) if top else 0
            n = whole & ((1 << (8 * f['size'] - top)) - 1)
            if kind == 'bcd':
                h = '%x' % n
                if not h.isdigit():
                    raise Refused('%s: not a packed decimal number' % what)
                n = int(h)
            for c in f['classes']:
                if 'scale' not in c or c.get('top_bits', 0) != high:
                    continue
                if c['shape'] == '@ref':
                    return self.reference(n, f['ref'], what)
                if strict and not c['raw_min'] <= n <= c['raw_max']:
                    raise Refused('%s: %d is outside the range of the samples' % (what, n))
                return c['shape'].replace('#', write_number(n * Fraction(c['scale']) + Fraction(c['offset']), c['write']))
            raise Refused('%s: value 0x%x is not in the samples' % (what, whole))
        raise Refused('%s: no known encoding' % what)

    def members(self, start, f, what):
        p = start + f['offset']
        nums = [int.from_bytes(self.d[p + k * f['step']:p + k * f['step'] + f['size']], f['order']) for k in range(f['count'])]
        filled = [n for n in nums if n != f['empty']]
        if nums[:len(filled)] != filled:
            raise Refused('%s: an empty place before a member' % what)
        return [self.reference(n, f['ref'], what) for n in filled]

    # ---- the file

    def check(self):
        d = self.d
        if len(d) != LAYOUT['file_size']:
            raise Refused('the file has %d bytes, not %d' % (len(d), LAYOUT['file_size']))
        for c in LAYOUT['constant']:
            if hashlib.sha256(d[c['position']:c['position'] + c['size']]).hexdigest() != c['sha256']:
                raise Refused('the %d bytes from %d are the same in all samples, but not in this file' % (c['size'], c['position']))
        for c in LAYOUT['constant_bits']:
            if d[c['position']] & c['mask'] != c['value']:
                raise Refused('bits of byte %d are the same in all samples, but not in this file' % c['position'])

    def places(self, e):
        for b in e['blocks']:
            for k in range(b['count']):
                yield b['first'] + k, b['position'] + k * e['record_size']

    def find_used(self, e):
        m = e['used_mark']
        out = {}
        if m['kind'] == 'byte':
            marks = self.d[m['position']::m['step']]
            return {n: p for n, p in self.places(e) if marks[n - 1] != m['unused_value']}
        for n, p in self.places(e):
            b = next(b for b in m['bits_from'] if b['first'] <= n < b['first'] + b['count'])
            x = b['bit'] + (n - b['first']) * m['bit_step']
            on = (self.d[b['position'] + x // 8] >> (7 - x % 8 if m['high_bit_first'] else x % 8) & 1) == m['used']
            if on:
                out[n] = p
        return out

    def run(self):
        self.check()
        for f, e in self.lists.items():
            self.used[f] = self.find_used(e)
            for n, p in self.used[f].items():
                for x in e['not_explained']:
                    if self.d[p + x['offset']] & x['mask'] not in x['values_in_used_records']:
                        if x['other_values'] == 'accepted':
                            self.warnings.append('%s record %d: unknown byte %d has a new value' % (f, n, x['offset']))
                            continue
                        raise Refused('%s record %d: byte %d has bits that the samples do not show' % (f, n, x['offset']))
            name = next(j for j in e['fields'] if j['encoding'] == 'text' and j['offset'] == 0)
            self.names[f] = {n: self.value(p, name, '%s record %d' % (f, n)) for n, p in self.used[f].items()}
        files = {f: self.csv(e) for f, e in self.lists.items()}
        return files, self.windows()

    def csv(self, e):
        f = e['file']
        lines = [e['header']]
        by_col = {}
        for j in e['fields']:
            for k, c in enumerate(j.get('columns', [])):
                by_col[c] = (j, k)
        for n, p in self.used[f].items():
            got = {}

            def cell(col):
                if col in got:
                    return got[col]
                if col == e['number_column']:
                    return str(n)
                j, k = by_col[col]
                what = '%s record %d, %s' % (f, n, j['name'])
                if 'blank_when' in j and cell(j['blank_when']['column']) == j['blank_when']['value']:
                    v = ''
                elif j['encoding'] == 'array':
                    m = self.members(p, j, what)
                    c = e['used_mark'].get('members')
                    if c and c['factor'] * self.d[e['used_mark']['position'] + (n - 1) * e['used_mark']['step']] + c['offset'] != len(m):
                        raise Refused('%s: the count and the members do not agree' % what)
                    for q, col2 in enumerate(j['columns']):
                        got[col2] = m[q] if q < len(m) else ''
                    return got[col]
                else:
                    v = self.value(p, j, what)
                if v and j.get('tab') == 'numbers' and LIKE_A_NUMBER.match(v):
                    t = LAYOUT['tab_before_numbers']
                    if not (re.match(r'-?\d+$', v) and t['lowest_seen'] <= int(v) <= t['highest_seen']):
                        self.warnings.append('%s: whether the CPS puts a tab in front of %r is not known' % (what, v))
                if v and (j.get('tab') == 'always' or j.get('tab') == 'numbers' and NUMBER.match(v)):
                    v = '\t' + v
                got[col] = v
                return v

            lines.append([cell(c) for c in e['header']] + [''] * e['empty_cells_behind'])
        return ''.join(','.join(r) + '\r\n' for r in lines)

    def windows(self):
        out = {}
        for j in LAYOUT['windows']:
            if j['name'] == 'Mode':
                out.setdefault(j['window'], {})['Mode'] = self.value(0, j, j['window'])
        for j in LAYOUT['windows']:
            w = out.setdefault(j['window'], {})
            if j['name'] == 'Mode' or 'only_in_modes' in j and w.get('Mode') not in j['only_in_modes']:
                continue
            # packed decimals of windows were tried with a few values only: any decimal number is taken
            strict = not (j['encoding'] == 'bcd' and j['grade'] != 'Shown')
            try:
                w[j['name']] = self.value(0, j, '%s, %s' % (j['window'], j['name']), strict)
            except NotInUse as err:
                # seen after a contact was deleted; what the window shows then is not known
                w[j['name']] = None
                self.warnings.append(str(err))
        for f, e in self.lists.items():
            extra = [j for j in e['fields'] if 'window' in j]
            if not extra:
                continue
            for n, p in self.used[f].items():
                name = self.names[f][n]
                if extra[0]['window'].endswith('>'):
                    w = out.setdefault(extra[0]['window'] + name, {})
                else:
                    w = out.setdefault(extra[0]['window'], {}).setdefault(str(n), {'Name': name})
                for j in extra:
                    if 'only_in_modes' in j and w.get('Mode') not in j['only_in_modes']:
                        continue
                    w[j['name']] = self.value(p, j, '%s record %d, %s' % (f, n, j['name']))
        return out


def decode(data):
    """Returns the texts of the CSV files, the windows and the warnings. Raises Refused."""
    x = Decoder(bytes(data))
    files, windows = x.run()
    return files, windows, x.warnings


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], 'rb') as f:
        data = f.read()
    try:
        files, windows, warnings = decode(data)
    except Refused as e:
        print('refused: %s' % e, file=sys.stderr)
        sys.exit(2)
    os.makedirs(sys.argv[2], exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(sys.argv[2], name), 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    with open(os.path.join(sys.argv[2], 'windows.json'), 'w', encoding='utf-8') as f:
        json.dump(windows, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for w in warnings:
        print('warning: %s' % w, file=sys.stderr)


if __name__ == '__main__':
    main()
