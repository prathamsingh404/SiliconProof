#!/usr/bin/env bash
# Source this from a user-owned Python virtual environment on Ubuntu 24.04 x64.
set -eu
export SP_ROAD="${SP_ROAD:-$HOME/.local/share/siliconproof/openroad}"
export SP_SKY="${SP_SKY:-$HOME/.local/share/siliconproof/sky}"
mkdir -p "$SP_SKY" "$SP_ROAD"
(
cd "$SP_SKY"
python -m pip download --no-deps --only-binary=:all: openroad==0.0.1
wheel=openroad-0.0.1-cp310-abi3-manylinux_2_38_x86_64.whl
echo "4f6b8f946720b29e456828880bdacf065f1d543be6e42123159f03e25913acf6  $wheel" | sha256sum -c -
python -m pip install --no-deps --target "$SP_ROAD" "$wheel"
base=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/122fe36e0a435d654791eea9ac736360b24ab3b3/flow/platforms
for f in sky130hd/lef/sky130_fd_sc_hd.tlef sky130hd/lef/sky130_fd_sc_hd_merged.lef sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib sky130hs/rcx_patterns.rules
do
  curl -fsSLO "$base/$f"
done
)
