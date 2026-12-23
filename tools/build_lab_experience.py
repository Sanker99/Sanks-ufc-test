"""Source-linked sports headline snapshots."""
import json,urllib.request
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SanksResearchLab/1.0'}),timeout=30) as response:return response.read()
def main():
    dest=ROOT/'data/lab-experience.json';old=json.loads(dest.read_text(encoding='utf-8')) if dest.exists() else {};now=datetime.now(timezone.utc).isoformat()
    news={}
    for sport,league in [('NFL','football/nfl'),('NCAA','football/college-football'),('UFC','mma/ufc')]:
        url='https://site.api.espn.com/apis/site/v2/sports/'+league+'/news?limit=50'
        try:
            payload=json.loads(fetch(url));articles=[];seen=set()
            for a in payload.get('articles',[]):
                link=a.get('links',{}).get('web',{}).get('href');headline=a.get('headline');published=a.get('published')
                if not headline or not link or '/story/' not in link or urlparse(link).scheme!='https' or link in seen:continue
                seen.add(link);articles.append({'headline':headline,'url':link,'published':published,'image':next((i.get('url') for i in a.get('images',[]) if i.get('url')),None),'source':'ESPN'})
                if len(articles)==10:break
            if not articles:raise ValueError('No valid headlines')
            news[sport]={'checked_at':now,'source_url':url,'articles':articles,'error':None}
        except Exception as exc:news[sport]={**old.get('news',{}).get(sport,{'articles':[]}),'error':str(exc)}
    result={'schema_version':1,'updated':now,'news':news}
    dest.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print('Experience headlines:', {k:len(v['articles']) for k,v in news.items()});return result
if __name__=='__main__':main()
