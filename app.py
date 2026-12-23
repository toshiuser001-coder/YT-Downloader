import os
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

    cookie_path = '/etc/secrets/cookies.txt'
    if not os.path.exists(cookie_path):
        cookie_path = 'cookies.txt'

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_template,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'noplaylist': True,
    }

    if os.path.exists(cookie_path):
        ydl_opts['cookiefile'] = cookie_path

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            base_filename = ydl.prepare_filename(info)
            mp3_filename = os.path.splitext(base_filename)[0] + '.mp3'

        @after_this_request
        def remove_file(response):
            try:
                if os.path.exists(mp3_filename):
                    os.remove(mp3_filename)
                if os.path.exists(temp_dir):
                    os.rmdir(temp_dir)
            except Exception as e:
                print(f"Error cleaning up: {e}")
            return response

        return send_file(
            mp3_filename,
            as_attachment=True,
            download_name=os.path.basename(mp3_filename)
        )

    except Exception as e:
        return f"အမှားအယွင်းဖြစ်ပွားပါသည်: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
