"""Read exported observations and apply documented source-review correction."""
import json
from data_paths import DATA as OUT

def reviewed_hud():
    """Apply a source-only visual correction without destroying matcher scores."""
    doc=json.loads((OUT/'hud_pixels.json').read_text())
    for f in [662,663,664]:
        row=doc['rows'][f];row['automatic_az_deg']=row['az_deg'];row['az_deg']=-19.
    doc['transitions']=[f for f in range(1,len(doc['rows'])) if doc['rows'][f]['az_deg']!=doc['rows'][f-1]['az_deg']]
    doc['source_review_corrections']=[{'frames':[662,663,664],'az_deg':-19.,
        'basis':'Full source frames show 19 L through664; first18 L at665. Automatic template transition662 rejected independently of geometry.'}]
    return doc

