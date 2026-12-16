from pathlib import Path
import json,sys,hashlib
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import prepare_udyam_times_release as release

def test_review_bundle_is_explicit_and_non_destructive(tmp_path):
    output=tmp_path/"release"
    original=release.DEFAULT.read_bytes()
    with pytest.raises(ValueError):release.prepare(release.DEFAULT,output,False)
    assert not output.exists()
    m=release.prepare(release.DEFAULT,output,True)
    payload=(output/"udyam-times.json").read_bytes()
    assert hashlib.sha256(payload).hexdigest()==m["release_sha256"]
    assert m["publication"]=="manual_approval_required"
    assert all(a["source_id"]!="rbi" for a in json.loads(payload)["articles"])
    assert release.DEFAULT.read_bytes()==original
    with pytest.raises(ValueError):release.prepare(release.DEFAULT,output,True)
