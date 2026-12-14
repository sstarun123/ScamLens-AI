from io import BytesIO
from urllib.request import Request, urlopen
from zipfile import ZipFile
from src.config import DATA_DIR, DATA_FILE

URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if DATA_FILE.exists():
        print(f"Dataset already exists: {DATA_FILE}")
        return
    request = Request(URL, headers={"User-Agent": "ScamLensAI/1.0"})
    print("Downloading UCI SMS Spam Collection...")
    with urlopen(request, timeout=60) as response:
        raw = response.read()
    with ZipFile(BytesIO(raw)) as archive:
        member = next((n for n in archive.namelist()
                       if n.lower().endswith("smsspamcollection")), None)
        if member is None:
            raise RuntimeError("SMSSpamCollection not found in downloaded archive.")
        DATA_FILE.write_bytes(archive.read(member))
    print(f"Dataset saved to {DATA_FILE}")

if __name__ == "__main__":
    main()
