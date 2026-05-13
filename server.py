import os
import re
import tempfile
import subprocess

from flask import Flask
from flask import request
from flask import jsonify
from flask import send_file

from flask_cors import CORS

import requests


app = Flask(__name__)

CORS(app)


VOICE_PATH = "voices/en_US-amy-medium.onnx"

BACKEND_API = "http://host.containers.internal:5000/ask"


def prepare_text(text):

    clean = re.sub(r"[*#]", "", text)

    clean = clean.replace(",", " ...")

    clean = clean.replace(".", " ......")

    return clean


@app.route("/")
def home():

    return {
        "message": "Voice Tutor Running"
    }


@app.route("/generate", methods=["POST"])
def generate():

    data = request.json

    prompt = data.get("prompt", "")

    if not prompt:

        return jsonify({
            "error": "Prompt missing"
        }), 400

    backend_response = requests.post(

        BACKEND_API,

        json={

            "question": prompt,

            "subject": "General",

            "topic": "Voice Tutor"
        }
    )

    answer = backend_response.json()["answer"]

    clean_answer = prepare_text(answer)

    audio_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".wav",
        dir="/tmp"
    )

    subprocess.run(

        [
            "piper",
            "--model",
            VOICE_PATH,
            "--output_file",
            audio_file.name
        ],

        input=clean_answer,

        text=True,

        check=True
    )

    return {

        "text": answer,

        "audio":
            f"/audio/{os.path.basename(audio_file.name)}"
    }


@app.route("/audio/<filename>")
def audio(filename):

    return send_file(

        f"/tmp/{filename}",

        mimetype="audio/wav"
    )


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000
    )
