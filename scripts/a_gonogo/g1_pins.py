"""Facts of registration A-GONOGO recorded at G1 (PREREG 10.5, 10.6, 17); written by the G1 builder, read by gonogo.py.

SIDECAR_SHA256: {repository path: sha256} of the six .preds.json.sha256 sidecars of the second backbone's outputs
                (bytes hashed, nothing parsed; G1 checklist item 5).
EXECUTED_CLOSURE: {repository path: git blob id} of every file under the repository root in sys.modules after the
                  T9 pass (G1 checklist item 3). `run` refuses while either is None.
"""
SIDECAR_SHA256 = None
EXECUTED_CLOSURE = None
