import os
from dotenv import load_dotenv

from main import VideoInspirationFinderApp

load_dotenv()

def main():
    api_key = os.getenv("YOUTUBE_API_KEY")

    if not api_key:
        print("YOUTUBE_API_KEY not found")
        return

    app = VideoInspirationFinderApp(api_key)
    app.search_and_save_coding_videos()

if __name__ == "__main__":
    main()