from flask import Flask, render_template_string
import serial
import threading
import pyttsx3

app = Flask(__name__)

# CHANGE IF NEEDED
ser = serial.Serial('COM3', 115200, timeout=1)

current_message = "Waiting for gesture..."
last_spoken = ""

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Smart Gesture Communication Glove</title>
<meta http-equiv="refresh" content="0.5">

<style>
body{
    background:#f4f6f8;
    font-family:Arial;
    text-align:center;
    padding-top:80px;
}

.box{
    width:80%;
    margin:auto;
    background:white;
    padding:40px;
    border-radius:20px;
    box-shadow:0px 0px 20px rgba(0,0,0,0.2);
}

h1{
    font-size:50px;
}

.message{
    font-size:55px;
    color:blue;
    font-weight:bold;
    margin-top:40px;
}
</style>
</head>

<body>

<div class="box">
<h1>SMART GESTURE COMMUNICATION GLOVE</h1>

<div class="message">
{{ message }}
</div>

</div>

</body>
</html>
"""

def speak(text):
    try:
        engine = pyttsx3.init()

        engine.say(text)
        engine.runAndWait()

        engine.stop()

    except Exception as e:
        print("Speech Error:", e)

def read_serial():
    global current_message
    global last_spoken

    while True:

        try:

            data = ser.readline().decode(errors="ignore").strip()

            if not data:
                continue

            # Ignore separator lines
            if "=" in data:
                continue

            # Only process DETECTED lines
            if "DETECTED:" not in data:
                continue

            print("SERIAL:", data)

            msg = data.replace("DETECTED:", "").strip()

            # Ignore unknown gesture
            if msg == "Unknown Gesture":
                continue

            current_message = msg

            if msg != last_spoken:

                speak(msg)

                last_spoken = msg

        except Exception as e:
            print("ERROR:", e)

threading.Thread(target=read_serial, daemon=True).start()

@app.route("/")
def home():
    return render_template_string(
        HTML,
        message=current_message
    )

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )