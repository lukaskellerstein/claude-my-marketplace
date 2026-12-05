import json,sys
for f in sys.argv[1:]:
    d=json.load(open(f))
    print(f"{f.split('/')[-1]}: sid={d.get('session_id')} cost={d.get('total_cost_usd',0):.2f} min={d.get('duration_ms',0)/60000:.1f} turns={d.get('num_turns')} denials={len(d.get('permission_denials',[]))}")
    for x in d.get('permission_denials',[]): print('   denied:', json.dumps(x.get('tool_input'))[:250])
