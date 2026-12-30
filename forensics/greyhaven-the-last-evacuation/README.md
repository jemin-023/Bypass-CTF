# Greyhaven: The Last Evacuation

**Category:** Forensics · **Points:** 150

## Challenge Overview

The quarantine zone of Greyhaven fell silent on September 17, 2034. An evacuation register went out through the last relay, and the recovered copies contradict one another. Thirteen collections of evidence are given, with four investigation questions whose answers make the flag.

## Approach

Find the dispatches in the incident report's scope, then follow each through all four questions. Only one chain holds up.

Scope: ISSUED / WEST / EVACUATION dispatches, seal ending 7C2F, inside 19:28:55-19:29:20 UTC. Three fit.
| Dispatch | Outcome |
|---|---|
| DS-224E33C1DD (QZ-C835B-7C2F) | full chain holds |
| DS-9B021E7D45 (QZ-58AB1-7C2F) | no closure with both roles accepted (GATE_REVIEW withdrawn) |
| DS-A6FFD1072B (QZ-F6761-7C2F) | journal only STAGED / ROLLED_BACK |

## Evidence for each answer

1. run_id RUN-19B7067568: session SS-F30D92BCCF is GRANTED + VERIFIED with an active badge BD-0E3521;
   EXPORT_COMMIT is 30 s after login once the workstation clock offset is removed.
2. ack_id ACK-59B72360AA: mail MID-C987D7F5AE ACCEPTED -> COMPLETE download DL-2830B5793CD705BD on SCAN-FD31
   -> FINAL scan CAP-F69D7BBA0C -> pcap ACK (not the earlier NACK ACK-27E8293256) from 192.0.2.30.
3. archive_key AK-6D62D1450D: recorder R001F.REC (REC-498A4C4B2F) -> COMMITTED TX-144084BA9D,
   BND-FD06446135 rev 10 -> exactly one fragment combination matches the SHA-256.
4. closure_id CL-0B39B69950: latest VERIFIED snapshot before the 20:00 blackout (M-CC6B1CD9.json, hash matches)
   is MAN-4D43AA2C13; MEDICAL_REVIEW and GATE_REVIEW both ACCEPTED under this id. CL-8C58F615E3 has GATE withdrawn.

A NORTH-gate evacuation dispatch (DS-B673230C96, also ...7C2F, 19:29:13) also has a complete chain; only the
incident report's "west-gate" excludes it. Most other issued dispatches close cleanly too, so scoping decides it.

Note: SHA256SUMS.txt matches every file except README.md.

## Decryption Script

```
python3 -I solve.py <unpacked_zip_dir>
```

Read-only; the full trace is in `chain_output.txt`.

## Flag

`BYPASS_CTF{RUN-19B7067568_ACK-59B72360AA_AK-6D62D1450D_CL-0B39B69950}`
