# Known issues and diagnostic history

|Observation|Resolution or current boundary|
|---|---|
|Default Ubuntu WSL returned MountDisk/HCS/ERROR_PATH_NOT_FOUND|Used another Ubuntu Noble WSL2 environment. No disk was repaired, deleted or re-registered.|
|Windows loopback unreachable from WSL NAT|Used file handoff. No network listener changes.|
|An OSS CAD Suite bwrap script always exited 1|Prefer the real host package. The setup helper checks a namespace operation.|
|DrvFS pytest cache permissions|Disable the pytest cache plugin or run inside the Linux filesystem.|
|SQLite WAL disappeared during sampled disk measurement|Ignore disappearing files specifically. Original failed development run retained.|
|An internal valid signal collided with a ready-valid port|Reserve sp_ harness names. Initial failure retained.|
|PDR AIG generation rejected undefined constants|Bound UART indexing, map memories explicitly and lower undef to unconstrained symbolic drivers for PDR.|
|Counter equivalence induction could start in illegal states|Prove the range invariant with equality. Initial UNKNOWN recorded.|
|OpenROAD Tcl initialize_floorplan returned 139 in the wheel|Use the binding's InitFloorplan API and explicit database units. PDN domain spelling must be Core.|
|DRT-0349 unsupported LEF58 enclosures|Record warnings for mcon and via layers. Router counts do not include those checks.|
|Model used a signal before declaration, mixed formats, or exceeded the token cap|Retain failures. A manually constrained patch-only trial passed. No reliability estimate.|

Missing host dependencies, unreviewed contracts and namespace failures block the
relevant job. Inspect the stage's stderr and tool JSON. CLI exit 2 may indicate
an unfinished proof or a development run. Do not change assertions to suppress it.
