import subprocess
import sys

SPIDERS = [
    "laptopclinic",
    "phoneplacekenya",
    "masoko",
    "jumia",
]

def run():
    for spider in SPIDERS:
        print(f"\n=== Running spider: {spider} ===\n")
        cmd = [
            sys.executable,
            "-m",
            "scrapy",
            "crawl",
            spider,
            "-O",
            f"output/{spider}.jsonl",
        ]
        subprocess.run(cmd, check=True)

if __name__ == "__main__":
    run()
