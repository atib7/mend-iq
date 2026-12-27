"""Look up the matching yarn and Fabric API versions, then build one Minecraft version."""
import json, os, re, shutil, subprocess, sys, urllib.request

mc, overlay = os.environ["MC"], os.environ.get("OVERLAY", "")

def get(url):
    with urllib.request.urlopen(url) as response:
        return response.read().decode()

yarn = json.loads(get(f"https://meta.fabricmc.net/v2/versions/yarn/{mc}"))[0]["version"]
listing = get("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml")
api = [v for v in re.findall(r"<version>([^<]+)</version>", listing) if v.endswith("+" + mc)][-1]
print(f"minecraft={mc} yarn={yarn} fabric-api={api} overlay={overlay}", flush=True)
code = subprocess.call(["bash", "./gradlew", "build", "--no-daemon", "--console=plain",
                        f"-Pmc={mc}", f"-Pyarn={yarn}", f"-PfabricApiVersion={api}", f"-Poverlay={overlay}"])
if code == 0:
    shutil.copy(f"build/libs/mend-iq-1.6.0+{mc}.jar", "out/")
sys.exit(code)
