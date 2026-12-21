pip install asn1tools
python3 - <<'PY'
import asn1tools
spec = asn1tools.compile_files(
    ["EN302637-2v141-CAM.asn", "TS102894-2v131-CDD.asn"], "uper"
)
PY
