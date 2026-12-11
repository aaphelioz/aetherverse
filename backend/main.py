import os, secrets, hashlib, re
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
from fastapi import FastAPI, HTTPException, Depends, Request, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, String, Integer, JSON, ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from pwdlib import PasswordHash
from pydantic import BaseModel, Field
from random import SystemRandom
app=FastAPI(title='Aether')
if not os.getenv('DATABASE_URL'):
 raise RuntimeError('Configure DATABASE_URL no arquivo .env na raiz do Aether.')
<<<<<<< Updated upstream
from sqlalchemy.engine import make_url

url = make_url(os.environ["DATABASE_URL"])
url = url.set(drivername="mysql+pymysql")
url = url.difference_update_query([
    "ssl-mode", "ssl", "ssl_check_hostname", "ssl_verify_cert"
])

import ssl

options = {}
if url.host and url.host.endswith(".aivencloud.com"):
    options["ssl"] = ssl.create_default_context(
        cafile="/etc/secrets/ca.pem"
    )
engine = create_engine(
    url,
    pool_pre_ping=True,
    connect_args=options
)

=======
import ssl
from sqlalchemy.engine import make_url
url = make_url(os.environ['DATABASE_URL']).set(drivername='mysql+pymysql')
url = url.difference_update_query(['ssl-mode','ssl','ssl_check_hostname','ssl_verify_cert'])
options = {}
if url.host and url.host.endswith('.aivencloud.com'):
 options['ssl'] = ssl.create_default_context(cafile='/etc/secrets/ca.pem')
engine = create_engine(url, pool_pre_ping=True, connect_args=options)
>>>>>>> Stashed changes
class Base(DeclarativeBase): pass
class User(Base):
 __tablename__='users'
 id:Mapped[int]=mapped_column(primary_key=True)
 name:Mapped[str]=mapped_column(String(64),unique=True)
 password:Mapped[str]=mapped_column(String(255))
class Token(Base):
 __tablename__='tokens'
 key:Mapped[str]=mapped_column(String(64),primary_key=True)
 user:Mapped[int]=mapped_column(ForeignKey('users.id'))
class Sheet(Base):
 __tablename__='sheets'
 id:Mapped[int]=mapped_column(primary_key=True)
 owner:Mapped[int]=mapped_column(ForeignKey('users.id'))
 data:Mapped[dict]=mapped_column(JSON)
class Campaign(Base):
 __tablename__='campaigns'
 id:Mapped[int]=mapped_column(primary_key=True)
 owner:Mapped[int]=mapped_column(ForeignKey('users.id'))
 name:Mapped[str]=mapped_column(String(120))
 description:Mapped[str]=mapped_column(String(2000))
 invite:Mapped[str]=mapped_column(String(64),unique=True)
 members:Mapped[list]=mapped_column(JSON)
class CampaignSheet(Base):
 __tablename__='campaign_sheets'
 campaign_id:Mapped[int]=mapped_column(ForeignKey('campaigns.id'),primary_key=True)
 user_id:Mapped[int]=mapped_column(ForeignKey('users.id'),primary_key=True)
 sheet_id:Mapped[int]=mapped_column(ForeignKey('sheets.id',ondelete='CASCADE'))
Base.metadata.create_all(engine)
ph=PasswordHash.recommended(); rng=SystemRandom()
def db():
 with Session(engine) as s: yield s
def digest(x): return hashlib.sha256(x.encode()).hexdigest()
def auth(r:Request,s:Session=Depends(db)):
 t=s.get(Token,digest(r.cookies.get('aether','')))
 if not t: raise HTTPException(401,'Entre na sua conta')
 return t.user
class Credentials(BaseModel):
 name:str=Field(min_length=3,max_length=64,pattern=r'^[\w.-]+$')
 password:str=Field(min_length=8,max_length=128)
@app.post('/api/auth/{mode}')
def login(mode:str,c:Credentials,r:Response,s:Session=Depends(db)):
 u=s.scalar(select(User).where(User.name==c.name))
 if mode=='register':
  if u: raise HTTPException(409,'Nome indisponível')
  u=User(name=c.name,password=ph.hash(c.password));s.add(u);s.flush()
 elif mode!='login' or not u or not ph.verify(c.password,u.password): raise HTTPException(401,'Credenciais inválidas')
 key=secrets.token_urlsafe(32);s.add(Token(key=digest(key),user=u.id));s.commit()
 r.set_cookie('aether',key,httponly=True,samesite='strict',secure=os.getenv('COOKIE_SECURE','1')=='1');return {'name':u.name}
@app.post('/api/logout')
def logout(r:Request,out:Response,s:Session=Depends(db)):
 t=s.get(Token,digest(r.cookies.get('aether','')))
 if t:s.delete(t);s.commit()
 out.delete_cookie('aether');return {}
@app.get('/api/me')
def me(u:int=Depends(auth),s:Session=Depends(db)):return {'name':s.get(User,u).name}
def ensure_skills(x,s):
 if 'skills' not in x.data:
  x.data={**x.data,'skills':[rng.randint(1,12) for _ in range(4)]};s.commit()
def serialize(x):return {'id':x.id,'customSkills':[{'name':'','value':0},{'name':'','value':0}],'age':'','occupation':'','affiliation':'','abilities':'','rituals':'','combat':'','portrait':'',**x.data}
@app.get('/api/sheets')
def sheets(u:int=Depends(auth),s:Session=Depends(db)):
 xs=list(s.scalars(select(Sheet).where(Sheet.owner==u)))
 for x in xs:ensure_skills(x,s)
 return [serialize(x) for x in xs]
class NewSheet(BaseModel):name:str=Field(min_length=1,max_length=100)
@app.post('/api/sheets')
def create(c:NewSheet,u:int=Depends(auth),s:Session=Depends(db)):
 pv=rng.randint(1,100);ps=rng.randint(1,50)
 x=Sheet(owner=u,data=dict(name=c.name,color='#a58ac9',pv=pv,ps=ps,pvBase=pv,psBase=ps,attrs=[rng.randint(1,20) for _ in range(5)],skills=[rng.randint(1,12) for _ in range(4)],notes='',items=[],private=True));s.add(x);s.commit();return serialize(x)
def owned(i,u,s):
 x=s.get(Sheet,i)
 if not x or x.owner!=u:raise HTTPException(404)
 return x
@app.delete('/api/sheets/{i}')
def delete_sheet(i:int,u:int=Depends(auth),s:Session=Depends(db)):
 x=owned(i,u,s)
 for link in s.scalars(select(CampaignSheet).where(CampaignSheet.sheet_id==i)):s.delete(link)
 s.flush();s.delete(x);s.commit();return {'deleted':True}
class CustomSkill(BaseModel):
 name:str=Field(max_length=100)
 value:int=Field(ge=0,le=999)
class Edit(BaseModel):
 customSkills:list[CustomSkill]=Field(default_factory=lambda:[CustomSkill(name='',value=0),CustomSkill(name='',value=0)],min_length=2,max_length=2)
 age:str=Field(default='',max_length=100)
 occupation:str=Field(default='',max_length=100)
 affiliation:str=Field(default='',max_length=100)
 abilities:str=Field(default='',max_length=20000)
 rituals:str=Field(default='',max_length=20000)
 portrait:str=Field(default='',max_length=700000,pattern=r'^(data:image/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+)?$')
 name:str=Field(min_length=1,max_length=100);color:str=Field(pattern=r'^#[0-9a-fA-F]{6}$');pv:int;ps:int;notes:str=Field(max_length=20000);private:bool=True
@app.put('/api/sheets/{i}')
def edit(i:int,c:Edit,u:int=Depends(auth),s:Session=Depends(db)):
 x=owned(i,u,s);d=c.model_dump();d['pv']=max(0,min(d['pv'],x.data['pvBase']));d['ps']=max(0,min(d['ps'],x.data['psBase']));x.data={**x.data,**d};s.commit();return serialize(x)
class Item(BaseModel):name:str=Field(min_length=1,max_length=100);category:str=Field(max_length=80);description:str=Field(max_length=1000);quantity:int=Field(ge=1,le=999)
@app.post('/api/sheets/{i}/items')
def item(i:int,c:Item,u:int=Depends(auth),s:Session=Depends(db)):
 x=owned(i,u,s);x.data={**x.data,'items':[*x.data['items'],{'id':secrets.token_hex(8),**c.model_dump()}]};s.commit();return serialize(x)
@app.delete('/api/sheets/{i}/items/{key}')
def remove(i:int,key:str,u:int=Depends(auth),s:Session=Depends(db)):
 x=owned(i,u,s);x.data={**x.data,'items':[v for v in x.data['items'] if v['id']!=key]};s.commit();return serialize(x)
class Roll(BaseModel):expression:str=Field(max_length=40)
@app.post('/api/roll')
def roll(c:Roll,u:int=Depends(auth)):
 m=re.fullmatch(r'(\d{1,2})d(\d{1,4})([+-]\d{1,4})?',c.expression.lower().replace(' ',''))
 if not m or not 1<=int(m[1])<=50 or not 2<=int(m[2])<=1000:raise HTTPException(400,'Expressão inválida')
 values=[rng.randint(1,int(m[2])) for _ in range(int(m[1]))];return {'values':values,'total':sum(values)+int(m[3] or 0)}
class NewCampaign(BaseModel):name:str=Field(min_length=1,max_length=120);description:str=Field(max_length=2000)
def camp(x,u,s):return {'id':x.id,'name':x.name,'description':x.description,'master':s.get(User,x.owner).name,'invite':x.invite if x.owner==u else None}
@app.get('/api/campaigns')
def campaigns(u:int=Depends(auth),s:Session=Depends(db)):return [camp(x,u,s) for x in s.scalars(select(Campaign)) if x.owner==u or u in x.members]
@app.post('/api/campaigns')
def newcamp(c:NewCampaign,u:int=Depends(auth),s:Session=Depends(db)):
 x=Campaign(owner=u,**c.model_dump(),invite=secrets.token_urlsafe(24),members=[]);s.add(x);s.commit();return camp(x,u,s)
@app.post('/api/join/{key}')
def join(key:str,u:int=Depends(auth),s:Session=Depends(db)):
 x=s.scalar(select(Campaign).where(Campaign.invite==key).with_for_update())
 if not x:raise HTTPException(404)
 if u!=x.owner and u not in x.members:x.members=[*x.members,u];s.commit()
 return camp(x,u,s)
def accessible_campaign(i,u,s,lock=False):
 q=select(Campaign).where(Campaign.id==i)
 x=s.scalar(q.with_for_update() if lock else q)
 if not x or (x.owner!=u and u not in x.members):raise HTTPException(404)
 return x
@app.get('/api/campaigns/{i}/participants')
def participants(i:int,u:int=Depends(auth),s:Session=Depends(db)):
 x=accessible_campaign(i,u,s)
 out=[]
 for uid in dict.fromkeys([x.owner,*x.members]):
  person=s.get(User,uid)
  if not person:continue
  link=s.get(CampaignSheet,(i,uid)); sheet=s.get(Sheet,link.sheet_id) if link else None
  visible=sheet and (uid==u or x.owner==u or not sheet.data.get('private',True))
  out.append(dict(id=uid,name=person.name,master=uid==x.owner,me=uid==u,linked=bool(sheet),sheet=serialize(sheet) if visible else None))
 return out
class LinkSheet(BaseModel):sheet_id:int
@app.put('/api/campaigns/{i}/sheet')
def link_sheet(i:int,c:LinkSheet,u:int=Depends(auth),s:Session=Depends(db)):
 accessible_campaign(i,u,s,True);owned(c.sheet_id,u,s)
 link=s.get(CampaignSheet,(i,u))
 if link:link.sheet_id=c.sheet_id
 else:s.add(CampaignSheet(campaign_id=i,user_id=u,sheet_id=c.sheet_id))
 s.commit();return {}
@app.delete('/api/campaigns/{i}/sheet')
def unlink_sheet(i:int,u:int=Depends(auth),s:Session=Depends(db)):
 accessible_campaign(i,u,s,True);link=s.get(CampaignSheet,(i,u))
 if link:s.delete(link)
 s.commit();return {}
@app.delete('/api/campaigns/{i}/participants/{uid}')
def kick(i:int,uid:int,u:int=Depends(auth),s:Session=Depends(db)):
 x=accessible_campaign(i,u,s,True)
 if x.owner!=u or uid==u:raise HTTPException(403)
 link=s.get(CampaignSheet,(i,uid))
 if link:s.delete(link)
 x.members=[v for v in x.members if v!=uid];s.commit();return {}
static=Path(__file__).resolve().parent.parent/'frontend'/'dist'
if static.exists():app.mount('/',StaticFiles(directory=static,html=True),name='frontend')
