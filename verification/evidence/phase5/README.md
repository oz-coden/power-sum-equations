# Phase 5 verification evidence

[Execution manifest](execution-manifest.json) binds committed validation sources, input hash, accepted Phase4 tree and evidence hashes. The reports are implementation-owner checks, not independent audits.

- `self-verification.json.gz`: 34 retained and5 added checks, committed source34103b02c118cb29e09b907b9f32a47af71d8ada.
- `browser-tours.json.gz`: all10 real-HTTP views, exact provenance, restore, selected source record and3059 exported rows.
- `boundary-browser.json.gz`: unchanged boundary checker/UI over572 cells and23 malformed variants.
- Two PNGs show actual prime-power and square-difference views.

Local transient path prefixes are replaced with explicit tokens in the published reports. The source binding and all mathematical results remain unchanged. Browser runs perform deterministic state assertions; wall times are observations, not speed guarantees. The source code remains available at verification/browser_phase5.py and verification/browser_boundary4.py. CI artifacts provide a separate report for the final PR head.
