import subprocess
import os

def convert_yt_to_mp3(yt_url: str, output_path: str = None):
    """Converts a YouTube video to MP3 format and saves it to the specified output path."""
    if output_path is None:
        raise ValueError("Output path must be specified.")
        output_path = os.getcwd()  # Default to current working directory

    # Use yt-dlp to download and convert the YouTube video to MP3
    command = [
        "yt-dlp",
        "-x", "--audio-format", "mp3",
        "-o", os.path.join(output_path, "%(title)s.%(ext)s"),
        yt_url
    ]
    
    try:
        subprocess.run(command, check=True)
        print(f"Successfully downloaded and converted {yt_url} to MP3.")
    except subprocess.CalledProcessError as e:
        print(f"Error during conversion: {e}")

def add_mp3_to_local_mac_library(file_path: str, playlist_name: str = None):
    """Adds a local MP3 file to the macOS Music App library and an optional playlist."""
    absolute_path = os.path.abspath(file_path)
    
    # Base AppleScript to add the file to the local library
    applescript = f'''
    tell application "Music"
        set newTrack to add POSIX file "{absolute_path}"
    '''
    
    # Optional: Add it straight to a specific local playlist
    if playlist_name:
        applescript += f'''
        if user playlist "{playlist_name}" exists then
            duplicate newTrack to user playlist "{playlist_name}"
        else
            set newPlaylist to make new user playlist with properties {{name:"{playlist_name}"}}
            duplicate newTrack to newPlaylist
        end if
        '''
        
    applescript += '\nend tell'
    
    # Execute the AppleScript via subprocess
    try:
        subprocess.run(["osascript", "-e", applescript], check=True)
        print(f"Successfully added {file_path} to local Music library.")
    except subprocess.CalledProcessError as e:
        print(f"Error adding file: {e}")

convert_yt_to_mp3("https://www.youtube.com/watch?v=T6GkevdOkE0&list=RDT6GkevdOkE0&start_radio=1", "russian.mp3")
add_mp3_to_local_mac_library("russian.mp3", "local")
