import json, re, glob, os, time, urllib.request, http.cookiejar, email
BASE='http://127.0.0.1:4737'; OUT=os.path.dirname(os.path.abspath(__file__))+'/outbox/email'
def client():
    jar={}
    def call(method,path,body=None):
        req=urllib.request.Request(BASE+'/api/'+path,method=method,data=None if body is None else json.dumps(body).encode(),
            headers={'Content-Type':'application/json','Cookie':'; '.join(f'{k}={v}' for k,v in jar.items())})
        try: r=urllib.request.urlopen(req)
        except urllib.error.HTTPError as e: r=e
        for h in r.headers.get_all('Set-Cookie') or []:
            k,v=h.split(';')[0].split('=',1); jar[k]=v
        return r.status, json.loads(r.read() or 'null')
    return call
office=client(); print(office('POST','identity/auth/login',{'email':'kancelar1@songthrush.example','password':'repro-password-123'})[0])
parent=client(); mail='rodina01@priklad.example'
def link():
    parent('POST','identity/auth/link',{'email':mail})
    for _ in range(30):
        time.sleep(1)
        for f in sorted(glob.glob(OUT+'/*'),key=os.path.getmtime,reverse=True):
            t=open(f,encoding='utf-8',errors='replace').read()
            if mail in t:
                if '=\n' in t or 'quoted-printable' in t:
                    m=email.message_from_string(t); t=(m.get_payload(decode=True) or t.encode()).decode('utf-8','replace')
                x=re.search(r'(https?://\S*token=([\w\-]+))',t) or re.search(r'(https?://\S+[#/=]([\w\-]{30,}))',t)
                if x: return x
x=link(); print(x.group(1))
print('verify',parent('POST','identity/auth/link/verify',{'token':x.group(2)}))
terms=office('GET','school/office/terms')[1]['terms']
t1,t2=sorted(terms,key=lambda t:t['start'])[:2]; print('terms',t1['start'],t1['end'],t2['start'])
def portal(): return parent('GET','school/family')[1]
p=portal(); fam=p['family']; print('enrolments before:',[(e['child_id'][:6],e['term']['number']) for e in p['enrolments']])
import sys
if 'first' in sys.argv: print('1. ask (late deadline, only the first enrolment exists)', office('POST',f"school/office/terms/{t2['id']}/continuations",{'deadline':'2027-01-29'}))
# second enrolment: apply, offer, accept
print('apply',parent('POST','school/public/applications',{'parent_name':fam['name'],'email':mail,'phone':'+420 700 000 001','first_name':'Druhe','last_name':'Dite','birth_date':'2016-05-05','instrument':'piano','duration':30}))
apps=office('GET','school/office/applications')[1]
app=[a for a in apps if a['email']==mail and a['status']=='new'][-1]['id']
teachers=office('GET','school/office/teachers')[1]; rooms=office('GET','school/office/places')[1]
teachers=teachers if isinstance(teachers,list) else teachers['teachers']

rooms=rooms['rooms']
last=[]
def find():
    for te in [t for t in teachers if 'piano' in t.get('teaches',[])]:
        for ro in [r for r in rooms if r.get('has_piano')]:
            for wd in range(5):
                for h in ('14:00','15:00','16:00','17:00','18:00','19:00'):
                    s,r=office('POST',f'school/office/applications/{app}/offer',{'term_id':t1['id'],'start_date':'2026-12-14','teacher_id':te['id'],'room_id':ro['id'],'weekday':wd,'start':h,'duration':None})
                    if s==200: return r
                    last.append((s,r)) if len(last)<3 else None
    raise SystemExit('no place '+str(last))
print('offer',find())
off=portal()['offers'][0]; print('accept',parent('POST',f"school/family/offers/{off['id']}/accept"))
print('2. ask again (earlier deadline)', office('POST',f"school/office/terms/{t2['id']}/continuations",{'deadline':'2026-12-10'}))
p=portal(); print('portal continuations, in API order:')
for c in p['continuations']: print('  ',c['child'],c['deadline'],'open=%s'%c['open'])
y=link(); print('BROWSER_LINK',y.group(1))
