import subprocess,sys
sys.path.insert(0,__import__("os").environ.get("CORPUS_WORK","work")+"/scripts")
from c2 import C2
from concurrent.futures import ThreadPoolExecutor
def f(d):
    p=subprocess.run(["curl","-sL","-m","15","-A","Mozilla/5.0 (X11; Linux x86_64)","-o","/dev/null","-w","%{http_code} %{url_effective} %{errormsg}","https://"+d+"/"],capture_output=True,text=True)
    return d+"\t"+p.stdout.strip()
with ThreadPoolExecutor(16) as ex:
    for x in ex.map(f,C2): print(x)
