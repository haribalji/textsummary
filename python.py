
from flask import Flask, request, jsonify
from flask_cors import CORS #used for working with cross-origin platform
from groq import Groq
import os#working with files and folders
from docx import Document

app = Flask(__name__)#it is used create the flask application
CORS(app)
# 
# create the connection with groq
client = Groq(
    api_key="key"
)
#creating the connection with groq
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
#it will create the folder if it does not exist


#api end points
@app.route("/")
def home():
    return "Voice Summarizer API is Running"
@app.route("/upload", methods=["POST"])
def upload():

    if "audio" not in request.files:
        return jsonify({
            "success": False,
            "message": "Audio file not found"
        }), 400#client  was not properly sent correct data 

    audio = request.files["audio"]

    if audio.filename == "":
        return jsonify({
            "success": False,
            "message": "No file selected"
        }), 400

    filepath = os.path.join(
        UPLOAD_FOLDER,
        audio.filename
    )

    audio.save(filepath)#the file will be saved in the uploads folder

    try:
        with open(filepath, "rb") as file:
            
            #reading the file in the binary mode

            transcription = client.audio.transcriptions.create(

                file=(audio.filename, file.read()),

                model="whisper-large-v3",

                response_format="json"

            )
        print(transcription)
        transcript = transcription.text
        
        
        #here we are calling the llm
        completion = client.chat.completions.create(
#connecting with chat models ,and completions it generates the response
            model="llama-3.3-70b-versatile",

            messages=[

                {#input from the system
                    "role": "system",
                    "content":"""
You are a professional meeting assistant.
give a Short Summary
Keep everything concise.
give the explianation in english language.
"""},



    {#input from the user
"role": "user",
"content": transcript
}
    
    
     ]

        )

        summary = completion.choices[0].message.content
        document = Document()

        document.add_heading("Voice Summary Report", level=1)

        document.add_heading("Transcript", level=2)
        document.add_paragraph(transcript)

        document.add_heading("Summary", level=2)
        document.add_paragraph(summary)

        filename = "Voice_Summary_Report.docx"

        document.save(filename)

        return jsonify({

            "success": True,
            "transcript": transcript,
            "summary": summary

        })
        

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 500

#if same program is run directly then it will run the app on the given host and port

if __name__ == "__main__":
#here only i am starting the flask application
    app.run(
        host="0.0.0.0",#anyone connected  with same wifi we can connect
        port=5000,
        debug=True#automatic restart and provide a detailed error messages
    )
    
    
    

