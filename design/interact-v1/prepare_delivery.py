from pathlib import Path
P=Path(__file__).resolve().parent
s=(P.parent/'idle-v1/install19/install_prepared19.py').read_text(encoding='utf-8')
s=s.replace('ROOT=P.parents[2]','ROOT=P.parents[1]').replace('53c68e6048a1d05900f58959b2518c9f791f9f4805584f5026ad162931c1e854','12786576c5058d2f1d8ea8fc74b11984b1e76907267844ab7b9b2d623295c379')
s=s.replace('candidate19','candidate20').replace('install_prepared19','install_prepared20').replace('from run19','from run20').replace('v1-idle19-20261130','v1-interact20-20261201').replace('IDLE19','INTERACT20').replace('idle19_hotpatches','interact20_hotpatches').replace("'idle_banks':31","'interaction_version':20")
s=s.replace("['idle19_test','smooth18_test','commerce_access_test','walk_gait_v1_test']","['interact20_test','idle19_test','smooth18_test','commerce_access_test','walk_gait_v1_test']")
s=s.replace("'render_idle.png','render_outfits.png','render_transition.png'","'render_interactions_1.png','render_interactions_2.png','render_interactions_3.png','render_interactions_4.png','interact_preview.webp'")
s=s.replace(" assert load(P/'geometry-checks.json')['status']=='PASS','Geometry/clothing gate failed'"," assert load(P/'geometry-checks.json')['status']=='PASS','Geometry/clothing gate failed'\n assert load(P/'interaction-results.json')['status']=='PASS','Interaction tests failed'\n assert load(P/'requirements-review.json')['status']=='PASS','Unresolved interaction requirements; Claude review required'")
(P/'install_prepared20.py').write_text(s,encoding='utf-8')
# Render unchanged zero state with and without the new metadata.
s=(P.parent/'idle-v1/install19/render19.gd').read_text(encoding='utf-8')
a=s.index('\t\t\tvar cycle=');b=s.index('\t\t\tview.free()',a)
s=s[:a]+s[b:]
s=s.replace('await snap(view,m,name+"-zero")','if FileAccess.file_exists("res://scripts/player_interaction.gd"):\n\t\t\t\tvar interaction=load("res://scripts/player_interaction.gd").new()\n\t\t\t\tinteraction.advance(m,0)\n\t\t\tawait snap(view,m,name+"-zero")')
(P/'render_zero.gd').write_text(s,encoding='utf-8')
s=(P.parent/'idle-v1/install19/render19.py').read_text(encoding='utf-8').replace('ROOT=P.parents[2]','ROOT=P.parents[1]').replace("P/'renders'/tag","P/'zero-renders'/tag").replace('candidate19.pck','candidate20.pck').replace('render19.gd','render_zero.gd').replace("'render-'+tag+'.log'","'zero-'+tag+'.log'")
(P/'render_zero.py').write_text(s,encoding='utf-8')
