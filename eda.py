import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Noto Sans CJK KR','axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#9aa0a6','axes.labelcolor':'#3c4043','xtick.color':'#5f6368','ytick.color':'#5f6368',
    'axes.titleweight':'bold','axes.titlesize':14,'font.size':11})
BLUE='#2f6fd1'; GRAY='#b0b6bd'; INK='#202124'
m=pd.read_csv('data/merged.csv')
short={'서울특별시':'서울','부산광역시':'부산','대구광역시':'대구','인천광역시':'인천','광주광역시':'광주','대전광역시':'대전',
'울산광역시':'울산','세종특별자치시':'세종','경기도':'경기','강원특별자치도':'강원','충청북도':'충북','충청남도':'충남',
'전북특별자치도':'전북','전라남도':'전남','경상북도':'경북','경상남도':'경남','제주특별자치도':'제주'}
# 근거1
s=m.groupby('시도')['우울감경험률'].mean().sort_values()
fig,ax=plt.subplots(figsize=(9,5.6),dpi=150)
cols=[GRAY]*len(s); cols[0]=BLUE; cols[-1]=BLUE
ax.barh([short[i] for i in s.index],s.values,color=cols,height=0.62)
for i,v in enumerate(s.values):
    if i in (0,len(s)-1): ax.text(v+0.08,i,f'{v:.1f}%',va='center',color=INK,fontsize=10)
ax.axvline(m['우울감경험률'].mean(),color='#5f6368',lw=1,ls='--'); ax.text(m['우울감경험률'].mean()+0.05,len(s)-0.6,f"전국 시군구 평균 {m['우울감경험률'].mean():.1f}%",fontsize=9,color='#5f6368')
ax.set_xlabel('우울감 경험률 (%), 2022~2024 시군구 평균'); ax.set_title('근거 1 · 시도별 평균 우울감 경험률',loc='left')
ax.grid(axis='x',color='#eceff1'); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig('figs/fig1_sido.png'); plt.close()
# 근거2
r=m['1인가구비율'].corr(m['우울감경험률'])
fig,ax=plt.subplots(figsize=(9,5.6),dpi=150)
ax.scatter(m['1인가구비율'],m['우울감경험률'],s=16,color=BLUE,alpha=0.45,edgecolor='none')
b=np.polyfit(m['1인가구비율'],m['우울감경험률'],1); xs=np.linspace(m['1인가구비율'].min(),m['1인가구비율'].max(),50)
ax.plot(xs,np.polyval(b,xs),color=INK,lw=2)
ax.text(0.02,0.95,f'상관계수 r = {r:.2f}  (시군구 × 연도 {len(m)}개)',transform=ax.transAxes,fontsize=11,color=INK,va='top')
ax.set_xlabel('1인가구 비율 (%)'); ax.set_ylabel('우울감 경험률 (%)'); ax.set_title('근거 2 · 1인가구 비율과 우울감 경험률',loc='left')
ax.grid(color='#eceff1'); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig('figs/fig2_scatter.png'); plt.close()
# 근거3
fac={'스트레스 인지율':'스트레스인지율','1인가구 비율':'1인가구비율','독거노인가구 비율':'독거노인가구비율'}
cr={k:m[v].corr(m['우울감경험률']) for k,v in fac.items()}
fig,ax=plt.subplots(figsize=(9,4.2),dpi=150)
names=list(cr)[::-1]; vals=[cr[n] for n in names]
ax.barh(names,vals,color=[BLUE if v>0.3 else GRAY for v in vals],height=0.55)
for i,v in enumerate(vals): ax.text(v+(0.012 if v>=0 else -0.012),i,f'{v:+.2f}',va='center',ha='left' if v>=0 else 'right',color=INK,fontsize=11)
ax.axvline(0,color='#5f6368',lw=1); ax.set_xlim(-0.35,0.55)
ax.set_xlabel('우울감 경험률과의 상관계수 (r)'); ax.set_title('근거 3 · 어떤 요인이 우울감과 가장 관련 있을까?',loc='left')
ax.grid(axis='x',color='#eceff1'); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig('figs/fig3_corr.png'); plt.close()
# stats
print(s.round(2).to_string()); print('r1',round(r,3))
for y in (2022,2023,2024):
    d=m[m.연도==y]; print(y,{k:round(d[v].corr(d['우울감경험률']),2) for k,v in fac.items()})
print(cr)
q=pd.qcut(m['스트레스인지율'],4,labels=['하위25','2','3','상위25']); print(m.groupby(q,observed=True)['우울감경험률'].mean().round(2))
q=pd.qcut(m['1인가구비율'],4,labels=['하위25','2','3','상위25']); print(m.groupby(q,observed=True)['우울감경험률'].mean().round(2))
print(m.groupby('연도')[['우울감경험률','1인가구비율']].mean().round(2))
