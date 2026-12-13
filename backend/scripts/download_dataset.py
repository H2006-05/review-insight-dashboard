from pathlib import Path
from urllib.request import urlopen


URL = "https://raw.githubusercontent.com/SophonPlus/ChineseNlpCorpus/master/datasets/ChnSentiCorp_htl_all/ChnSentiCorp_htl_all.csv"
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "ChnSentiCorp_htl_all.csv"


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(URL, timeout=60) as response, OUTPUT.open("wb") as output:
        output.write(response.read())
    print("Downloaded dataset to", OUTPUT)
    print("Review its source terms before redistributing the data.")


if __name__ == "__main__":
    main()
