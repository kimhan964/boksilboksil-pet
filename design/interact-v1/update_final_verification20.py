from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'verify_revision_artifacts20.py';s=f.read_text(encoding='utf-8-sig').replace('[25,49,65,123,171]','[25,49,65,99,137,174,192]')
s=s.replace("'actual input preview'", "'actual input preview','exit-only fast pass with button latch, stop/deceleration rejection and segment-circle test','preview gap <=1.5s and slow bilateral gaze'")
f.write_text(s,encoding='utf-8')
f=P/'finalize20.py';s=f.read_text(encoding='utf-8-sig').replace("'preview-webp-123.png','preview-gif-171.png'", "'preview-webp-99.png','preview-gif-137.png','preview-webp-174.png','preview-gif-192.png'")
s=s.replace('Speech clipping repaired while retaining exactly 2x crop scale.','Speech clipping repaired while retaining exactly 2x crop scale. Wave idle trimmed to 1.3s; slow cursor travel gives both gaze facings with zero pass startles.')
f.write_text(s,encoding='utf-8')
