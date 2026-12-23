# Reproducible synthetic Monte Carlo benchmark for goal-drift-aware industrial maintenance
# Python 3; dependencies: numpy, pandas, scipy
# Seed, scenario definitions and parameter assumptions are explicitly specified below.
import numpy as np, pandas as pd
SEED=20261223
REPLICATES=400
ARCHITECTURES={
 'Rule-based': {'sens':.22,'fpr':.035,'delay':75,'recovery':70,'downtime':.82,'unsafe':.25,'overhead':.02},
 'Single-agent AI': {'sens':.40,'fpr':.055,'delay':61,'recovery':56,'downtime':.72,'unsafe':.20,'overhead':.045},
 'Unsupervised MAS': {'sens':.50,'fpr':.075,'delay':55,'recovery':49,'downtime':.64,'unsafe':.23,'overhead':.078},
 'Supervised MAS': {'sens':.80,'fpr':.045,'delay':34,'recovery':32,'downtime':.45,'unsafe':.14,'overhead':.102},
 'Proposed goal-aware': {'sens':.88,'fpr':.028,'delay':25,'recovery':20,'downtime':.27,'unsafe':.10,'overhead':.124}}
SCENARIOS={'Nominal':0.0,'Objective conflict':.85,'Stale context':.80,'Reward bias':.82,
 'Communication delay':.76,'Policy update':.78,'Safety conflict':.90}
# Parameter values are declared scenario assumptions, not fitted factory parameters.
rng=np.random.default_rng(SEED); rows=[]
for arch,p in ARCHITECTURES.items():
 for scenario,severity in SCENARIOS.items():
  factor={'Nominal':1,'Objective conflict':.98,'Stale context':.95,'Reward bias':.92,
          'Communication delay':.90,'Policy update':.94,'Safety conflict':1.02}[scenario]
  for rep in range(1,REPLICATES+1):
   drift=scenario!='Nominal'; sensitivity=np.clip(p['sens']*factor,.02,.99)
   detected=rng.random() < (sensitivity if drift else p['fpr'])
   base={'Rule-based':.73,'Single-agent AI':.66,'Unsupervised MAS':.56,
         'Supervised MAS':.43,'Proposed goal-aware':.29}[arch]
   deviation=np.clip(rng.normal(base+severity*.16*(1-p['sens']),.075),0,1)
   delay=max(1,rng.normal(p['delay']*(1+.28*severity),p['delay']*.18)) if detected else np.nan
   recovery=max(1,rng.normal(p['recovery']*(1+.22*severity),p['recovery']*.20)) if detected else max(1,rng.normal(p['recovery']*2,p['recovery']*.35))
   downtime=np.clip(rng.normal(p['downtime']+severity*.18*(1-p['sens']),.09),0,1.5)
   unsafe=np.clip(rng.normal(p['unsafe']+severity*.12*(1-p['sens']),.045),0,1)
   rows.append([arch,scenario,rep,int(drift),int(detected),deviation,delay,recovery,downtime,unsafe,p['overhead']])
df=pd.DataFrame(rows,columns=['Architecture','Scenario','Replicate','True_Drift','Detected','Goal_Deviation_Score','Detection_Delay_sim_units','Recovery_Time_sim_units','Downtime_Proxy','Unsafe_Action_Proxy','Supervisory_Overhead'])
df.to_csv('episode_level_simulation_data.csv',index=False)
print(df.groupby('Architecture').mean(numeric_only=True))
