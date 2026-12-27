"""Look up the matching yarn and Fabric API versions, then build one Minecraft version."""
import json, os, re, shutil, subprocess, sys, urllib.request

mc = os.environ["MC"]

def get(url):
    with urllib.request.urlopen(url) as response:
        return response.read().decode()

yarn = json.loads(get(f"https://meta.fabricmc.net/v2/versions/yarn/{mc}"))[0]["version"]
listing = get("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml")
api = [v for v in re.findall(r"<version>([^<]+)</version>", listing) if v.endswith("+" + mc)][-1]
print(f"minecraft={mc} yarn={yarn} fabric-api={api}", flush=True)
subprocess.check_call([sys.executable, "ci/port.py", mc])
args = [f"-Pmc={mc}", f"-Pyarn={yarn}", f"-PfabricApiVersion={api}"]
with open("gradle-args.txt", "w") as file:
    file.write(" ".join(args))
code = subprocess.call(["bash", "./gradlew", "build", "--no-daemon", "--console=plain", *args])
if code == 0:
    shutil.copy(f"build/libs/mend-iq-1.6.0+{mc}.jar", "out/")
sys.exit(code)
