import os
import shutil
import tempfile
from flask import Flask, render_template, request, send_file, after_this_request
import yt_dlp

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    url = request.form.get('url', '').strip()
    if not url or ('youtube.com' not in url and 'youtu.be' not in url):
        return "ကျေးဇူးပြု၍ မှန်ကန်သော YouTube Link ကိုသာ ထည့်ပေးပါ။", 400

    temp_dir = tempfile.mkdtemp()
    output_template = os.path.join(temp_dir, '%(title)s.%(ext)s')

    ydl_opts = {
        'format': 'bestaudio*/best',
        'outtmpl': output_template,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'noplaylist': True,
    }

    # Read-only ဖြစ်နေတဲ့ cookies.txt ကို ရေးလို့ရတဲ့ temp_dir ထဲ ကူးယူခြင်း
    source_cookie = '/etc/secrets/cookies.txt'
    if not os.path.exists(source_cookie):
        source_cookie = 'cookies.txt'

    if os.path.exists(source_cookie):
        writable_cookie = os.path.join(temp_dir, 'cookies.txt')
        shutil.copy(source_cookie, writable_cookie)
        ydl_opts['cookiefile'] = writable_cookie

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            base_filename = ydl.prepare_filename(info)
            mp3_filename = os.path.splitext(base_filename)[0] + '.mp3'

        @after_this_request
        def remove_file(response):
            try:
                shutil.rmtree(temp_dir, ignore_errors=True)
            except Exception as e:
                print(f"Error cleaning up: {e}")
            return response

        return send_file(
            mp3_filename,
            as_attachment=True,
            download_name=os.path.basename(mp3_filename)
        )

    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        return f"အမှားအယွင်းဖြစ်ပွားပါသည်: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
