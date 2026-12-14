from runtime import SEED, verify, unpack, Path, json
import sys
deb = Path(sys.argv[1])
verify(deb,json.loads(Path('config/latest.json').read_text())['platforms']['linux-x86_64-deb']['signature'],SEED)
unpack(deb,Path(sys.argv[2]))
