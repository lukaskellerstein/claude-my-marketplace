const addDays=(d,n)=>{const x=new Date(d+"T00:00:00Z");x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)};
function range(first,last){const days=[first];while(days[days.length-1]<last&&days.length<100)days.push(addDays(days[days.length-1],1));return days}
for (const [a,b] of [["2026-01-01","2026-01-30"],["2026-01-01","2026-06-30"]]) { const r=range(a,b); console.log(a,b,"-> days sent:",r.length,"last:",r.at(-1)); }
