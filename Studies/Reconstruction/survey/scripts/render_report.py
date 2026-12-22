"""Render the report's simple Markdown subset into an offline reading page.
No browser, remote resources, JavaScript or hidden dependencies.
"""
from pathlib import Path
import html,re
ROOT=Path(__file__).resolve().parents[1]
def inline(text):
    saved=[]
    def keep(v):saved.append(v);return f'@@TOKEN{len(saved)-1}@@'
    text=re.sub(r'!\[([^\]]*)\]\(([^)]+)\)',lambda m:keep('<figure><a href="'+html.escape(m[2],quote=True)+'"><img loading="lazy" src="'+html.escape(m[2],quote=True)+'" alt="'+html.escape(m[1],quote=True)+'"></a><figcaption>'+html.escape(m[1])+'</figcaption></figure>'),text)
    text=re.sub(r'\[([^\]]*)\]\(([^)]+)\)',lambda m:keep('<a href="'+html.escape(m[2],quote=True)+'">'+html.escape(m[1])+'</a>'),text)
    text=html.escape(text);text=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',text);text=re.sub(r'`([^`]+)`',r'<code>\1</code>',text)
    for i,v in enumerate(saved):text=text.replace(f'@@TOKEN{i}@@',v)
    return text

def render(src):
    out=[];paragraph=[];listing=False;table=False
    def flush():
        if paragraph:out.append('<p>'+inline(' '.join(paragraph))+'</p>');paragraph.clear()
    for line in src.splitlines()+['']:
        if line.startswith('|'):
            flush()
            if not table:out.append('<div class="table"><table>');table=True;tag='th'
            else:tag='td'
            if re.match(r'^\|[\s:|\-]+$',line):continue
            out.append('<tr>'+''.join(f'<{tag}>'+inline(x.strip())+f'</{tag}>'for x in line.strip('|').split('|'))+'</tr>');continue
        if table:out.append('</table></div>');table=False
        if line.startswith('- '):
            flush()
            if not listing:out.append('<ul>');listing=True
            out.append('<li>'+inline(line[2:])+'</li>');continue
        if listing:out.append('</ul>');listing=False
        if line.startswith('#'):
            flush();n=len(line)-len(line.lstrip('#'));out.append(f'<h{n}>'+inline(line[n:].strip())+f'</h{n}>')
        elif line.startswith('!['):flush();out.append(inline(line))
        elif not line.strip():flush()
        else:paragraph.append(line.strip())
    return '\n'.join(out)
def main():
    body=render((ROOT/'report.md').read_text())
    css='body{font:18px/1.65 system-ui,sans-serif;color:#1f2937;background:#f6f8fb;margin:0}main{max-width:1040px;margin:auto;padding:40px;background:white}h1{font-size:2.2rem;line-height:1.2}h2{margin-top:2.5rem;line-height:1.3}p,li{max-width:82ch}a{color:#145da0}figure{margin:2rem 0}img{width:100%;height:auto}figcaption{font-size:.9rem;color:#566173}table{border-collapse:collapse;font-size:.95rem}td,th{padding:.55rem .8rem;border-bottom:1px solid #d5dbe4;text-align:left}th{background:#edf3fa}.table{overflow-x:auto}li{margin:.8rem 0}nav{font-size:.9rem;border-bottom:1px solid #ccd;padding-bottom:1rem}code{font-size:.9em}@media(max-width:600px){main{padding:18px}body{font-size:16px}}'
    (ROOT/'report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gimbal: target paths and the Katana</title><style>'+css+'</style><main><nav>Flight path survey · <a href="report.md">Markdown source</a> · <a href="METHODS.md">Methods</a> · <a href="OBSERVATIONS.md">Observation audit</a></nav>'+body+'</main></html>')
if __name__=='__main__':main()
