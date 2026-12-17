"""Sensitivity of the follower supply, not a prediction of the actual electronics.
12 V C018 model endpoints from the manufacturer. Unknown resistance, boundary conditions
and load-current nonlinearity must be measured. Do not use results to set protection."""
from trial import *
path=Path('03_analysis')/'electrical';path.mkdir(exist_ok=True)
NOMINAL=12.
I0=.180
ILOCK=2.7
LOCK=30.*9.80665/100.
SLOPE=(ILOCK-I0)/LOCK
RSEG=[.020,.050,.090]
def simulate(tr):
 h=history(tr,100)
 force=demand(tr,h,100.)
 x=h['t'];dt=1./h['Hz']
 # Representative mu=0.45, rail drag=0.12, 100 g incl 1.50 service factor.
 # Keep the jaw at that demand throughout the entire path to bound duration.
 with open('03_analysis/grip/friction.csv',encoding='utf-8-sig') as f:
  rows=csv.DictReader(f)
  row=next(r for r in rows if all(abs(float(r[k])-v)<1.e-6 for k,v in [('mu_surface',.45),('mu_guide',.12),('offset_about_normal_mm',0),('offset_across_gap_mm',0)]))
 # Use the larger of simplified quasistatic and time-resolved contact estimates.
 pt=max(float(row['shaft_torque_Nm']),text_json(D3/'grip/contact_model.json')['cases'][tr.name]['central']['shaft_Nm'])
 tau=np.column_stack((force['reserved'],np.full_like(x,pt)))
 ref=I0+SLOPE*tau
 main=ref.sum(axis=1)
 segments=np.cumsum(ref[:,::-1],axis=1)[:,::-1]
 rth={}
 for resistance in RSEG:
  drop=np.cumsum(segments,axis=1)*resistance
  heat=segments**2*resistance
  worst=drop[:,-1].argmax()
  rth[str(resistance)]=dict(drop_by_servo_peak_V=drop.max(axis=0),lowest_at_J6=NOMINAL-drop[worst,-1],peak_drop_s=x[worst],
          cable_rms_heat_W=heat[:-1].mean(axis=0),cable_integral_J=heat[:-1].sum(axis=0)*dt,
          peak_all_leads_W=heat.sum(axis=1).max())
 # report pure sensitivity to same static torque history scaled by available voltage
 # v: Tnom(v)=Tnom(12V) * v/12, a hypothesis, not datasheet calibration.
  rth[str(resistance)]['linear_torque_screen_ratio']=(tau/TRATED/(1.-drop/NOMINAL)).max(axis=0)
 rms=np.sqrt((ref[:-1]**2).mean(axis=0))
 # Locked-rotor electrical resistance toy model; PWM, gearbox and driver losses unknown.
 # The first 60 s of a continuously repeated trial with no idle break.
 req=NOMINAL/ILOCK
 pm=ref**2*req
 e=pm[:-1].sum(axis=0)*dt
 warm=[]
 for R,C in [(8.,30.),(18.,15.)]:
  cool=np.exp(-dt/(R*C))
  prev=np.zeros(6)
  for j in range(int(60/dt)):
   prev=prev*cool+pm[j%(len(x)-1)]*R*(1.-cool)
   if j+1 in [int(10/dt),int(60/dt)]:
    warm.append(dict(at_s=(j+1)*dt,thermal_resistance_assumed_K_W=R,capacity_assumed_J_K=C,delta_nominal_K=prev))
 table(path/(tr.name+'.csv'),['s','stage','loaded']+[k+str(i+1) for k in ['reserve_Nm_','estimated_A_','upstream_A_'] for i in range(6)], np.column_stack((x,h['stage'],h['on'].astype(int),tau,ref,segments)))
 return dict(test=tr.name,nom_12V=True,grip_assumption_Nm=pt,peak_simultaneous_A=main.max(),peak_s=x[main.argmax()],
  motor_rms_A=rms,average_supplied_A=main[:-1].mean(),peak_per_axis_not_simultaneous_A=ref.max(axis=0),
  model_input_Wh=main[:-1].sum()*NOMINAL*dt/3600.,I2R_motor_proxy_J=e,delta_T_proxy=warm,
  daisy_chain=rth,source_headroom_per_ohm_V=main.max(),additional_peak_if_J6_fully_stalled_A=ILOCK-ref[0,5])
if __name__=='__main__':
 report={}
 for tr in testset():
  r=simulate(tr)
  print(tr.name,round(r['peak_simultaneous_A'],3),np.round([q['lowest_at_J6'] for q in r['daisy_chain'].values()],3),round(r['model_input_Wh'],4),round(max(r['delta_T_proxy'][-1]['delta_nominal_K']),3),flush=True)
  report[tr.name]=r
 save_json(path/'current.json',dict(model='C018 x6 only; 12 V ideal controller terminals; does not cover leader, supply cable, PCB, camera, starts, stalls or measured temperature. Unit current linearly interpolated from 0.18 A to 2.7 A at 2.942 Nm. Includes gravitational and acceleration reserves. J6 assumes steady demand even while open. Rseg includes one outgoing and returning segment with contact losses. Sensitivity only. Repeated first-order I²R lumped heating toy model with no calibration. No unlimited holding or power supply rating inferred.',
 references=['https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/','https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/'],
 six_simultaneous_stall_A_reference_only=ILOCK*6,six_rated_static_proxy_A=6*(I0+SLOPE*TRATED),
 six_moving_no_load_catalogue_A=I0*6,base_resistance_assumptions=RSEG,cases=report))
