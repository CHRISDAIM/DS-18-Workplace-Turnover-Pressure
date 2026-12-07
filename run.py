import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import fetch, publish

d = pd.read_csv(fetch("quits.csv","https://fred.stlouisfed.org/graph/fredgraph.csv?id=JTSQUL"),
                parse_dates=["observation_date"]).set_index("observation_date").JTSQUL.dropna().sort_index()
d = d.astype(float).asfreq("MS")
assert d.notna().all() and (d>0).all()
# Model only features already available by the prior observation period.
x=pd.DataFrame({"last":d.shift(1),"last3":d.shift(1).rolling(3).mean(),"seasonal":d.shift(12),"change":d.shift(1).diff(),
                "trend":d.shift(1).pct_change(12),"month":d.index.month,"target":d}).dropna()
x["sin"]=np.sin(2*np.pi*x.pop("month")/12)
x["cos"]=np.cos(2*np.pi*x.index.month/12)
cols=[c for c in x.columns if c!="target"]
records=[]
for i in range(96,len(x)):
    train=x.iloc[i-96:i]
    row=x.iloc[[i]]
    model=make_pipeline(StandardScaler(),Ridge(alpha=10)).fit(train[cols],train.target)
    records.append([x.index[i],float(row.target.iloc[0]),float(row["last"].iloc[0]),float(row.seasonal.iloc[0]),float(model.predict(row[cols])[0])])
res=pd.DataFrame(records,columns=["date","actual","persistence","seasonal_naive","ridge"])
err={col:float(mean_absolute_error(res.actual,res[col])) for col in res.columns[2:]}
best=min(err, key=err.get)
month=d.index[-1]
floor=float(d.iloc[-1])
# Conditional scenario math; not an estimated intervention effect.
scenario=[{"assumed_quit_pressure_change_pct":int(s*100),"scenario_national_quits_thousands":round(floor*(1+s),1)} for s in [-.15,-.05,0,.05,.15]]
body="""<p>Slide to explore a stipulated national change, not an estimated intervention effect.</p>
<label for="scenario">Assumed change (%)</label>
<input id="scenario" type="range" min="-30" max="30" value="0" oninput="document.getElementById('scenario-result').textContent=(Number(this.dataset.base)*(1+Number(this.value)/100)).toFixed(1)+'k quits ('+this.value+'%)'">
<output id="scenario-result"></output><script>const s=document.getElementById('scenario');s.dataset.base=BASE;s.oninput();</script>""".replace("BASE",str(floor))
publish("Workplace turnover pressure monitor",{"series":"BLS JOLTS total nonfarm quits in thousands, monthly seasonally adjusted",
"test_range":[str(res.date.iloc[0].date()),str(res.date.iloc[-1].date())],"rolling_test_months":len(res),"mae_thousands":err,"best_historical_method":best,
"scenario_reference_month":str(month.date()),"scenario_reference_quits_thousands":floor,"scenarios":scenario,
"limitations":"Monthly revised national series; pseudo-out-of-sample based on observation months, not original release vintages. National quits do not measure individual attrition or burnout. No overtime, compensation, tenure, or team evidence; do not use for individual employment actions."},body)
