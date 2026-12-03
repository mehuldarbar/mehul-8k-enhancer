import os, subprocess, glob
import imageio_ffmpeg
from flask import Flask, request, render_template_string, send_from_directory

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

HTML = '''
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mehul Darbar Developer 🦁🚩 - 4K Video Enhancer</title>
<style>
  body { background: #090d16; color: #fff; font-family: 'Segoe UI', sans-serif; display: flex; justify-content: center; padding: 15px; margin: 0; }
  .card { background: #131a29; padding: 20px; border-radius: 16px; width: 100%; max-width: 440px; border: 1px solid #ff980066; box-shadow: 0 0 25px rgba(255,152,0,0.2); }
  h2 { color: #ff9800; text-align: center; margin-top: 0; margin-bottom: 4px; text-shadow: 0 0 10px rgba(255,152,0,0.4); }
  .sub { text-align: center; font-size: 12px; color: #00f2fe; margin-bottom: 15px; letter-spacing: 1px; }
  label { display: block; margin: 12px 0 5px; font-size: 13px; color: #94a3b8; }
  input[type="file"], select, button { width: 100%; padding: 12px; border-radius: 10px; border: none; font-size: 14px; }
  input[type="file"], select { background: #1e293b; color: #fff; }
  button { background: linear-gradient(90deg, #ff9800, #ff5722); color: #fff; font-weight: bold; margin-top: 18px; cursor: pointer; font-size: 15px; }
  .loader { display: none; margin: 15px auto; border: 4px solid #1e293b; border-top: 4px solid #ff9800; border-radius: 50%; width: 32px; height: 32px; animation: spin 1s linear infinite; }
  @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
  .preview-box { margin-top: 18px; background: #000; padding: 10px; border-radius: 12px; border: 1px solid #ff980044; }
  .preview-title { font-size: 13px; color: #ff9800; margin-bottom: 8px; text-align: center; font-weight: bold; }
  video { width: 100%; border-radius: 8px; max-height: 320px; display: block; }
  .dl { display: block; text-align: center; background: #00e676; color: #000; padding: 14px; border-radius: 10px; text-decoration: none; font-weight: bold; margin-top: 12px; }
  .note { font-size: 13px; color: #fbbf24; text-align: center; margin-top: 10px; }
  .footer { text-align: center; font-size: 11px; color: #64748b; margin-top: 15px; }
</style>
</head>
<body>
<div class="card">
  <h2>Mehul Darbar Developer 🦁🚩</h2>
  <div class="sub">AI 4K ULTRA VIDEO ENHANCER</div>
  <form method="POST" enctype="multipart/form-data" onsubmit="document.getElementById('spin').style.display='block'; document.getElementById('msg').innerText='4K Ultra HD Rendering chal rahi hai... Wait karein ⏳'">
    <label>1. Video Select Karein:</label>
    <input type="file" name="video" accept="video/*" required>
    
    <label>2. Output Quality:</label>
    <select name="res">
      <option value="3840:-2" selected>4K Ultra HD (3840p Pro)</option>
      <option value="1920:-2">1080p Full HD (Backup Fast)</option>
    </select>

    <label>3. Enhancement Mode:</label>
    <select name="mode">
      <option value="crisp">4K Pro Crisp (Topaz Sharpen + HDR)</option>
      <option value="ultra">4K Extreme Sharp + Vibrant Colors</option>
    </select>

    <button type="submit">🚀 Enhance to 4K & Preview</button>
  </form>

  <div class="loader" id="spin"></div>
  <div class="note" id="msg">{{ status }}</div>

  {% if out_file %}
    <div class="preview-box">
      <div class="preview-title">✨ 4K Enhanced Preview Ready</div>
      <video controls autoplay loop playsinline src="/preview/{{ out_file }}"></video>
      <a class="dl" href="/download/{{ out_file }}">⬇️ Save 4K Video</a>
    </div>
  {% endif %}
  <div class="footer">Powered by Mehul Darbar Developer 🦁🚩</div>
</div>
</body>
</html>
'''

def cleanup():
    for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
        for f in glob.glob(os.path.join(folder, '*')):
            try: os.remove(f)
            except: pass

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        cleanup()
        f = request.files['video']
        res = request.form['res']
        mode = request.form['mode']
        in_path = os.path.join(UPLOAD_FOLDER, "input.mp4")
        out_name = "MehulDarbar_4K_" + os.path.splitext(f.filename)[0] + ".mp4"
        out_path = os.path.join(OUTPUT_FOLDER, out_name)
        f.save(in_path)

        if mode == 'crisp':
            vf = f"scale={res}:flags=bilinear,unsharp=3:3:1.3:3:3:0.0,eq=contrast=1.12:saturation=1.24"
        else:
            vf = f"scale={res}:flags=bilinear,unsharp=3:3:1.6:3:3:0.0,eq=contrast=1.16:saturation=1.35:brightness=0.02"

        cmd = [
            FFMPEG_EXE, '-y', '-threads', '1', '-i', in_path,
            '-vf', vf, '-c:v', 'libx264', '-crf', '21',
            '-preset', 'ultrafast', '-maxrate', '5M', '-bufsize', '2M',
            '-c:a', 'copy', out_path
        ]
        subprocess.run(cmd)
        if os.path.exists(in_path): os.remove(in_path)
        return render_template_string(HTML, status="4K Video Ready! Neeche Preview dekhein ✅", out_file=out_name)
    return render_template_string(HTML, status="Video chunein aur Enhance to 4K dabayein", out_file=None)

@app.route('/preview/<filename>')
def preview(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)

@app.route('/download/<filename>')
def download(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
