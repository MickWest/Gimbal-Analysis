"""Fingerprint the captured source packet. Reads no network resources."""
from pathlib import Path
import csv,hashlib,json
D=Path('local/graves')
out=Path('out')
out.mkdir(exist_ok=True)
timeline=dict(enumerate(csv.DictReader(open('data/graves-timeline.csv',encoding='utf-8-sig')),2))
records=[]
def add(ids,file,url,kind):
    b=(D/file).read_bytes()
    assert b and url.startswith('https://')
    records.append([ids,file,url,kind,len(b),hashlib.sha256(b).hexdigest()])
for f in sorted(D.glob('[0-9]*.json')):
    j=json.loads(f.read_bytes())
    assert j['author_name']=='Ryan Graves' and f.stem in j['url']
    k={'139540':'G09','139684':'G11 G12','139753':'G13','150347':'G21','150371':'X01','150486':'G24','150814':'G25','151209':'G27'}[f.stem[:6]]
    add(k,f.name,j['url'],'X post via oEmbed')
for n,items in [('Hearing PDF','03a'),('Author article','04a'),('Interview page','03b 45a 47a 47b'),
                ('Transcript or report','06b 07a 07b 08b 33b 36b 41b 46b 52b 53b'),
                ('Discussion or screenshot','10a 11b 13b 15a 15b 16b 32a 37b')]:
    for code in items.split():
        i=int(code[:2])
        link=timeline[i]['source_url' if code[-1]=='a' else 'additional_url']
        add({3:'G03 G44' if code=='03a' else 'G03 G48',4:'G04 G35'}.get(i,'G'+code[:2]),code,link,'Episode subtitles, passage at 29:43–30:06. Hash identifies the subtitle copy. Link identifies the program.' if code=='07b' else n)
for key,video in [('G15 G16','AIAA'),('G33','qLDp-aYnR1Y'),('G36','muxP-2pDzH0'),
                  ('G37','kIWEPmyf86U'),('G38 G39 G40','zBjgALm1R8Y'),
                  ('G41','sEyOUiOX97c'),('G46','P4t8UgcjKfM')]:
    add(key,video+'.en.vtt','https://www.youtube.com/watch?v='+('8R34a9_sRKQ' if video=='AIAA' else video),'YouTube English captions, possible automatic errors')
add('G14','debrief.html',timeline[14]['source_url'],'Interview article')
add('G38 G39 G40','lehto.txt',timeline[38]['additional_url'],'Transcript mirror')
add('G15 G16','AIAA-clip.mp4','https://www.youtube.com/watch?v=8R34a9_sRKQ&t=1114s','Presentation video stream 18:34 to 18:58')
add('G15','slide10.png','https://www.youtube.com/watch?v=8R34a9_sRKQ&t=1129s','Presentation slide at 18:49')
add('G15','wmv514.png','https://www.metabunk.org/attachments/2-gimbal-wmv.40582/','WMV zero-based frame 514')
add('G23','original-Peings.png',timeline[23]['additional_url'],'Original illustrated path via archive')
add('G23','way01.html',timeline[23]['source_url'],'Archived post containing the illustration')
add('G24','quote0.json','https://t.co/UCfVhU98EI','Recorded link destination from the Graves endorsement')
add('X03','hill-quotation.html','https://www.resetera.com/threads/uap-ufo-discussion-ot.407757/page-17','Quotation only, compare the presentation at 03:15')
assert len(records)==len(set(row[1] for row in records))
with (out/'graves-archive.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['records','cache_name','url','type','bytes','sha256'])
    w.writerows(records)
print('Source file fingerprints',len(records))
