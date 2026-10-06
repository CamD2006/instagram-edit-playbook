#!/bin/zsh
# Measure every frame of the segments where Michael appears (clean_measure.py), in parallel, under nice.
# Then: clean_runs.py <segment names...>  ->  $CLEAN_DIR/runs_draft.json, and clean_verify.py for sheets.
# Env: MP_PY (python of the MediaPipe venv), TOWNHALL, UFCR_BACK, CLEAN_DIR (see tools/config.py).
setopt err_exit
HERE=${0:A:h}
PY=${MP_PY:-~/UFCR_ANDRE_SWAP/.venv_mp/bin/python}
FOOTAGE_ROOT=${FOOTAGE_ROOT:-/Volumes/FOOTAGE}
UFCR_BACK=${UFCR_BACK:-$FOOTAGE_ROOT/Editor/UFCR_BACK}
TH=${TOWNHALL:-$UFCR_BACK/source/townhall.mp4}
CLEAN_DIR=${CLEAN_DIR:-~/UFCR_ANDRE_SWAP/work/clean}
mkdir -p $CLEAN_DIR
run() { nice -n 12 $PY $HERE/clean_measure.py "$@" 2>&1 | grep -E "frames @|Error|Traceback" >> $CLEAN_DIR/run_all.log; }
# segment                         src   t0    t1    out                         detection scale
run $TH 8450 8519 $CLEAN_DIR/th_close.npz 0.5 &     # town hall close-up at the end of the night
run $TH 0 66 $CLEAN_DIR/th_open.npz 0.5 &           # his opening remarks
run $UFCR_BACK/source/x/mardin.mp4 0 25.6 $CLEAN_DIR/mardin.npz 1.0 &
wait
echo ALLDONE >> $CLEAN_DIR/run_all.log
