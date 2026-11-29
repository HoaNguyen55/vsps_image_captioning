# adapter notes (UTC)
- 14:3xZ start (CC-547a read in full). w25_adapt.py written; selftest ok (laptop, ~40 s, synthetic images).
- 2026-11-29T14:54:16Z host_w25.sh + test (4 cases pass); w25code.tar 40f26e9d (bundle imports from an extracted copy; K.ids ut2402 = 2402); names: restval 30,504, pool 4,172 train2014. Mutants running.
- 2026-11-29T15:04:30Z mutants round 1: 24/26 killed; added tests (KV file with an unreadable row; query id outside Karpathy train with its image present); selftest ok; mutants round 2 running.
- 2026-11-29T15:20:04Z mutants round 2: 26/26 killed; selftest ok from extracted bundle; wrapper test 4/4; ADAPTER_RECORD.md written.
