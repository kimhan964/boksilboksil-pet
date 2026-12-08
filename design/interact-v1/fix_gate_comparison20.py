from pathlib import Path
P=Path(__file__).resolve().parent;f=P/'run20.py';s=f.read_text(encoding='utf-8-sig')
s=s.replace("if len(summaries)==1 and summaries[0].endswith('failures=32'):","baseline_summaries=[x.strip() for x in (P/'test-logs'/b['log']).read_text(encoding='utf-8').splitlines() if x.startswith('POINTER_CARRY_STABILITY ')]\n   if len(summaries)==1 and summaries[0].endswith('failures=32') and baseline_summaries==[summaries[0].replace('failures=32','failures=0')]:")
s=s.replace("adjusted=[x for x in after if x not in expected]","adjusted=[x for x in after if x not in expected and x not in summaries]")
f.write_text(s,encoding='utf-8')
