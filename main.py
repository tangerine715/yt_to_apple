import argparse
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

from yt_dlp import YoutubeDL
from yt_dlp.extractor.youtube import YoutubeIE
from yt_dlp.utils import DownloadError, ExtractorError
from moviepy import VideoFileClip


def download_youtube_mp3(video_url: str, custom_filename: str) -> Path:
    """Download one YouTube video as an MP3 next to this file."""
    return _download_mp3(video_url, custom_filename, Path(__file__).resolve().parent)


def _download_mp3(video_url: str, custom_filename: str, directory: Path) -> Path:
    name = custom_filename.strip()
    if not name or name in (".", "..") or any(char in name for char in "/\\\0"):
        raise ValueError("Enter a filename without directory components.")
    if not name.lower().endswith(".mp3"):
        name += ".mp3"
    if name.lower() == ".mp3":
        raise ValueError("Enter a filename before the .mp3 extension.")

    try:
        video_id = YoutubeIE.extract_id(video_url.strip())
    except ExtractorError as exc:
        raise ValueError("Enter a single YouTube video URL or video ID.") from exc

    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / name
    with TemporaryDirectory(dir=directory) as temp_dir:
        options = {
            "format": "bestaudio/best",
            "noplaylist": True,
            "js_runtimes": {"deno": {}, "node": {}},
            "remote_components": ["ejs:github"],
            "paths": {"home": temp_dir},
            "outtmpl": "audio.%(ext)s",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        }
        with YoutubeDL(options) as ydl:
            ydl.download([f"https://www.youtube.com/watch?v={video_id}"])
        mp3 = Path(temp_dir) / "audio.mp3"
        if not mp3.is_file() or mp3.stat().st_size == 0:
            raise DownloadError("The download did not produce an MP3.")
        mp3.replace(destination)

    return destination

def add_mp3_to_local_mac_library(
    file_path: str | Path, playlist_name: str | None = None
) -> None:
    """Import an MP3 into Music and optionally add it to a playlist."""
    applescript = """
    on run argv
        set audioFile to POSIX file (item 1 of argv)
        tell application "Music"
            if (count of argv) is 1 then
                add audioFile
            else
                set playlistName to item 2 of argv
                if user playlist playlistName exists then
                    set targetPlaylist to user playlist playlistName
                else
                    set targetPlaylist to make new user playlist with properties {name:playlistName}
                end if
                add audioFile to targetPlaylist
            end if
        end tell
    end run
    """
    command = ["osascript", "-e", applescript, os.path.abspath(file_path)]
    if playlist_name is not None:
        command.append(playlist_name)
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)

def main(video, filename, playlist=None):
    try:
        if playlist is None:
            saved_path = download_youtube_mp3(video, filename)
        else:
            # Keep the source available when Music is configured to reference files in place.
            imports = Path.home() / "Music" / "yt-to-apple"
            imports.mkdir(parents=True, exist_ok=True)
            track_directory = Path(mkdtemp(dir=imports))
            try:
                saved_path = _download_mp3(video, filename, track_directory)
            except (DownloadError, OSError, ValueError):
                track_directory.rmdir()
                raise
    except (DownloadError, OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Saved to {saved_path}")
    if playlist is not None:
        try:
            add_mp3_to_local_mac_library(saved_path, playlist)
        except (OSError, subprocess.CalledProcessError) as exc:
            parser.exit(1, f"MP3 saved, but Music import failed: {exc}\n")
        print(f"Added to Music playlist {playlist!r}")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Save YouTube audio as an MP3 and optionally import it into Music.")
    parser.add_argument("playlist", nargs="?", help="Apple Music playlist name")
    parser.add_argument("video", help="YouTube video URL or ID")
    parser.add_argument("filename", help="Output filename, with or without .mp3")
    args = parser.parse_args()
    if args.playlist is None:
        main(args.video, args.filename)
    else:
        main(args.video, args.filename, args.playlist)

# main(video = "https://www.youtube.com/watch?v=k3Yk6FrjMkQ&list=RDk3Yk6FrjMkQ&start_radio=1", filename = "Say So", playlist = "local")